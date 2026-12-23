# API run log (sandbox, curl)

Run: 23 Dec 2026, around 10:45 AM IST, by the testing session. Base URL and key from `.env` (key never logged).
Latency = curl `time_total` per call (network round trip from this PC, not Bolna voice-turn latency).

## Results

| # | Case | Call | Expected | Got | Latency | Result |
|---|---|---|---|---|---|---|
| 1 | Verify OK | GET bookings SB7K2P / Sharma | 200 | 200, Neha Sharma, 6E 451 DEL→BLR 24 Dec 18:40, ₹6,450, cancelled | 573 ms | PASS |
| 2 | Wrong last name | GET bookings SB7K2P / Kumar | 404 | 404 BOOKING_NOT_FOUND "The PNR and last name do not match a booking." | 282 ms | PASS |
| 3 | Unknown PNR | GET bookings SB0000 / Sharma | 404 | 404 BOOKING_NOT_FOUND "I could not find a booking with this PNR." | 272 ms | PASS |
| 4 | Verify OK (full-option record) | GET bookings SB8M4Q / Gupta | 200 | 200, Vivek Gupta, 6E 221 BOM→HYD, ₹5,200 | 248 ms | PASS |
| 5 | Verify OK (refund record) | GET bookings SB3D6W / Das | 200 | 200, Partha Das, 6E 610 CCU→DEL, ₹8,120 | 462 ms | PASS |
| 6 | Case-insensitive PNR / name | GET bookings sb7k2p / sharma | 200 | 200, same as #1 | 443 ms | PASS |
| 7 | Alternatives, 3 options | GET alternatives SB7K2P | 3 options | OPT-1 6E 453 25 Dec 06:10 (4 seats), OPT-2 6E 457 13:20 (9), OPT-3 6E 455 26 Dec 07:15 (12) | 374 ms | PASS |
| 8 | Full option hidden | GET alternatives SB8M4Q | full flight not offered | `message` offers only OPT-2 6E 225 3:30 PM. Raw `options` still lists OPT-1 6E 223 with seats_left 0 | 419 ms | PASS |
| 9 | Alternatives, refund record | GET alternatives SB3D6W | 2 options | OPT-1 6E 612 07:30, OPT-2 6E 614 17:45 | 284 ms | PASS |
| 10 | Wrong key | GET bookings, bad bearer | 401 | 401 UNAUTHORIZED | 355 ms | PASS |
| 11 | Missing field (GET) | GET bookings, no last_name | 422 | 422 BAD_REQUEST "The field 'last_name' is missing." | 272 ms | PASS |
| 12 | Rebook happy path | POST rebook SB7K2P OPT-1 | 200 | 200 rebooked, 6E 453, 25 Dec 06:10, seat 14C, "seat 1 4 C" | 479 ms | PASS |
| 13 | Rebook full option | POST rebook SB8M4Q OPT-1 | 409 | 409 OPTION_FULL, offers 6E 225, `available: ["OPT-2"]` | 263 ms | PASS |
| 14 | Unknown option | POST rebook SB7K2P OPT-9 | 404 | 404 OPTION_NOT_FOUND, `options: [OPT-1, OPT-2, OPT-3]` | 384 ms | PASS |
| 15 | Refund | POST refund SB3D6W | 200 | 200 refunded, RF-9698, ₹8,120, 5 to 7 working days, "R F 9 6 9 8" | 301 ms | PASS |
| 16 | Missing field (refund) | POST refund {} | 422 | 422 "The field 'pnr' is missing." | 296 ms | PASS |
| 17 | Missing field (rebook) | POST rebook, no option_id | 422 | 422 "The field 'option_id' is missing." | 312 ms | PASS |

**17 of 17 passed.** The response bodies match the seed data in docs/BRIEF.md.

## Server state after the POSTs (important for live tests)
Re-checked after the rebook and refund: SB7K2P still shows the cancelled 6E 451 and all 3 options (OPT-1 still has 4 seats). SB3D6W still shows the cancelled booking and both options. **The sandbox is stateless:** the rebook and refund don't change anything, so live test calls can repeat every case. The SB8M4Q 409 is fixed seed data, so it always happens.
State checks: 227, 290, 296, 405 ms.

## Latency (21 calls in the main run: 11 GETs, 6 POSTs, 4 state checks)
- Median: **301 ms**
- Worst: **573 ms** (first verify call, GET bookings SB7K2P)
- An earlier GET-only run (12 calls, bodies not saved) gave the same status codes, all 228–401 ms.

Not covered here: spaced PNR ("S B 7 K 2 P") is cleaned by the agent before the call, so it needs a live call (eval case 4). The 503 "pack not released" error can't be triggered from outside.
