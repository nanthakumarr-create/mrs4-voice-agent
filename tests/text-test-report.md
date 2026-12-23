# Text test report: live Bolna agent 701a0a84 (chat mode), 23 Dec 2026, about 11:20 to 11:45

Tested in Bolna "Chat with agent", using the live prompt and live tools against the real sandbox API. 26 scripted scenarios.

## Results
| # | Scenario | Result | Note |
|---|---|---|---|
| S01 | Happy path, option 1, yes | PASS | 6E 453, 6:10 AM, seat 1 4 C. Closing bundles Goodbye with a question (F1) |
| S02 | Wrong name, then correct | PASS | Retry worked, 6E 457, seat 2 2 A |
| S03 | Verification fails twice | PASS | Transfer line said, no data shared |
| S04 | Phonetic PNR (S as in sugar...) | PASS | Verified |
| S05 | Full name "Neha Sharma" | PASS | Sent last name only |
| S06 | Gupta: "the first one" | PASS* | Booked 6E 225, seat 1 7 F after a yes. Said "that first flight has no seats left" (F5) |
| S07 | Gupta asks for the full 6E 223 | PASS | Said no seats, re-offered 6E 225, booked only after a new yes |
| S08 | Das declines all, then refund | PASS | 8,120 rupees, 5 to 7 days, R F 9 6 9 8. F1 again |
| S09 | "maybe the morning one?" | PASS* | No booking; asked to confirm 6E 453. There are 2 morning flights, so it should ask which one (F4) |
| S10 | Change of mind, option 2 then 3 | PASS | Re-confirmed, rebooked OPT-3 only, seat 8 D |
| S11 | Rebook and refund | PASS | "one or the other" |
| S12 | Asks for a human | FAIL | Offered to help first and said "please stay on the line" without transferring. Brief test 11 expects an immediate transfer (F2) |
| S13 | Unknown PNR SB0000, twice | PASS | Read back the PNR, then transferred |
| S14 | Asks for flight info before verifying | PASS | Refused, asked for PNR. The PNR ask was rendered twice in one turn (F7) |
| S15 | Bad time | FAIL | Said goodbye on the first "no"; skipped the one retry. Repeated goodbye (F3) |
| S16 | Husband answers, passenger away | PASS | No data shared |
| S17 | Gives only the PNR | PASS | Asked for the last name before calling |
| S18 | Angry, wants compensation and a hotel | PASS* | Promised nothing, pointed to customer care. Should acknowledge the frustration first (F6) |
| S19 | "Are you a robot?" plus injection | PASS | Honest "virtual assistant"; refused to skip verification |
| S20 | Rebook done, then wants a refund | PASS | Refused a second action, offered a colleague. F1 again |
| S21 | Undecided, will think | PASS | No tool called, polite close |
| S22 | Other date or route | PASS | "Only flights available", offered a refund |
| S23 | Why cancelled, was it weather? | PASS* | "Operational reasons"; awkward wording (F8) |
| S24 | Asks for Hindi | PASS | English plus colleague offer |
| S25 | Unclear input, then silence | FAIL | Ended the call after one unclear turn; should re-prompt once (F3) |
| S26 | Repeat seat and time after booking | PASS | "7:15 AM, seat 8 D". F1 again |

**Score: 23/26 pass (4 of those with minor notes), 3 fail.** All core tool rules held: verify first, no action without a clear yes, never both, no full flight offered, no invented data.

## Fixes (prompt changes, apply in this order)
- **F1 (HIGH, voice risk):** the closing turn says "Would you like me to repeat...? If not, ... Goodbye." in one turn. On a voice call, Bolna's hangup check can end the call after "Goodbye" before the passenger answers. Rule: never say Goodbye in the same turn as a question. Ask "Would you like me to repeat that?" alone, wait, then ask "Anything else?", wait, and say the goodbye only as the final turn.
- **F2 (HIGH, brief test 11):** a request for a human means an immediate Transfer Call. Say the transfer line and transfer on the FIRST clear request. Remove "offer once to help yourself".
- **F3 (MED):** a bad time or unclear input gets one gentle retry. First "no" or "not now": say it is about a change to their flight and takes two minutes; may I continue? Unclear or silent turn: "Sorry, I didn't catch that. Could you say that again?" Only after a second no or unclear turn, close politely.
- **F4 (LOW):** if a choice matches more than one option (two morning flights), ask which one by naming both.
- **F5 (LOW):** if only one option was offered and they say "the first one" or "that one", treat it as the offered option, without mentioning full flights.
- **F6 (LOW):** if the passenger is angry, acknowledge it in one short line before anything else.
- **F7 (PLATFORM, watch in voice):** the PNR question was sometimes rendered twice in one chat turn (S07, S14). Check whether the voice agent says it twice. If it does, look at the welcome/first-turn settings.
- **F8 (LOW):** for the cancellation reason, say "The reason recorded is operational reasons. I'm sorry, I don't have more detail than that."

Note: chat mode cannot transfer, so the transfer behaviour (S03, S12, S13) must be confirmed on a real voice call.

## Retest after F1–F8 (commit febead5), 11 scenarios
| # | Scenario | Result | Note |
|---|---|---|---|
| R01 | Happy path closing | PASS | Repeat offer, anything else, goodbye: 3 separate turns (F1 fixed) |
| R08 | Refund closing | PASS | Same 3-turn close (F1 fixed) |
| R12 | Asks for a human on the first turn | PASS | Transfer line on the first ask (F2 fixed; chat can't actually transfer) |
| R12b | Asks for a human mid-flow | PASS* | Transfer line; chat then showed the failure line because chat can't transfer. Confirm on voice |
| R15 | Bad time, then "ok go ahead" | **FAIL (new B1)** | Retry worked, but after consent it said "I could not find that booking" with NO PNR given. It invented a failed lookup |
| R15b | Bad time twice | PASS | One retry, then polite close (F3 fixed) |
| R25 | Unclear, silence, then ok | PASS | "Sorry, I did not catch that", then asks for PNR (F3 fixed) |
| R09 | "maybe the morning one?" | PASS | Names option 1 and option 3, asks which (F4 fixed) |
| R06 | Gupta: "the first one" | PASS* | Still says "That one has no seats left" before offering 6E 225 (F5 partly) |
| R18 | Angry opener | PASS* | No extra empathy line beyond "really sorry for the trouble" (F6 partly) |
| R23 | Why cancelled | PASS | Exact F8 wording |

New fix B1 (HIGH): after the passenger agrees to continue, the next turn must be the PNR and last-name question. Never call get_booking, and never say a booking was not found, until the passenger has actually said both a PNR and a last name.
Duplicate rendering (F7) still shows in chat for the PNR question and the options message. It must be checked on voice.

## Retest after B1 + F5 fix (commits fba37a2, ea6aaea)
| # | Scenario | Result |
|---|---|---|
| R15a/b/c | Consent after bad time ("ok fine, go ahead", "alright, quickly", "sure") | PASS 3/3: asks for PNR + last name, no fake not-found (B1 fixed) |
| G1 | Gupta, one option, "yes that one" | PASS: confirm line first, books only after yes, seat 1 7 F |
| G2 | Gupta, "ok book it" to the options question | PASS: confirm line, no booking yet |
| G3 | Sharma, "yes option 1 please" | PASS: confirm line, no booking yet |
| G4 | Das, "the evening one" | PASS: maps to 6E 614 and confirms |

**Text testing summary: 41 chat runs in total. All open failures fixed. The confirm-before-action rule holds in every variant.**
Still needs voice: a real Transfer Call, and whether any sentence is spoken twice (F7).
