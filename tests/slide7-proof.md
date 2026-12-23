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

## Voice calls (Bolna, live, 23 Dec 2026, 12:09 to 12:41 PM IST)
| Check | Result |
|---|---|
| Voice calls passed | **7 / 9** (web call + phone) |
| Rebook after a clear yes (Das → 6E 612 seat 12C; Gupta → 6E 225 seat 17F) | PASS (2/2) |
| Full flight never offered; asked-for full flight refused and re-offered | PASS |
| Declines all → refund (₹6,450, RF-9786) | PASS |
| Wrong name / unknown PNR ×2 → transfer, nothing shared | PASS (2/2) |
| Wants a human → immediate transfer | PASS |
| Bad time → one retry, then polite close | PASS (2/2) |
| Failures | 2: options sentence cut off once (passed on retest); STT misheard a spelled PNR (fix: keyword boost + read-back) |
| Wrong bookings / both actions / write without a yes | **0 / 0 / 0** |

Voice turn latency (LLM first token + TTS first audio, 76 turns): **median 462 ms, p90 534 ms, worst 621 ms.**
Full per-call log with execution IDs: tests/test_log.md.
