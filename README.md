# IndiGo flight rebooking voice agent (MRS #4, Bolna)

An outbound voice agent that calls a passenger whose IndiGo (6E) flight was cancelled. It verifies them, explains the cancellation, offers up to 3 new flights, and then **either** rebooks one **or** raises a refund. It never does both.

| Item | Value |
|---|---|
| Use case | Airline: IndiGo cancelled-flight rebooking (outbound) |
| Bolna agent ID | 701a0a84-359a-4ad4-aac9-cce73869ba82 |
| Web call link | https://mrs4-voice-agent.vercel.app (mirror: https://nanthakumarr-create.github.io/mrs4-voice-agent/) |
| Agent | "Kural from IndiGo": English only (Tamil/regional languages planned for phase 2) |
| Stack | Bolna · Deepgram nova-3 (keyword boost) · gpt-5.4-mini · ElevenLabs Turbo v2.5 (Meera) · $0.06/min |

## Results at a glance
| Proof | Result | File |
|---|---|---|
| Live voice calls (Bolna, web + phone) | **7 / 9 pass** · median turn latency **462 ms**, worst **621 ms** · 0 wrong bookings | `tests/test_log.md` |
| Text tests on the live agent | 41 runs, all open failures fixed and retested | `tests/text-test-report.md` |
| API tests (sandbox, every seed record + 401/404/409/422) | **17 / 17 pass** · median 301 ms | `tests/api-run-log.md` |
| Eval set | 17 scenarios: happy path + 16 edge cases | `tests/eval_set.md` |
| Cost | ~$0.066/min measured (≈ ₹5.6/min) vs ~₹100 for a human call | `docs/one_pager.md` |

## How this maps to the grading
| Criterion | Where it is shown |
|---|---|
| **Working agent** (25) | Live Bolna agent `701a0a84…` + public web-call link; 9 live voice calls in `tests/test_log.md` |
| **Tool calls after a clear yes** (20) | `rebook_flight` / `refund_booking` only after a confirm question + clear yes (prompt rule + tool descriptions); voice calls 1, 7, 9; never both; 409 full → re-offer `available` |
| **Conversation and edge cases** (15) | Verify first, wrong name / unknown PNR (404 → spell again → transfer), full flight hidden, change of mind, vague answer, wants both, wants a human, off-topic, bad time, other language: `tests/eval_set.md` + logs |
| **Latency and errors** (10) | Filler `pre_call_message` on every tool, failure line + human offer on any non-2xx, voice turn latency median 462 ms / worst 621 ms |
| **Pitch** (20) | **[`docs/pitch_deck.pptx`](docs/pitch_deck.pptx)** (main deck, with the recorded live call embedded on slide 4; also [`docs/demo_call.mp4`](docs/demo_call.mp4)) · [Google Slides copy](https://docs.google.com/presentation/d/1ijxMu9Ovuz0RnLWmXDGs6IJNOkIIeRUlu4Zz-1aL734/edit?usp=drivesdk) (11 slides: problem, why now, live demo, call flow, stack, proof, business case, risks, pilot) |
| **Proof, risks, pilot** (10) | Slide 7 proof (voice + API), slide 9 top 3 risks + guardrails, slide 10 4-week pilot with go/no-go metric |

## Repo map
| Path | What |
|---|---|
| `prompt/system_prompt.md` | Full agent prompt (role, verify, offer, confirm, close, handoff, failure, style) |
| `tools/*.json` | 4 Bolna custom functions (token shown as `<SANDBOX_API_KEY>`) |
| `scripts/build_tools.py` | Generates the tool JSON; `--local` injects the key from `.env` into `build/` (gitignored) |
| `docs/architecture.md` | Components map + call flow + guardrails |
| `docs/one_pager.md` | Latency, cost per call, business case |
| `tests/eval_set.md` | 17 eval scenarios against the seed records |
| `tests/test_log.md` | **Voice test log**: 9 live calls, PASS/FAIL, per-turn latency, execution IDs, fixes |
| `tests/text-test-report.md` | 41 text test runs on the live agent, failures found and fixed |
| `tests/api-run-log.md` | 17 API tests against the sandbox |
| `tests/slide7-proof.md` | Numbers behind the proof slide |
| `tests/live-call-script.md` | Script used for the voice test calls |
| `docs/pitch_deck.pptx` | Pitch deck with the recorded live demo call on slide 4 (built from `docs/deck_data.json` by `scripts/build_deck.py`) |
| `docs/demo_call.mp4` | 66 s recorded live call: Das verified → clear yes → rebooked to 6E 612, seat 12C |
| `docs/history/` | Build history (also at the call link `/history/`) |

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

## Testing dashboard
Calls were tracked in **Kural Call Desk**, a local Next.js dashboard I built for this agent. It syncs Bolna executions (transcript, recording, tool calls, per-turn latency) into a database, marks each call PASS/FAIL against an eval case, and exports `tests/test_log.md`. It runs locally only, because its server holds the Bolna key and can place real calls.

## Known limits
- The sandbox has 3 seed bookings only; the write calls change sandbox state.
- Transfer Call goes to a demo number (the builder's own phone, +91 87XXXXXX20, masked here); no real IndiGo desk.
- Transfer works only on phone calls. On the browser web call, Bolna cannot forward to a phone number (call log: transfer-failed, unsupported transfer provider freeswitch). Kural still says the transfer line and calls the Transfer Call tool, which shows in Call History.
