from __future__ import annotations

from .agents import build_scheduler_team
from .calendar_client import CalendarClient
from .config import Settings, validate_settings
from .gmail_client import GmailClient
from .memory import MemoryStore


class SmartSchedulerAssistant:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.memory = MemoryStore(settings.db_path)
        self._gmail_client: GmailClient | None = None
        self._calendar_client: CalendarClient | None = None

    def handle(self, user_prompt: str) -> str:
        problems = validate_settings(self.settings)
        if problems:
            return "\n".join(f"- {problem}" for problem in problems)

        self.memory.add_message("user", user_prompt)
        gmail_client = self._gmail()
        calendar_client = self._calendar()
        team = build_scheduler_team(
            self.settings,
            gmail_client=gmail_client,
            calendar_client=calendar_client,
            memory=self.memory,
        )
        prompt = self._build_prompt(user_prompt)
        response = team.run(prompt, user_id="local-user", session_id="default")
        content = getattr(response, "content", str(response))
        self.memory.add_message("assistant", content)
        return content

    def _build_prompt(self, user_prompt: str) -> str:
        history = self.memory.recent_messages(limit=8)
        history_lines = "\n".join(
            f"{item['role']}: {item['content']}" for item in history if item["content"]
        )
        return (
            f"User timezone: {self.settings.timezone}\n"
            f"Recent conversation:\n{history_lines}\n\n"
            f"Current user request:\n{user_prompt}"
        )

    def _gmail(self) -> GmailClient:
        if self._gmail_client is None:
            self._gmail_client = GmailClient(self.settings)
        return self._gmail_client

    def _calendar(self) -> CalendarClient:
        if self._calendar_client is None:
            self._calendar_client = CalendarClient(self.settings)
        return self._calendar_client
