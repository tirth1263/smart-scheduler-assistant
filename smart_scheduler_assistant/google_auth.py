from __future__ import annotations

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from .config import Settings

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar",
]


def get_credentials(settings: Settings) -> Credentials:
    creds = None

    if settings.token_path.exists():
        creds = Credentials.from_authorized_user_file(str(settings.token_path), SCOPES)

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        if not settings.credentials_path.exists():
            raise FileNotFoundError(
                f"Google OAuth credentials were not found at {settings.credentials_path}."
            )
        flow = InstalledAppFlow.from_client_secrets_file(
            str(settings.credentials_path), SCOPES
        )
        creds = flow.run_local_server(port=0)

    settings.token_path.write_text(creds.to_json(), encoding="utf-8")
    return creds
