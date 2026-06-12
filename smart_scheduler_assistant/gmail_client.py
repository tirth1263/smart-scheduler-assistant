from __future__ import annotations

import base64
import html
import re
from email.utils import parsedate_to_datetime
from typing import Any

from googleapiclient.discovery import build

from .config import Settings
from .google_auth import get_credentials
from .schemas import EmailMessage


class GmailClient:
    def __init__(self, settings: Settings) -> None:
        creds = get_credentials(settings)
        self.settings = settings
        self.service = build("gmail", "v1", credentials=creds)

    def read_latest_emails(self, max_results: int = 5, query: str = "") -> list[dict[str, Any]]:
        response = (
            self.service.users()
            .messages()
            .list(userId="me", maxResults=max_results, q=query)
            .execute()
        )
        messages = response.get("messages", [])
        emails = [self._get_message(message["id"]) for message in messages]
        return [email.to_dict() for email in emails]

    def _get_message(self, message_id: str) -> EmailMessage:
        raw = (
            self.service.users()
            .messages()
            .get(userId="me", id=message_id, format="full")
            .execute()
        )
        payload = raw.get("payload", {})
        headers = _headers(payload)
        body = _extract_body(payload)
        body = body[: self.settings.max_email_body_chars]

        return EmailMessage(
            id=raw.get("id", ""),
            thread_id=raw.get("threadId", ""),
            sender=headers.get("from", ""),
            subject=headers.get("subject", "(no subject)"),
            date=_normalize_date(headers.get("date", "")),
            snippet=html.unescape(raw.get("snippet", "")),
            body=body,
        )


def _headers(payload: dict[str, Any]) -> dict[str, str]:
    return {
        header.get("name", "").lower(): header.get("value", "")
        for header in payload.get("headers", [])
    }


def _extract_body(payload: dict[str, Any]) -> str:
    plain_chunks: list[str] = []
    html_chunks: list[str] = []

    for part in _walk_parts(payload):
        mime_type = part.get("mimeType", "")
        data = part.get("body", {}).get("data")
        if not data:
            continue
        decoded = _decode(data)
        if mime_type == "text/plain":
            plain_chunks.append(decoded)
        elif mime_type == "text/html":
            html_chunks.append(_html_to_text(decoded))

    chunks = plain_chunks or html_chunks
    return "\n\n".join(chunk.strip() for chunk in chunks if chunk.strip())


def _walk_parts(payload: dict[str, Any]) -> list[dict[str, Any]]:
    parts = payload.get("parts")
    if not parts:
        return [payload]

    flattened: list[dict[str, Any]] = []
    for part in parts:
        flattened.extend(_walk_parts(part))
    return flattened


def _decode(data: str) -> str:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding).decode("utf-8", errors="replace")


def _html_to_text(value: str) -> str:
    value = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", value)
    value = re.sub(r"(?i)<br\s*/?>", "\n", value)
    value = re.sub(r"(?i)</p>", "\n", value)
    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)
    return re.sub(r"[ \t]+", " ", value).strip()


def _normalize_date(value: str) -> str:
    if not value:
        return ""
    try:
        return parsedate_to_datetime(value).isoformat()
    except (TypeError, ValueError, IndexError):
        return value
