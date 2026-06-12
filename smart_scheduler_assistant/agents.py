from __future__ import annotations

from typing import Any

from agno.agent import Agent
from agno.models.nebius import Nebius
from agno.team import Team
from agno.team.team import TeamMode

from .calendar_client import CalendarClient
from .config import Settings
from .gmail_client import GmailClient
from .memory import MemoryStore


def build_scheduler_team(
    settings: Settings,
    gmail_client: GmailClient,
    calendar_client: CalendarClient,
    memory: MemoryStore,
) -> Team:
    model = Nebius(
        id=settings.nebius_model,
        api_key=settings.nebius_api_key,
        base_url=settings.nebius_base_url,
    )

    def read_latest_emails(max_results: int = 5, query: str = "") -> list[dict[str, Any]]:
        """Read the latest Gmail messages, including sender, subject, date, snippet, and body."""
        emails = gmail_client.read_latest_emails(max_results=max_results, query=query)
        memory.log_action("gmail.read_latest_emails", {"count": len(emails), "query": query})
        return emails

    def create_calendar_event(
        summary: str,
        start: str,
        end: str,
        description: str = "",
        location: str = "",
        attendees: list[str] | None = None,
    ) -> dict[str, Any]:
        """Create a Google Calendar event. Use ISO-like date strings and the user's timezone."""
        event = calendar_client.create_event(
            summary=summary,
            start=start,
            end=end,
            description=description,
            location=location,
            attendees=attendees,
        )
        memory.log_action("calendar.create_event", event)
        return event

    def search_calendar_events(
        query: str = "",
        time_min: str | None = None,
        time_max: str | None = None,
        max_results: int = 10,
    ) -> list[dict[str, Any]]:
        """Search upcoming Google Calendar events by text and optional date range."""
        events = calendar_client.search_events(
            query=query,
            time_min=time_min,
            time_max=time_max,
            max_results=max_results,
        )
        memory.log_action("calendar.search_events", {"count": len(events), "query": query})
        return events

    def update_calendar_event(
        event_id: str,
        summary: str | None = None,
        start: str | None = None,
        end: str | None = None,
        description: str | None = None,
        location: str | None = None,
    ) -> dict[str, Any]:
        """Update a calendar event by ID after finding the right event."""
        event = calendar_client.update_event(
            event_id=event_id,
            summary=summary,
            start=start,
            end=end,
            description=description,
            location=location,
        )
        memory.log_action("calendar.update_event", event)
        return event

    def delete_calendar_event(event_id: str) -> dict[str, str]:
        """Delete a calendar event by ID only when the user explicitly asks to delete it."""
        result = calendar_client.delete_event(event_id=event_id)
        memory.log_action("calendar.delete_event", result)
        return result

    email_agent = Agent(
        name="Email Agent",
        role="Reads Gmail, summarizes messages, and filters important scheduling emails.",
        model=model,
        tools=[read_latest_emails],
        instructions=[
            "Extract sender, subject, date, intent, deadlines, meeting details, and action items.",
            "Treat newsletters, promotions, automated receipts, and generic notifications as noise unless they mention a real commitment.",
            "When email content is ambiguous, explain the uncertainty instead of inventing facts.",
        ],
        markdown=True,
    )

    calendar_agent = Agent(
        name="Calendar Agent",
        role="Creates, searches, updates, and deletes Google Calendar events.",
        model=model,
        tools=[
            create_calendar_event,
            search_calendar_events,
            update_calendar_event,
            delete_calendar_event,
        ],
        instructions=[
            f"Use {settings.timezone} as the user's timezone.",
            "Before updating or deleting, search for the likely matching event and use its event ID.",
            "When creating events from email, include the email sender and key context in the description.",
            "If a meeting end time is missing, assume a 30 minute duration and say that assumption in the response.",
            "If a date or time is missing, do not create an event; ask for the missing detail.",
        ],
        markdown=True,
    )

    return Team(
        name="Team Coordinator",
        mode=TeamMode.coordinate,
        model=model,
        members=[email_agent, calendar_agent],
        instructions=[
            "Coordinate the Email Agent and Calendar Agent to complete the user's scheduling request.",
            "Read emails first when the user asks to schedule from email.",
            "Filter noise before taking calendar actions.",
            "Summarize the actions taken and include calendar links when available.",
            "Never expose OAuth tokens, API keys, or raw credentials.",
        ],
        markdown=True,
        add_datetime_to_context=True,
        timezone_identifier=settings.timezone,
    )
