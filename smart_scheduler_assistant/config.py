from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    root_dir: Path
    nebius_api_key: str
    nebius_model: str
    nebius_base_url: str
    timezone: str
    credentials_path: Path
    token_path: Path
    db_path: Path
    max_email_body_chars: int = 6000

    def ensure_directories(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @property
    def tzinfo(self) -> ZoneInfo:
        try:
            return ZoneInfo(self.timezone)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(
                f"TIMEZONE must be a valid IANA timezone, got {self.timezone!r}."
            ) from exc


def load_settings() -> Settings:
    load_dotenv(ROOT_DIR / ".env")

    credentials_file = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
    token_file = os.getenv("GOOGLE_TOKEN_FILE", "token.json")
    db_file = os.getenv("SQLITE_DB_PATH", "tmp/data.db")

    settings = Settings(
        root_dir=ROOT_DIR,
        nebius_api_key=os.getenv("NEBIUS_API_KEY", "").strip(),
        nebius_model=os.getenv("NEBIUS_MODEL", "Qwen/Qwen3-32B").strip(),
        nebius_base_url=os.getenv(
            "NEBIUS_BASE_URL", "https://api.tokenfactory.nebius.com/v1/"
        ).strip(),
        timezone=os.getenv("TIMEZONE", "UTC").strip(),
        credentials_path=_resolve(ROOT_DIR, credentials_file),
        token_path=_resolve(ROOT_DIR, token_file),
        db_path=_resolve(ROOT_DIR, db_file),
    )
    settings.ensure_directories()
    return settings


def validate_settings(settings: Settings, require_google_files: bool = True) -> list[str]:
    problems: list[str] = []

    if not settings.nebius_api_key:
        problems.append("NEBIUS_API_KEY is missing. Add it to your .env file.")

    try:
        settings.tzinfo
    except ValueError as exc:
        problems.append(str(exc))

    if require_google_files and not settings.credentials_path.exists():
        problems.append(
            "credentials.json is missing. Download your OAuth desktop client JSON "
            "from Google Cloud and place it in the project root."
        )

    return problems


def _resolve(root_dir: Path, value: str) -> Path:
    path = Path(value).expanduser()
    return path if path.is_absolute() else root_dir / path
