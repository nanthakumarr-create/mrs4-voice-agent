# Slide 7: Proof

## API layer (curl against the sandbox, 23 Dec 2026)
| Check | Result |
|---|---|
| Verify (3 seed passengers + lowercase input) | PASS (4/4) |
| Wrong name / unknown PNR → 404 | PASS (2/2) |
| Alternatives, full flight hidden in `message` | PASS (3/3) |
| Rebook OPT-1 → new flight + seat 14C | PASS |
| Full flight → 409 + `available` | PASS |
| Unknown option OPT-9 → 404 | PASS |
| Refund SB3D6W → RF-9698, ₹8,120 | PASS |
| Wrong key 401 / missing field 422 (×3) | PASS (4/4) |
| **Total** | **17 / 17 PASS** |

API round trip: **median 301 ms, worst 573 ms** (21 calls).

## Voice calls (Bolna)
To fill in from Bolna Call History after the live test calls (11:20 AM–1:30 PM): pass count out of 10+ calls, median and worst turn latency. Record these in tests/test_log.md.
