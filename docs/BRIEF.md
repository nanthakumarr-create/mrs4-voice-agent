# MRS 4 brief: IndiGo flight rebooking voice agent (Bolna)

Source: Mesa exam email, 23 Dec 2026. Deadline: **2:00 PM IST**. Testing window 11:20 AM to 1:30 PM. The pitch deck and eval set must be submitted BEFORE the student goes out to test.

## Task
An outbound call to a passenger whose IndiGo (6E) flight is cancelled. The agent verifies the passenger, explains the cancellation, offers up to 3 flights, then rebooks one OR refunds the fare. It never does both.
Done when: the passenger hears the new flight, time and seat, OR the refund amount and refund number.

## Must-do rules
- Say who you are (IndiGo) and why you're calling.
- Verify PNR + last name with get_booking first. Share nothing before that succeeds.
- Offer only options with seats_left > 0.
- Call rebook_flight only after a clear "yes" to one option. Read the new flight back.
- Refund only if all options are declined AND the passenger says yes to a refund.
- Read PNRs and refund numbers slowly, one character at a time. Never invent data.
- Transfer Call (Bolna built-in) when the passenger insists on a human or verification fails twice. No tool calls after that.
- 404 on verify: ask them to spell it again. 409 option full: say it's full and offer the options in `available`.
- Every response has a `message` field: say it.
- No notify endpoint and no Telegram action. No transfer phone number is given: use a placeholder.

## API
Base `https://api-production-ace1b4c4.up.railway.app/v1`, header `Authorization: Bearer <SANDBOX_API_KEY>`
- GET /airline/bookings?pnr=&last_name=
- GET /airline/alternatives?pnr=
- POST /airline/rebook {pnr, option_id}
- POST /airline/refund {pnr}
Errors: 401 key, 404 no match or unknown option, 409 full, 422 missing field, 503 pack not released.

## Seed data
| PNR · Name | Data | Case |
|---|---|---|
| SB7K2P · Sharma | 6E 451 DEL→BLR 24 Dec 18:40, ₹6,450. OPT-1 6E 453 25 Dec 06:10 (14C), OPT-2 6E 457 25 Dec 13:20 (22A), OPT-3 6E 455 26 Dec 07:15 (8D) | happy rebook |
| SB8M4Q · Gupta | 6E 221 BOM→HYD 24 Dec 09:15, ₹5,200. OPT-1 6E 223 07:00 FULL (409), OPT-2 6E 225 25 Dec 15:30 (17F) | full option |
| SB3D6W · Das | 6E 610 CCU→DEL 24 Dec 07:30, ₹8,120. OPT-1 6E 612, OPT-2 6E 614 | refund RF-9698 |
| SB7K2P · Kumar / SB0000 | n/a | 404 |
Refund IDs: SB7K2P RF-9786, SB8M4Q RF-9624, SB3D6W RF-9698.

## Pitch deck (10–12 slides, in this order)
1 Title (company, use case, name, section) · 2 Problem (who calls, why, how many, cost; sourced or "estimate") · 3 Why voice AI now · 4 Live demo (web-call link + 60s recording) · 5 Call flow (happy path + 3 edge cases) · 6 Under the hood (STT/LLM/TTS/tools/API/handoff) · 7 Proof (10+ test calls pass/fail, median and worst latency) · 8 Business case (cost per call vs a human, monthly saving, payback) · 9 Top 3 risks + guardrails · 10 4-week pilot, metric, go/no-go, ask.
Research: cancellations per month, passengers per flight, cost of a human call, DGCA passenger rights after a cancellation. Every number needs a source or an "estimate" label.

## Grading (100)
Working agent 25 · tool calls after a clear yes 20 · conversation and edge cases 15 · latency and errors 10 · pitch 20 · proof/risks/pilot 10.

## Submit (form: https://forms.gle/6BhCDZuXHCPuDnsz7)
Use case, Bolna Agent ID, Bolna API key (form ONLY, never in git), call link, pitch deck, eval set, public GitHub, one-pager folder (prompt, tool JSON, test log), Claude history link.
