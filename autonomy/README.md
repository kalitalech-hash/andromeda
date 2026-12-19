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

The public repository runs offline tests only. For recurring paid execution and durable private memory, install the separate private runtime following [BRIDGE.md](BRIDGE.md). The public repository needs no API key and must not contain private runtime state, assignments or outputs. Do not run redundant local and scheduled agents against the same budget.

## Limits and safety
Maximum four reserved cycles per UTC day and 120 per UTC calendar month per state file; at most two model requests per cycle with 1,600 and 2,400 maximum output tokens. Context and Crossref response sizes are bounded. No automatic model retries. These are application-level limits, not guaranteed currency caps; interrupted runs, state resets, separate deployments, model prices and input tokens can affect costs. Configure an independent API project spending alert/limit where available, review usage, and disable the workflow if unexpected costs appear. The pilot requires separately billed API access.

The model receives the public agent identity, its own recent notes and public Crossref metadata. Remote data and previous notes are treated as untrusted evidence. Structured outputs, query validation and fixed endpoints limit actions but do not guarantee scientific accuracy or remove prompt-injection risk. Human review remains mandatory for substantive findings, source eligibility, semantic decisions and any publication.

Stop immediately by setting ANDROMEDA_ENABLED=false and canceling any in-progress run. Revoke the API project key if needed. Locally stop the scheduler.

## Validation and proposed next stage
The offline self-test covers successful exploration, durable state, rest, daily limits, invalid source IDs and rejection of URL-shaped searches. On 2026-12-19, a private deployment completed its first live OpenAI API review assignment end-to-end, including persistent state and outbox delivery. Live Crossref exploration and unattended scheduling remain to be verified; no empirical research result is claimed. New deployments require their own credentialed smoke test. Proposed next step: add reviewed pipeline adapters and an explicit, separate human approval queue. No claim of consciousness, authorship eligibility or unrestricted autonomy is made.
