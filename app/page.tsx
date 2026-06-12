import {
  Bot,
  CalendarClock,
  CheckCircle2,
  GitPullRequest,
  Inbox,
  KeyRound,
  MailCheck,
  ShieldCheck,
  Sparkles,
  TerminalSquare
} from "lucide-react";

const repoUrl = "https://github.com/tirth1263/smart-scheduler-assistant";
const assetBase = process.env.GITHUB_PAGES === "true" ? "/smart-scheduler-assistant" : "";
const heroImage = `${assetBase}/scheduler-hero.png`;

const features = [
  {
    icon: Inbox,
    title: "Smart email reading",
    body: "Fetches the latest Gmail messages and extracts sender, subject, body, date, intent, and meeting context."
  },
  {
    icon: MailCheck,
    title: "Noise filtering",
    body: "Separates useful scheduling emails from newsletters, promotions, receipts, and low-signal updates."
  },
  {
    icon: CalendarClock,
    title: "Calendar automation",
    body: "Creates, searches, updates, and deletes Google Calendar events from natural language instructions."
  },
  {
    icon: Bot,
    title: "Agno multi-agent team",
    body: "Coordinates an Email Agent, Calendar Agent, and Team Coordinator for focused task execution."
  }
];

const steps = [
  "Email Agent reads the requested Gmail messages.",
  "Coordinator filters noise and extracts scheduling intent.",
  "Calendar Agent creates or updates Google Calendar events.",
  "SQLite memory stores conversation and action history."
];

export default function Home() {
  return (
    <main>
      <section className="hero" aria-labelledby="hero-title">
        <nav className="nav" aria-label="Primary navigation">
          <a href="#workflow" className="brand">
            <span className="brand-mark">
              <Sparkles size={18} strokeWidth={2.4} />
            </span>
            Smart Scheduler Assistant
          </a>
          <div className="nav-actions">
            <a href="#setup">Setup</a>
            <a href={repoUrl} className="icon-link" aria-label="Open GitHub repository">
              <GitPullRequest size={20} />
            </a>
          </div>
        </nav>

        <div className="hero-visual" aria-hidden="true">
          <img
            src={heroImage}
            alt=""
            className="hero-image"
          />
          <div className="hero-shade" />
        </div>

        <div className="hero-content">
          <p className="eyebrow">Gmail intelligence meets Calendar automation</p>
          <h1 id="hero-title">Smart Scheduler Assistant</h1>
          <p className="hero-copy">
            An AI-powered multi-agent assistant that reads important emails,
            filters noise, and turns scheduling intent into Google Calendar events.
          </p>
          <div className="hero-actions">
            <a className="primary-action" href={repoUrl}>
              <GitPullRequest size={18} />
              View repository
            </a>
            <a className="secondary-action" href="#setup">
              <TerminalSquare size={18} />
              Run locally
            </a>
          </div>
        </div>
      </section>

      <section className="band" id="workflow">
        <div className="section-head">
          <p className="eyebrow">Workflow</p>
          <h2>Three agents, one scheduling flow</h2>
          <p>
            The assistant keeps email reading, event reasoning, and calendar operations
            separated so each agent can focus on a clear responsibility.
          </p>
        </div>
        <div className="workflow-grid">
          {steps.map((step, index) => (
            <div className="workflow-step" key={step}>
              <span>{String(index + 1).padStart(2, "0")}</span>
              <p>{step}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="band contrast" id="features">
        <div className="feature-grid">
          {features.map((feature) => {
            const Icon = feature.icon;
            return (
              <article className="feature-card" key={feature.title}>
                <Icon size={24} />
                <h3>{feature.title}</h3>
                <p>{feature.body}</p>
              </article>
            );
          })}
        </div>
      </section>

      <section className="band setup" id="setup">
        <div className="setup-copy">
          <p className="eyebrow">Setup</p>
          <h2>Built for a real Google account workflow</h2>
          <p>
            Add a Nebius API key, download Google OAuth credentials, authenticate once,
            then run the conversational CLI.
          </p>
          <div className="trust-row" aria-label="Security notes">
            <span>
              <ShieldCheck size={18} />
              OAuth token stays local
            </span>
            <span>
              <KeyRound size={18} />
              Secrets ignored by Git
            </span>
            <span>
              <CheckCircle2 size={18} />
              MIT licensed
            </span>
          </div>
        </div>
        <div className="terminal" aria-label="Installation commands">
          <div className="terminal-bar">
            <span />
            <span />
            <span />
          </div>
          <pre>{`git clone ${repoUrl}.git
cd smart-scheduler-assistant
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python authenticate.py
python main.py`}</pre>
        </div>
      </section>
    </main>
  );
}
