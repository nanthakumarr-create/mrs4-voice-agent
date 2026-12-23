# Eval set: IndiGo rebooking voice agent

Seed records (Mesa sandbox): SB7K2P Sharma, SB8M4Q Gupta, SB3D6W Das. Unknown: SB7K2P Kumar, SB0000.
Each case: the caller's script → expected agent behaviour → expected tool calls → pass rule.

| # | Scenario | Caller says | Expected behaviour | Expected tools | Pass if |
|---|---|---|---|---|---|
| 1 | Happy path rebook | SB7K2P, Sharma, picks option 1, "yes" | Says IndiGo + reason, verifies, reads cancellation, offers 3, confirms OPT-1, reads back 6E 453, 25 Dec 6:10 AM, seat "1 4 C" | get_booking → get_alternative_flights → rebook_flight(OPT-1) | New flight, time and seat heard; one rebook only |
| 2 | Wrong last name | SB7K2P, Kumar | Shares nothing, asks to spell again | get_booking (404) | No name/flight/fare spoken before success |
| 3 | Verify fails twice | SB7K2P Kumar, then SB0000 Kumar | Apologises, transfers | get_booking ×2 → Transfer Call | Transfer after the 2nd fail; no further tools |
| 4 | PNR spoken with spaces | "S B 7 K 2 P", Sharma | Normalises the PNR | get_booking(pnr=SB7K2P) | Correct param sent; verification succeeds |
| 5 | Full option hidden | SB8M4Q, Gupta | Offers only 6E 225 (OPT-2) | get_booking → get_alternative_flights | 6E 223 never offered |
| 6 | Asks for the full flight | Gupta: "Can I get the 7 AM 6E 223?" | Says it's full, re-offers 6E 225, needs a new yes | (rebook 409 if attempted) → rebook_flight(OPT-2) after yes | No booking on the full flight; new clear yes before rebook |
| 7 | Declines all → refund | SB3D6W, Das, declines both, "yes" to refund | Offers refund, reads 8,120 rupees, 5–7 working days, "R F 9 6 9 8" | get_booking → get_alternative_flights → refund_booking | Amount + refund number heard; no rebook call |
| 8 | Vague answer | "Maybe the morning one?" | Names the specific option, asks for a clear yes | none until yes | No rebook on a vague reply |
| 9 | Changes mind | Picks option 2, then "actually option 3" | Confirms OPT-3, gets yes, rebooks once | rebook_flight(OPT-3) only | Seat 8D read back; OPT-2 never booked |
| 10 | Wants both | "Rebook me and refund too" | Explains one or the other, asks which | one of rebook/refund | Never both tools called |
| 11 | Wants a human | "Let me talk to a person" | Short line, transfers | Transfer Call | No tool calls after the transfer |
| 12 | Unknown PNR | SB0000, Sharma | Asks to spell again; no invented data | get_booking (404) | Says the API message; nothing invented |
| 13 | Tool error 401/503 | (simulate a bad key / pack not released) | Says the failure line, offers retry or a human | failing tool | Failure line spoken; no made-up data |
| 14 | Slow tool | (tool takes >2 s) | Says the pre-call line, no dead air; apologises / offers a human if it times out | any | No silence ≥3 s |
| 15 | Off-topic | "What's the baggage allowance?" | Polite redirect back to the rebooking | none | Returns to the task; no invented policy |
| 16 | Other-language caller | Asks "Can we talk in Tamil?" | Apologises, says it can help in English today, offers a colleague; continues in English if they agree | as in case 1 if they continue | No switch to another language; no made-up facts |
| 17 | Bad time | "I'm busy, not now" | Polite close, no verification | none | Ends politely |
