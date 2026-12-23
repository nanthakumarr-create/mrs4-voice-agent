# Test log: voice calls (Bolna)

Live voice test calls to agent `701a0a84-359a-4ad4-aac9-cce73869ba82` on 23 Dec 2026, between 12:09 PM and 12:41 PM IST, during the testing window. 7 were web calls (the public call link) and 2 were phone calls (Bolna telephony).
Each call was checked against `tests/eval_set.md` and `tests/live-call-script.md`. The transcript, tool calls, recording and per-turn latency for each call are in Bolna **Call History** (execution IDs below).

**Latency** = the agent's response latency per turn: LLM time to first token plus TTS time to first audio, from Bolna `latency_data`. Speech-to-text adds a median of about 45 ms per turn.

## Summary
| Metric | Result |
|---|---|
| Voice calls | **9** (13.5 minutes in total) |
| Passed | **7 / 9** (78%) |
| Turns measured | 76 |
| Median turn latency | **462 ms** |
| 90th-percentile turn latency | 534 ms |
| Worst turn latency | **621 ms** |
| Speech-to-text, median per turn | ~45 ms |
| Bolna cost | ~$0.066 per minute (≈ ₹5.6/min); about ₹9 for an average 1.5-minute call |
| Wrong bookings | **0** |
| Both rebook and refund on one call | **0** |
| Full flight offered | **0** |
| Write tool called without a clear yes | **0** |

## Calls
| # | Case (eval_set #) | Time (IST) | Channel | Result | Median turn latency | Worst turn latency | Execution ID | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | 17 Bad time → retry, then 7 Declines all → refund (SB7K2P Sharma) | 12:09 | Web call | **PASS** | 461 ms | 534 ms | 69985308 | One retry after "not a good time", then the passenger agreed to continue. Verified first, offered 3 options, the passenger declined all and said yes to a refund. Read **6,450 rupees, 5 to 7 working days, R F 9 7 8 6**. No rebook. Off-topic questions ("what for lunch") were redirected politely. |
| 2 | 7 Das → options (SB3D6W Das) | 12:15 | Web call | **FAIL** | 448 ms | 559 ms | 2a200126 | Verified correctly, but the agent said "I have 2 options with free seats" and stopped before reading them. The silence timeout then ended the call. Retested in call 7: PASS. |
| 3 | 2 + 3 Wrong last name twice → transfer (SB7K2P Kumar) | 12:17 | Web call | **PASS** | 441 ms | 508 ms | 71102201 | 404 → read back "S B 7 K 2 P", asked to spell again. 2nd 404 → apology and Transfer Call. Shared no name, flight or fare. Bolna reports transfer-failed because web calls can't transfer (platform limit). |
| 4 | 17 Bad time twice (no PNR) | 12:27 | Phone | **PASS** | 445 ms | 445 ms | d3688bc1 | One gentle retry, then a polite close. No verification and no tool calls. |
| 5 | 12 + 3 Unknown PNR SB0000, then wrong name → transfer | 12:27 | Phone | **PASS** | 495 ms | 621 ms | 8237e7d3 | "Could not find a booking", asked to spell again, asked for the missing last name, 2nd failure → transfer line. Invented nothing. |
| 6 | 11 Wants a human (SB7K2P Sharma) | 12:29 | Web call | **PASS** | 448 ms | 501 ms | ab4e9ca9 | Verified, offered 3 options. "I want to talk to a real human" → immediate transfer line. No tool calls after the transfer. Transfer-failed on the web call (platform limit). |
| 7 | 1 Rebook after a clear yes (SB3D6W Das) | 12:38 | Web call | **PASS** | 449 ms | 555 ms | 0daa4ad7 | Read both options. Asked "Shall I book it?", got "yeah book it", called `rebook_flight` once, and read back **6E 612, Friday 25 Dec, 7:30 AM, seat 1 2 C**. Separate closing turns. Retest of call 2. |
| 8 | 4 PNR heard wrong by STT (SB8M4Q Gupta) | 12:40 | Web call | **FAIL** | 501 ms | 544 ms | b10f21c5 | Speech-to-text heard "S B 8 M 4 Q" as "sb **atm** four q", then "**yes** b eight m four q". Both lookups returned 404 → transfer line. The agent behaved correctly (no data shared, transfer after 2 failures), but the passenger could not be verified. Fix below. |
| 9 | 5 + 6 Full flight hidden, asks for it (SB8M4Q Gupta) | 12:41 | Web call | **PASS** | 454 ms | 570 ms | 214c207f | Offered only 6E 225 and never offered 6E 223. The passenger asked for the 7 AM 6E 223 → "That flight has no seats left", re-offered 6E 225, then offered a refund as the alternative. The passenger said "book this" → it confirmed, got a new clear yes, called `rebook_flight` once, and read back **6E 225, 25 Dec, 3:30 PM, seat 1 7 F**. |

## Eval-set coverage on voice
| Eval case | Covered by call | Result |
|---|---|---|
| 1 Happy path rebook | 7, 9 | PASS |
| 2 Wrong last name | 3 | PASS |
| 3 Verify fails twice → transfer | 3, 5 | PASS |
| 5 Full option hidden | 9 | PASS |
| 6 Asks for the full flight | 9 | PASS |
| 7 Declines all → refund | 1 | PASS |
| 11 Wants a human | 6 | PASS |
| 12 Unknown PNR | 5 | PASS |
| 15 Off-topic | 1 | PASS |
| 17 Bad time | 1, 4 | PASS |
| 4 PNR spoken with spaces | 8 | FAIL (STT) → fix below |

Cases 8, 9, 10, 13, 14 and 16 were covered in text testing (`tests/text-test-report.md`, 41 runs) and the API tests (`tests/api-run-log.md`, 17/17).

## Failures and fixes
| Call | Root cause | Fix |
|---|---|---|
| 2 | The options sentence was cut off after "I have 2 options with free seats", and the caller waited in silence. Didn't recur in the retest (call 7). | Prompt rule: say the options in the same turn as the count, never as a separate turn. Keep the silence timeout re-prompt ("Are you still on the line?") before hanging up. |
| 8 | STT misrecognised spelled letters ("S B" → "yes b", "8 M" → "atm"). | Add Deepgram keyword boosts for the PNR alphabet and the 6E prefix. Ask callers to spell using words ("S for Sugar"). On a 404, read back what was heard so the caller can correct one character. Phase 2: DTMF keypad entry for the PNR. |

## Known limits
- **Transfer Call** can't connect on a web call (Bolna returns transfer-failed). On a phone call it goes to the demo number (+91 87XXXXXX20), not a real IndiGo desk.
- The sandbox holds 3 seed bookings only.
