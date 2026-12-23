# Architecture (components map)

```mermaid
flowchart LR
    P[Passenger phone / web call] <-->|audio| T[Bolna telephony / WebRTC]
    T --> STT[STT: Deepgram nova-3]
    STT --> LLM[LLM: gpt-5.4-mini<br/>system prompt + rules]
    LLM --> TTS[TTS: ElevenLabs Turbo<br/>Indian English voice]
    TTS --> T
    LLM -->|custom_task tools<br/>pre_call_message fills silence| API[(Mesa Sandbox API<br/>/v1/airline)]
    API --> B1[GET /bookings<br/>verify PNR + last name]
    API --> B2[GET /alternatives<br/>seats_left &gt; 0 only]
    API --> B3[POST /rebook<br/>after clear yes]
    API --> B4[POST /refund<br/>only if all declined + yes]
    LLM -->|Transfer Call| H[Human agent<br/>IndiGo care desk]
    T --> CH[Bolna Call History<br/>transcript, per-turn latency, cost]
```

## Call flow
1. Greet ("Kural from IndiGo"), English first, Tamil on request, state the reason, check it's a good time.
2. Verify: PNR + last name → `get_booking`. 404 → spell again. 2 fails → Transfer.
3. Explain the cancellation (API `message`), apologise → `get_alternative_flights`.
4. Offer up to 3 options with seats_left > 0.
5. Clear yes to ONE option → `rebook_flight` → read back flight, time, seat.
   409 full → re-offer from `available`, get a new yes.
   All declined + yes to refund → `refund_booking` → read amount, days, refund ID char by char.
6. Anything else? → close. Human request / 2 tool failures → Transfer (no tools after).

## Guardrails against invented answers
- Every fact comes from an API `message` / field; the prompt forbids inventing.
- Write tools (`rebook`, `refund`) gated by a confirmation rule in both the prompt and the tool descriptions.
- Rebook and refund are mutually exclusive (prompt + tool descriptions).
- Failure line + human offer on any non-2xx/timeout.
