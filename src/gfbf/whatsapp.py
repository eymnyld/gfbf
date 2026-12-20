import json
import re
from collections.abc import Sequence
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


class WhatsAppError(RuntimeError):
    """WhatsApp did not confirm that it accepted the message."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


class WhatsApp:
    """Send approved text templates through WhatsApp Cloud API."""

    def __init__(self, phone_number_id: str, token: str, *, api_version: str):
        if not re.fullmatch(r"[0-9]+", phone_number_id):
            raise ValueError("phone_number_id sayısal Meta telefon kimliği olmalı")
        if not token or any(character.isspace() for character in token):
            raise ValueError("GFBF_WHATSAPP_TOKEN geçerli bir erişim belirteci içermeli")
        if not re.fullmatch(r"v[0-9]+\.[0-9]+", api_version):
            raise ValueError("api_version v27.0 biçiminde olmalı")

        self._url = f"https://graph.facebook.com/{api_version}/{phone_number_id}/messages"
        self._token = token
        self._opener = build_opener(_NoRedirect())

    def send_template(
        self,
        to: str,
        template: str,
        language: str,
        body_parameters: Sequence[str] = (),
    ) -> str:
        """Return the message ID assigned by Meta when it accepts the request."""
        recipient = to.removeprefix("+")
        if not re.fullmatch(r"[1-9][0-9]{1,14}", recipient):
            raise ValueError("to, ülke koduyla birlikte bir telefon numarası olmalı")
        if not re.fullmatch(r"[a-z0-9_]+", template):
            raise ValueError("template geçerli bir Meta şablon adı olmalı")
        if not re.fullmatch(r"[a-z]{2,3}(?:_[A-Z]{2})?", language):
            raise ValueError("language, tr veya en_US biçiminde olmalı")
        if isinstance(body_parameters, str) or any(
            not isinstance(parameter, str) for parameter in body_parameters
        ):
            raise ValueError("body_parameters bir metin dizisi olmalı")

        message_template = {"name": template, "language": {"code": language}}
        if body_parameters:
            message_template["components"] = [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": parameter}
                        for parameter in body_parameters
                    ],
                }
            ]

        request = Request(
            self._url,
            data=json.dumps(
                {
                    "messaging_product": "whatsapp",
                    "to": recipient,
                    "type": "template",
                    "template": message_template,
                }
            ).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self._token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with self._opener.open(request, timeout=20) as response:
                message_id = json.load(response)["messages"][0]["id"]
        except HTTPError as error:
            with error:
                try:
                    code = json.load(error)["error"]["code"]
                except (OSError, HTTPException, ValueError, KeyError, TypeError):
                    code = None
            detail = f", Meta kodu {code}" if type(code) is int else ""
            raise WhatsAppError(f"WhatsApp API HTTP {error.code}{detail}") from None
        except (URLError, OSError, HTTPException) as error:
            raise WhatsAppError(f"WhatsApp bağlantısı kesildi ({type(error).__name__})") from None
        except (ValueError, KeyError, IndexError, TypeError):
            raise WhatsAppError("WhatsApp yanıtında mesaj kimliği bulunamadı") from None

        if not isinstance(message_id, str) or not message_id:
            raise WhatsAppError("WhatsApp yanıtında geçerli mesaj kimliği bulunamadı")
        return message_id
