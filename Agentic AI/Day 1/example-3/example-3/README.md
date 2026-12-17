# Session 1 Lab — Basic Tool-Using Agent

## Goal
Inspect a small agent architecture with a request classifier, routed tool nodes, shared state, and response composition.

## Prerequisites
- Python 3.11+
- Internet access for installing packages
- No model/API key is required. The tools use deterministic local mock data.

## Setup
```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

## Run
```bash
python starter_code/agent.py
```

Try:
- `Calculate: 125 * 8`
- `What is today's date?`
- `Look up the leave policy`
- `Help me with something` (local lookup fallback)

## Expected trace
For `Calculate: 125 * 8`:
`classify:calculate -> tool:calculator -> compose_response`

## Architecture
START → classify → conditional route → calculator/date/lookup → respond → END.
A clarification route returns a clarification without invoking a tool.

## Important design note
This is a transparent teaching scaffold, not an LLM-driven autonomous agent. The decision node uses deterministic routing to make architecture observable and reproducible. Session 2 upgrades decision-making to a LangChain tool-calling agent; Session 3 develops explicit workflow patterns further.

## Safety
- Calculator uses a restricted Python AST evaluator; it does not call `eval`.
- Lookup content is illustrative mock data, not an authoritative HR or IT policy.
- Production tools require authentication, authorization, input validation, audit logging, rate limits, and human approval for consequential actions.
