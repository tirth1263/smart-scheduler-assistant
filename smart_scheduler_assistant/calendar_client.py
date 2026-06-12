from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from dateutil import parser
from googleapiclient.discovery import build

from .config import Settings
from .google_auth import get_credentials
from .schemas import CalendarEvent


class CalendarClient:
    def __init__(self, settings: Settings) -> None:
        creds = get_credentials(settings)
        self.settings = settings
        self.service = build("calendar", "v3", credentials=creds)

    def create_event(
        self,
        summary: str,
        start: str,
        end: str,
        description: str = "",
        location: str = "",
        attendees: list[str] | None = None,
        calendar_id: str = "primary",
    ) -> dict[str, Any]:
        event = {
            "summary": summary,
            "location": location,
            "description": description,
            "start": self._date_time(start),
            "end": self._date_time(end),
        }
        if attendees:
            event["attendees"] = [{"email": email} for email in attendees]

        created = (
            self.service.events()
            .insert(calendarId=calendar_id, body=event, sendUpdates="all")
            .execute()
        )
        return _calendar_event(created).to_dict()

    def search_events(
        self,
        query: str = "",
        time_min: str | None = None,
        time_max: str | None = None,
        calendar_id: str = "primary",
        max_results: int = 10,
    ) -> list[dict[str, Any]]:
        now = datetime.now(self.settings.tzinfo)
        start = _to_rfc3339(time_min, now, self.settings.tzinfo)
        end = _to_rfc3339(time_max, now + timedelta(days=14), self.settings.tzinfo)

        response = (
            self.service.events()
            .list(
                calendarId=calendar_id,
                q=query or None,
                timeMin=start,
                timeMax=end,
                maxResults=max_results,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        return [_calendar_event(item).to_dict() for item in response.get("items", [])]

    def update_event(
        self,
        event_id: str,
        summary: str | None = None,
        start: str | None = None,
        end: str | None = None,
        description: str | None = None,
        location: str | None = None,
        calendar_id: str = "primary",
    ) -> dict[str, Any]:
        event = (
            self.service.events()
            .get(calendarId=calendar_id, eventId=event_id)
            .execute()
        )
        if summary is not None:
            event["summary"] = summary
        if description is not None:
            event["description"] = description
        if location is not None:
            event["location"] = location
        if start is not None:
            event["start"] = self._date_time(start)
        if end is not None:
            event["end"] = self._date_time(end)

        updated = (
            self.service.events()
            .update(calendarId=calendar_id, eventId=event_id, body=event, sendUpdates="all")
            .execute()
        )
        return _calendar_event(updated).to_dict()

    def delete_event(self, event_id: str, calendar_id: str = "primary") -> dict[str, str]:
        self.service.events().delete(calendarId=calendar_id, eventId=event_id).execute()
        return {"status": "deleted", "event_id": event_id}

    def _date_time(self, value: str) -> dict[str, str]:
        dt = parser.parse(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=self.settings.tzinfo)
        return {"dateTime": dt.isoformat(), "timeZone": self.settings.timezone}


def _to_rfc3339(value: str | None, fallback: datetime, tzinfo: object) -> str:
    if not value:
        return fallback.isoformat()
    dt = parser.parse(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tzinfo)
    return dt.isoformat()


def _calendar_event(raw: dict[str, Any]) -> CalendarEvent:
    start = raw.get("start", {}).get("dateTime") or raw.get("start", {}).get("date", "")
    end = raw.get("end", {}).get("dateTime") or raw.get("end", {}).get("date", "")
    return CalendarEvent(
        id=raw.get("id", ""),
        html_link=raw.get("htmlLink", ""),
        summary=raw.get("summary", "(untitled event)"),
        start=start,
        end=end,
        location=raw.get("location", ""),
    )
