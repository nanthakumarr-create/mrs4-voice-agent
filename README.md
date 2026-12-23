# IndiGo flight rebooking voice agent (MRS #4, Bolna)

An outbound voice agent that calls a passenger whose IndiGo (6E) flight was cancelled. It verifies them, explains the cancellation, offers up to 3 new flights, and then **either** rebooks one **or** raises a refund. It never does both.

| Item | Value |
|---|---|
| Use case | Airline: IndiGo cancelled-flight rebooking (outbound) |
| Bolna agent ID | 701a0a84-359a-4ad4-aac9-cce73869ba82 |
| Web call link | https://mrs4-voice-agent.vercel.app (mirror: https://nanthakumarr-create.github.io/mrs4-voice-agent/) |
| Agent | "Kural from IndiGo": English only (Tamil/regional languages planned for phase 2) |
| Stack | Bolna · Deepgram nova-3 (keyword boost) · gpt-5.4-mini · ElevenLabs Turbo v2.5 (Meera) · $0.06/min |

## Repo map
| Path | What |
|---|---|
| `prompt/system_prompt.md` | Full agent prompt (role, verify, offer, confirm, close, handoff, failure, style) |
| `tools/*.json` | 4 Bolna custom functions (token shown as `<SANDBOX_API_KEY>`) |
| `scripts/build_tools.py` | Generates the tool JSON; `--local` injects the key from `.env` into `build/` (gitignored) |
| `docs/architecture.md` | Components map + call flow + guardrails |
| `docs/one_pager.md` | Latency, cost per call, business case |
| `tests/eval_set.md` | 17 eval scenarios against the seed records |
| `tests/test_log.md` | Results of the test calls (PASS/FAIL, latency) |

## Tools
| Tool | Endpoint | Filler (pre_call_message) | Failure handling |
|---|---|---|---|
| get_booking | GET /airline/bookings?pnr&last_name | "Thank you. One moment while I pull up your booking." | 404 → spell again; 2nd fail → Transfer |
| get_alternative_flights | GET /airline/alternatives?pnr | "Let me look for other flights for you." | error → failure line + offer a human |
| rebook_flight | POST /airline/rebook {pnr, option_id} | "Great choice. I am moving you to that flight now." | 409 → re-offer `available`, new yes |
| refund_booking | POST /airline/refund {pnr} | "Understood. I am raising your refund now." | error → failure line + offer a human |
| Transfer Call (built-in) | n/a | "I'm connecting you to a colleague now." | Used on a human request / 2 verify fails / 2 tool fails |

Failure line (in the prompt): *"I'm sorry, our system isn't responding right now. I can try once more, or connect you to a colleague. Which would you prefer?"*

## Setup
1. `cp .env.example .env` and set `SANDBOX_API_KEY` (never commit `.env`).
2. `python scripts/build_tools.py --local` → paste `build/*.local.json` into Bolna → Tools → Add a Custom Tool.
3. Paste `prompt/system_prompt.md` into the agent prompt. Add Transfer Call with the care-desk number.
4. Run the scenarios in `tests/eval_set.md` and record them in `tests/test_log.md`.

## Known limits
- The sandbox has 3 seed bookings only; the write calls change sandbox state.
- Transfer Call goes to a demo number (the builder's own phone, +91 87XXXXXX20, masked here); no real IndiGo desk.
- Transfer works only on phone calls. On the browser web call, Bolna cannot forward to a phone number (call log: transfer-failed, unsupported transfer provider freeswitch). Kural still says the transfer line and calls the Transfer Call tool, which shows in Call History.
