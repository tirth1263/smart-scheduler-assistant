from __future__ import annotations

import argparse

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from smart_scheduler_assistant.config import load_settings
from smart_scheduler_assistant.runtime import SmartSchedulerAssistant


def main() -> None:
    parser = argparse.ArgumentParser(description="Smart Scheduler Assistant")
    parser.add_argument("--once", help="Run one request and exit.")
    args = parser.parse_args()

    console = Console()
    settings = load_settings()
    assistant = SmartSchedulerAssistant(settings)

    if args.once:
        console.print(Markdown(assistant.handle(args.once)))
        return

    console.print(
        Panel.fit(
            "Smart Scheduler Assistant is running. Type 'exit' or 'quit' to close.",
            title="Smart Scheduler Assistant",
        )
    )

    while True:
        try:
            user_prompt = console.input("[bold cyan]You[/bold cyan]: ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Goodbye.[/dim]")
            break

        if user_prompt.lower() in {"exit", "quit"}:
            console.print("[dim]Goodbye.[/dim]")
            break

        if not user_prompt:
            continue

        try:
            answer = assistant.handle(user_prompt)
        except Exception as exc:
            answer = f"Something went wrong: {exc}"
        console.print(Markdown(answer))


if __name__ == "__main__":
    main()
