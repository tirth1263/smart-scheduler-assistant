from __future__ import annotations

from rich.console import Console

from smart_scheduler_assistant.config import load_settings
from smart_scheduler_assistant.google_auth import get_credentials


def main() -> None:
    console = Console()
    settings = load_settings()
    get_credentials(settings)
    console.print(f"[green]Authentication complete.[/green] Token saved to {settings.token_path}")


if __name__ == "__main__":
    main()
