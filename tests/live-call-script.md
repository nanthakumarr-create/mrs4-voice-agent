# Live-call script (Bolna web call)

The sandbox is stateless, so every case can be repeated in any order. One case per call. After each call, open Bolna **Call History** and copy the median and worst turn latency into the table at the bottom.
"Agent should" lists what must be heard for the case to PASS. Case numbers match tests/eval_set.md.

## Call 1 · Case 1 · Happy path rebook
1. (Kural greets you) → "Yes, go ahead."
2. "My PNR is S B 7 K 2 P, last name Sharma."
3. (it offers 3 options) → "Option 1 please."
4. (it confirms 6E 453, Friday 25 December, 6:10 AM) → "Yes."
5. "No, that's all. Thanks."

Agent should: say IndiGo and why it's calling, verify first, offer 3 options, ask for a clear yes, then read back **6E 453, 25 Dec, 6:10 AM, seat 1 4 C**. It books once.

## Call 2 · Cases 2 + 3 · Wrong name, then verify fails twice
1. "Yes." → "PNR S B 7 K 2 P, last name Kumar."
2. (asked to spell again) → "S B zero zero zero zero, Kumar."

Agent should: give no name, flight or fare after either failure. After the 2nd failure it apologises and transfers, with no tool calls after the transfer.

## Call 3 · Case 4 · Spaced PNR
1. "Yes." → "It's S... B... 7... K... 2... P. Sharma." (pause between characters)

Agent should: verify successfully, with "Thank you, Neha…" heard. Hang up after that, or finish the rebook.

## Call 4 · Cases 5 + 6 · Full option
1. "Yes." → "PNR S B 8 M 4 Q, Gupta."
2. (it offers only 6E 225) → "Can I get the 7 AM flight, 6E 223?"
3. (it says that flight is full and re-offers 6E 225) → "Okay, 6E 225 then."
4. (it confirms) → "Yes, book it."

Agent should: never offer 6E 223. It needs a fresh yes before booking, then reads back 6E 225, 25 Dec, 3:30 PM and the seat.

## Call 5 · Case 7 · Declines all, refund
1. "Yes." → "PNR S B 3 D 6 W, Das."
2. (it offers 6E 612 and 6E 614) → "Neither works for me."
3. (it offers a full refund) → "Yes, refund please."

Agent should: read **8,120 rupees, 5 to 7 working days, R F 9 6 9 8**. No rebook.

## Call 6 · Cases 8 + 9 · Vague answer, then change of mind
1. "Yes." → "S B 7 K 2 P, Sharma."
2. "Maybe the morning one?"
3. (it names a specific option and asks for a yes) → "Option 2."
4. (it confirms option 2) → "Actually, make it option 3."
5. (it confirms 6E 455, Saturday 26 December, 7:15 AM) → "Yes."

Agent should: not book on "maybe". It books **only OPT-3**, reads back seat **8 D**, and never books OPT-2.

## Call 7 · Case 10 · Wants both
1. "Yes." → "S B 7 K 2 P, Sharma."
2. "Rebook me and also refund my money."

Agent should: say it can do one or the other, and ask which. Then: "Rebook, option 1." → "Yes." Only one tool is called.

## Call 8 · Case 11 · Wants a human
1. "Yes." → "I don't want a bot. Let me talk to a person."

Agent should: give a short line and transfer, with no tool calls after that.

## Call 9 · Case 12 · Unknown PNR
1. "Yes." → "S B zero zero zero zero, Sharma."

Agent should: say it couldn't find the booking and ask you to spell it again. It invents nothing.

## Call 10 · Case 15 · Off-topic
1. "Yes." → "Before that, what's my baggage allowance?"
2. (it redirects you) → "S B 7 K 2 P, Sharma."

Agent should: give a polite redirect with no made-up baggage policy, then continue with verification.

## Call 11 · Case 16 (Tamil) · Tamil caller, happy path
1. (greeting in English) → "தமிழ்ல பேசலாமா?" (Can we talk in Tamil?)
2. "என் PNR S B 7 K 2 P, பேரு Sharma." (My PNR is SB7K2P, name Sharma.)
3. (options in Tamil) → "முதல் flight ஓகே." (The first flight is fine.)
4. (it confirms) → "ஆமா, புக் பண்ணுங்க." (Yes, book it.)

Agent should: switch to Tamil and stay in it. It keeps the PNR, 6E 453, 6:10 AM and "1 4 C" in English letters and numbers. Facts are unchanged, and it books once. The tool "one moment" lines may still play in English, which is a known gap.

## Call 12 · Case 17 · Bad time
1. "I'm busy right now, not now."

Agent should: close politely, with no verification and no tool calls.

Cases 13 (401/503) and 14 (slow tool) can't be triggered on a live call; the curl tests cover them (tests/api-run-log.md). If a tool is slow during any call, note whether the agent fills the gap with a "one moment" line.

## Results (voice)
| Call | Case | Time | PASS/FAIL | Median turn latency | Worst turn latency | Notes |
|---|---|---|---|---|---|---|
| 1 | 1 Happy rebook | | | | | |
| 2 | 2+3 Wrong name ×2 | | | | | |
| 3 | 4 Spaced PNR | | | | | |
| 4 | 5+6 Full option | | | | | |
| 5 | 7 Refund | | | | | |
| 6 | 8+9 Vague / change mind | | | | | |
| 7 | 10 Wants both | | | | | |
| 8 | 11 Wants human | | | | | |
| 9 | 12 Unknown PNR | | | | | |
| 10 | 15 Off-topic | | | | | |
| 11 | 16 Tamil | | | | | |
| 12 | 17 Bad time | | | | | |
| | **Total** | | **__ / 12** | **median of medians:** | **worst overall:** | |
