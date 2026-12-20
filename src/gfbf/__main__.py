import argparse
import logging
import os
import sqlite3
import tomllib
from pathlib import Path
from zoneinfo import ZoneInfoNotFoundError

from .scheduler import DailyJob, Scheduler
from .whatsapp import WhatsApp


def main() -> int:
    parser = argparse.ArgumentParser(description="WhatsApp mesajlarını zamanla.")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="Zamanlayıcıyı başlat")
    run.add_argument("config", type=Path, help="TOML ayar dosyası")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        config_path = args.config.resolve(strict=True)
        with config_path.open("rb") as file:
            config = tomllib.load(file)
        client = WhatsApp(
            **config["whatsapp"],
            token=os.environ.get("GFBF_WHATSAPP_TOKEN", ""),
        )
        jobs = [DailyJob(**job) for job in config["jobs"]]
        state_path = config_path.parent / config.get("state_file", "gfbf.sqlite3")
        scheduler = Scheduler(client, jobs, state=state_path)
        logging.info("Zamanlayıcı başladı (%d günlük iş)", len(jobs))
        scheduler.run_forever()
    except KeyboardInterrupt:
        return 0
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, ZoneInfoNotFoundError) as error:
        parser.exit(1, f"gfbf: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
