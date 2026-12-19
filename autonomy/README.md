# Andromeda Nowicka v0.6 — Autonomous Research Pilot

An opt-in initiative layer, not a replacement for the existing v0.5 identity, methods or pipelines. The DID and controller remain unchanged. The pilot may independently formulate research questions but remains human-in-the-loop for scholarly interpretation, publication and governance.

## What it actually does
Each cycle reads the existing agent identity and a bounded recent history. A configurable OpenAI Responses API model chooses **explore**, **review**, or **rest**. Explore performs one bounded Crossref search (up to eight title/DOI/year/type metadata records); review reflects on previous notes; rest makes no second model call. Explore/review then generate a hypothesis, limitations, assessment, next question and optional draft message to the controller. Source IDs must correspond to the retrieved records. This is exploratory reconnaissance, not a systematic review or evidence of full-text findings.

The JSON journal preserves timestamp, decisions, evidence, notes, API response IDs/model/usage where returned, code commit SHA and human audit status. The latest 500 cycles and the day/month counters are retained; only a bounded recent history is sent to the model. There is no unrestricted shell, execution of generated code, email sending, data harvesting, clinical data access, autonomous publication or alteration of permissions. Existing analytical pipelines remain untouched; connecting approved deterministic pipeline operations is a later milestone.

## Run locally (private memory)
Python 3.10+; no third-party packages required.

    python3 autonomy/agent.py --self-test

Set OPENAI_API_KEY via your environment or a secret manager, OPENAI_MODEL to a Responses API model supporting structured outputs, and CROSSREF_CONTACT to a monitored email address. Never commit secrets or paste API keys into a chat. Then:

    python3 autonomy/agent.py

State defaults to ~/.local/state/andromeda-pilot/state.json, outside the repository. Back it up privately. For a different location use --state /path/to/state.json. For recurrent local runs use cron or a system scheduler; do not run concurrent instances. A crash may leave a .lock file: inspect before manually removing it. Local runs record local-unrecorded as commit unless GITHUB_SHA is explicitly set.

## Run in GitHub Actions
The workflow tests the pilot offline on the development branch. Paid cycles run only from the default branch, after merge, and only if explicitly enabled. The existing repository is PUBLIC: anyone with read access can download workflow artifacts; even speculative research questions and notes may be visible. Prefer local execution or a private repository if the journal is not intended for public access. Never put clinical or unpublished confidential material into this pilot.

Repository Settings > Secrets and variables > Actions:

Secrets:
- OPENAI_API_KEY — dedicated API project key.
- CROSSREF_CONTACT — monitored contact email.

Variables:
- ANDROMEDA_MODEL — a model ID available to your API project that supports structured outputs.
- ANDROMEDA_ENABLED — true to enable; false or absent disables paid cycles.
- ANDROMEDA_PUBLIC_OUTPUTS — true **only** if you knowingly authorize public access to the generated journal artifacts. Not needed in a private repository.
- ANDROMEDA_ALLOW_FRESH_STATE — true only for the first run, then remove or set false once the first state artifact exists. This prevents silently restarting after memory loss.

Merge reviewed changes, then use Actions > Andromeda v0.6 pilot > Run workflow on the default branch for an initial run. Inspect the resulting state.json artifact before leaving the schedule enabled. The schedule runs at minute 17 every six hours UTC, subject to GitHub availability and scheduling delays. GitHub may disable inactive scheduled workflows. No automatic commits or messages are sent. The journal is found in the most recent run's artifacts; messages to the controller are drafts inside it.

The workflow restores the most recent nonexpired state artifact and uploads the updated state, including failure records where possible. Retention is 30 days: download private backups if needed. If the run is forcibly interrupted before artifact upload or artifacts are deleted, recent state and usage counters can be lost; a fresh-state override must be deliberate. The artifact is not a permanent archive. Public outputs must be reviewed before any scholarly reuse.

## Limits and safety
Maximum four reserved cycles per UTC day and 120 per UTC calendar month per state file; at most two model requests per cycle with 1,600 and 2,400 maximum output tokens. Context and Crossref response sizes are bounded. No automatic model retries. These are application-level limits, not guaranteed currency caps; interrupted runs, state resets, separate deployments, model prices and input tokens can affect costs. Configure an independent API project spending alert/limit where available, review usage, and disable the workflow if unexpected costs appear. The pilot requires separately billed API access.

The model receives the public agent identity, its own recent notes and public Crossref metadata. Remote data and previous notes are treated as untrusted evidence. Structured outputs, query validation and fixed endpoints limit actions but do not guarantee scientific accuracy or remove prompt-injection risk. Human review remains mandatory for substantive findings, source eligibility, semantic decisions and any publication.

Stop immediately by setting ANDROMEDA_ENABLED=false and canceling any in-progress run. Revoke the API project key if needed. Locally stop the scheduler.

## Validation and proposed next stage
The offline self-test covers successful exploration, durable state, rest, daily limits, invalid source IDs and rejection of URL-shaped searches. Live OpenAI/Crossref integration must be smoke-tested with your credentials and a compatible model. Proposed next step: add reviewed pipeline adapters and an explicit, separate human approval queue. No claim of consciousness, authorship eligibility or unrestricted autonomy is made.
