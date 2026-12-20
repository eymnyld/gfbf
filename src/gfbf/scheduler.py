import logging
import re
import sqlite3
import time
from collections.abc import Iterable
from contextlib import closing
from dataclasses import dataclass, field
from datetime import datetime, time as wall_time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from .whatsapp import WhatsApp, WhatsAppError

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class DailyJob:
    id: str
    at: str
    to: str
    template: str
    language: str
    timezone: str = "Europe/Istanbul"
    body_parameters: tuple[str, ...] = ()
    _zone: ZoneInfo = field(init=False, repr=False)
    _time: wall_time = field(init=False, repr=False)

    def __post_init__(self):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", self.id):
            raise ValueError("İş kimliği harf, rakam, tire veya alt çizgi içermeli")
        if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", self.at):
            raise ValueError("at değeri 24 saatlik SS:DD biçiminde olmalı")
        object.__setattr__(self, "_zone", ZoneInfo(self.timezone))
        object.__setattr__(self, "_time", wall_time.fromisoformat(self.at))


class Scheduler:
    """Attempt each job once per local calendar day when it is due."""

    def __init__(self, client: WhatsApp, jobs: Iterable[DailyJob], *, state: str | Path):
        self.client = client
        self.jobs = tuple(jobs)
        if not self.jobs or len({job.id for job in self.jobs}) != len(self.jobs):
            raise ValueError("En az bir iş gerekli ve iş kimlikleri benzersiz olmalı")

        self.state = Path(state).resolve()
        with closing(sqlite3.connect(self.state)) as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS attempts (
                    job_id TEXT NOT NULL,
                    local_date TEXT NOT NULL,
                    PRIMARY KEY (job_id, local_date)
                )
                """
            )

    def run_pending(self, now: datetime | None = None) -> int:
        """Attempt today's due jobs and return the API acceptance count."""
        now = datetime.now(timezone.utc) if now is None else now
        if now.utcoffset() is None:
            raise ValueError("now saat dilimi bilgisi içermeli")

        accepted = 0
        for job in self.jobs:
            local_now = now.astimezone(job._zone)
            if local_now.time() < job._time:
                continue

            with closing(sqlite3.connect(self.state)) as db, db:
                claimed = db.execute(
                    "INSERT OR IGNORE INTO attempts VALUES (?, ?)",
                    (job.id, local_now.date().isoformat()),
                ).rowcount
            if not claimed:
                continue

            try:
                self.client.send_template(
                    job.to, job.template, job.language, job.body_parameters
                )
            except (WhatsAppError, ValueError, TypeError) as error:
                logger.error("%s gönderim denemesi başarısız: %s", job.id, error)
            else:
                logger.info("%s mesaj isteği API tarafından kabul edildi", job.id)
                accepted += 1

        return accepted

    def run_forever(self) -> None:
        """Run in the foreground, checking for due jobs every five seconds."""
        while True:
            self.run_pending()
            time.sleep(5)
