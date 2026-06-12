from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class EmailMessage:
    id: str
    thread_id: str
    sender: str
    subject: str
    date: str
    snippet: str
    body: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CalendarEvent:
    id: str
    html_link: str
    summary: str
    start: str
    end: str
    location: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
