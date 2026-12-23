# Kural: IndiGo cancellation rebooking voice agent (one-pager)

**What it does:** Kural makes an outbound call to a passenger whose IndiGo (6E) flight was cancelled. It verifies the PNR and last name, explains the cancellation, and offers up to 3 flights with free seats. It then rebooks one flight after a clear yes, OR raises a full refund if the passenger declines every flight. It never does both. It hands off to a human on request, after 2 failed verifications, or after 2 tool errors.

| | |
|---|---|
| Bolna agent ID | `701a0a84-359a-4ad4-aac9-cce73869ba82` |
| Call link | https://mrs4-voice-agent.vercel.app |
| Stack | Deepgram nova-3 STT (keyword boost) · gpt-5.4-mini · ElevenLabs Turbo v2.5 (Meera) · Mesa sandbox airline API |
| Files | [prompt](../prompt/system_prompt.md) · [tool JSON](../tools/bolna_tools.json) · [eval set](../tests/eval_set.md) · [test log](../tests/test_log.md) |

## Latency
| Measure | Value | Source |
|---|---|---|
| Sandbox API round trip, median | 301 ms | 17 API-level runs, [tests/api-run-log.md](../tests/api-run-log.md) |
| Sandbox API round trip, worst | 573 ms | same |
| Voice turn latency, median | **462 ms** | 9 live voice calls, 76 turns, Bolna `latency_data` ([test log](../tests/test_log.md)) |
| Voice turn latency, worst | **621 ms** (p90 534 ms) | same |
| Voice calls passed | **7 / 9**, 0 wrong bookings | [test log](../tests/test_log.md) |

Design choices for speed: streaming STT with 200 ms endpointing, a small LLM capped at 250 tokens, Turbo TTS, and a filler line before every tool call so the passenger never hears silence.

## Cost per call
- Bolna rate: **$0.06/min, about ₹5–7/min** (measured on the 9 test calls: $0.066/min)
- A typical call is about 3 min, so it costs **about ₹21**
- A human agent handles the same call for about ₹100 (estimate based on vendor benchmarks of ₹60–130 per contact)

## Business case
- IndiGo flies about 2,000 flights a day. When a wave of cancellations hits, as in December 2025, every affected passenger needs a call within hours, and human desks can't scale to that.
- Kural runs calls in parallel, so a whole flight can be called in minutes.
- Model on the deck (slide 8): about 1 lakh calls a month with 1 in 5 handed to a human. That saves **about ₹60 lakh a month**, with a **payback of about 2 weeks**.
- Pilot: 4 weeks on Chennai (MAA) cancellations, from shadow mode to 10%, then 50%, then 100%. GO if at least 70% of calls are resolved without a human, with 0 wrong rebookings, median turn latency under 1.5 s, and CSAT at or above the human baseline. Tamil and other regional languages come in phase 2.

## Guardrails
- Shares nothing before verification succeeds.
- Never offers a full flight.
- Rebooks or refunds only after a clear yes.
- Makes at most one action per call.
- Gives honest "virtual assistant" disclosure if asked.
- Refuses prompt-injection attempts.
- Says a failure line and offers a human when a tool errors.
