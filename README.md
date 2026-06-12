# Smart Scheduler Assistant

![Smart Scheduler Assistant workflow](public/scheduler-hero.png)

**Smart Scheduler Assistant** is an intelligent AI-powered assistant that reads Gmail, filters important emails, and automatically manages Google Calendar. It is built as an Agno multi-agent system where specialized agents collaborate to turn scheduling intent into real calendar actions.

[Live Website](https://tirth1263.github.io/smart-scheduler-assistant/) | [GitHub Repository](https://github.com/tirth1263/smart-scheduler-assistant)

## Why this project matters

Email is still where meetings, interviews, deadlines, reminders, and project updates arrive. The problem is that useful scheduling context is usually buried between newsletters, automated alerts, receipts, and low-priority notifications. Smart Scheduler Assistant solves that by combining Gmail, Google Calendar, persistent memory, and an LLM-powered agent team into one conversational command-line assistant.

Instead of manually opening every message, extracting dates and times, checking your calendar, and creating events, you can ask the assistant to inspect your latest emails and schedule what matters. The system reads message content, filters noise, identifies meeting details, makes safe assumptions when appropriate, and updates your calendar with context-rich event descriptions.

## Features

- **Smart Email Reading:** Fetches and reads the latest Gmail messages with sender, subject, date, snippet, and body extraction.
- **Intelligent Noise Filtering:** Uses AI reasoning to distinguish important scheduling messages from promotions, newsletters, receipts, and generic updates.
- **Automated Calendar Management:** Creates, searches, updates, and deletes Google Calendar events from natural language requests.
- **Multi-Agent Collaboration:** Uses an Email Agent, Calendar Agent, and Team Coordinator built with Agno.
- **Conversational Interface:** Provides an interactive CLI for natural language productivity commands.
- **Persistent Memory:** Stores conversation history and action logs in a local SQLite database.
- **Secure Local Auth:** Keeps `credentials.json`, `token.json`, `.env`, and local databases out of Git.
- **Deployment-Ready Website:** Includes a polished Next.js website for presenting the project.

## Tech Stack

| Layer | Technology |
| --- | --- |
| Core app | Python |
| Agent framework | Agno |
| LLM inference | Nebius with Qwen 3 32B |
| Email | Gmail API |
| Calendar | Google Calendar API |
| Memory | SQLite |
| CLI | Rich |
| Website | Next.js, React, TypeScript, Lucide icons |

## How it works

Smart Scheduler Assistant runs a coordinated multi-agent workflow:

1. **Email Agent** retrieves Gmail messages, summarizes the meaningful content, and filters out unnecessary messages.
2. **Team Coordinator** decides which emails contain scheduling intent and routes the task to the right specialist.
3. **Calendar Agent** searches, creates, updates, or deletes Google Calendar events based on the filtered email context.
4. **SQLite Memory** stores conversation turns and action logs so the assistant can preserve useful context over time.

The assistant can extract event titles, dates, times, locations, attendees, and meeting context from email bodies. If an end time is missing, it assumes a 30 minute duration and explains that assumption. If a required date or time is missing, it asks for clarification before creating an event.

## Project Structure

```text
smart-scheduler-assistant/
|-- smart_scheduler_assistant/
|   |-- agents.py              # Agno Email Agent, Calendar Agent, and Team Coordinator
|   |-- calendar_client.py     # Google Calendar API operations
|   |-- config.py              # Environment and path configuration
|   |-- gmail_client.py        # Gmail API message fetching and body extraction
|   |-- google_auth.py         # OAuth scopes and credential loading
|   |-- memory.py              # SQLite conversation and action memory
|   |-- runtime.py             # Assistant orchestration
|   `-- schemas.py             # Data models
|-- app/                       # Next.js project website
|-- public/                    # Website assets
|-- tmp/
|   `-- data.db                # SQLite database generated at runtime
|-- .env                       # Local environment variables, not committed
|-- .env.example               # Environment template
|-- credentials.json           # Google OAuth file, not committed
|-- token.json                 # Generated OAuth token, not committed
|-- authenticate.py            # One-time Google OAuth setup script
|-- main.py                    # CLI entry point
|-- requirements.txt           # Python dependencies
|-- package.json               # Website dependencies
`-- README.md                  # Project documentation
```

## Getting Started

### Prerequisites

- Python 3.9+
- `uv` or `pip`
- Node.js 18+ for the website
- Nebius API key for LLM access
- Google Cloud project with Gmail API and Google Calendar API enabled
- OAuth 2.0 desktop credentials saved as `credentials.json`

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/tirth1263/smart-scheduler-assistant.git
cd smart-scheduler-assistant
```

### 2. Create and activate a virtual environment

Using `venv`:

```bash
python -m venv .venv

# macOS/Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 3. Install dependencies

Using `uv`:

```bash
uv pip install -r requirements.txt
```

Using `pip`:

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
NEBIUS_API_KEY="your_NEBIUS_api_key_here"
TIMEZONE="America/New_York"
NEBIUS_MODEL="Qwen/Qwen3-32B"
NEBIUS_BASE_URL="https://api.tokenfactory.nebius.com/v1/"
```

Use an IANA timezone such as `America/New_York`, `America/Phoenix`, `Asia/Kolkata`, or `Europe/London`.

## Google API Setup

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Click the project dropdown at the top and select **New Project**.
3. Name the project, for example `Smart Scheduler Assistant`.
4. Click **Create** and select the new project.

### Step 2: Enable Required APIs

1. Go to **APIs & Services** > **Library**.
2. Search for **Gmail API** and click **Enable**.
3. Return to the API Library.
4. Search for **Google Calendar API** and click **Enable**.

### Step 3: Create OAuth 2.0 Credentials

1. Go to **APIs & Services** > **Credentials**.
2. Click **Create Credentials** > **OAuth client ID**.
3. If prompted, configure the OAuth consent screen:
   - Select **External**.
   - Set the app name to `Smart Scheduler Assistant`.
   - Add your user support email and developer contact email.
   - Save through scopes and test users.
4. Return to **Credentials**.
5. Click **Create Credentials** > **OAuth client ID**.
6. Select **Desktop app**.
7. Name it `Smart Scheduler Desktop Client`.
8. Click **Create**.

### Step 4: Download Credentials

1. Download the OAuth JSON file.
2. Rename it to `credentials.json`.
3. Move it to the project root directory.

### Step 5: Authenticate and Generate Token

Run:

```bash
python authenticate.py
```

A browser window will open. Select your Google account, grant Gmail and Calendar access, and complete the flow. After successful authentication, `token.json` is created in the project root.

Keep `token.json` secure. If authentication breaks, delete `token.json` and run `python authenticate.py` again.

## Usage

### 1. Run the application

```bash
python main.py
```

### 2. Interact with the assistant

The assistant greets you with:

```text
Smart Scheduler Assistant is running. Type 'exit' or 'quit' to close.
```

Try requests such as:

```text
Read my latest 5 emails and schedule any meetings.
Check my calendar for tomorrow.
Create an event for team meeting on Friday at 3 PM.
Update the project review event to 4 PM.
```

You can also run a single prompt and exit:

```bash
python main.py --once "Read my latest 5 emails and schedule any meetings"
```

### 3. Exit the application

Type:

```text
exit
```

or:

```text
quit
```

## Website

The repository includes a Next.js website that presents the project workflow, features, setup, and repository link.

Run it locally:

```bash
npm install
npm run dev
```

Build for production:

```bash
npm run build
```

Build for GitHub Pages:

```bash
GITHUB_PAGES=true npm run build
```

## Configuration

You can customize the assistant through `.env`:

| Variable | Description | Default |
| --- | --- | --- |
| `NEBIUS_API_KEY` | Nebius API key for LLM access | Required |
| `TIMEZONE` | User timezone in IANA format | `UTC` |
| `NEBIUS_MODEL` | Nebius model ID | `Qwen/Qwen3-32B` |
| `NEBIUS_BASE_URL` | Nebius OpenAI-compatible endpoint | `https://api.tokenfactory.nebius.com/v1/` |
| `GOOGLE_CREDENTIALS_FILE` | OAuth client JSON path | `credentials.json` |
| `GOOGLE_TOKEN_FILE` | OAuth token path | `token.json` |
| `SQLITE_DB_PATH` | Local memory database path | `tmp/data.db` |

Agent behavior can be customized in `smart_scheduler_assistant/agents.py`.

## Security Notes

- Do not commit `.env`, `credentials.json`, `token.json`, or `tmp/data.db`.
- The Gmail scope is read-only.
- The Calendar scope allows event creation, update, and deletion.
- OAuth tokens are stored locally in `token.json`.
- Calendar delete actions are instructed to run only when explicitly requested by the user.

## Roadmap

- Add dry-run mode for previewing calendar changes.
- Add unit tests with mocked Gmail and Calendar services.
- Add email label filtering and priority scoring.
- Add meeting conflict detection before event creation.
- Add optional desktop notifications.

## Contributing

Contributions are welcome. Fork the repository, create a feature branch, and open a pull request with a clear explanation of the change.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
