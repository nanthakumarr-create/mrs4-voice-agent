# MRS #4 Voice Agent (Bolna)

Live voice agent for the assigned MRS #4 problem. Built on Bolna, calling the Mesa Sandbox API.

| Item | Value |
|---|---|
| Use case | _TBD (assigned on 23 Dec)_ |
| Bolna agent ID | _TBD_ |
| Web call link | _TBD_ |

## Contents
- `prompt/` system prompt
- `tools/` custom function JSON (Bolna tool calls)
- `tests/` eval set and test log
- `docs/` architecture diagram, one-page note (latency, cost, business case)
- `scripts/` helper scripts (API smoke tests)

## Setup
1. Copy `.env.example` to `.env` and fill in keys (never commit `.env`).
2. Import `tools/*.json` into the Bolna agent's custom functions.
3. Paste `prompt/system_prompt.md` into the agent prompt.
