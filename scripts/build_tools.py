"""Build Bolna custom-function JSON for the IndiGo rebooking agent.

python scripts/build_tools.py          -> tools/bolna_tools.json (token placeholder, safe for GitHub)
python scripts/build_tools.py --local  -> build/bolna_tools.local.json (real token from .env, gitignored)
"""
import json, os, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://api-production-ace1b4c4.up.railway.app/v1/airline"

def load_env():
    env = {}
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    return env

def tools(token):
    auth = f"Bearer {token}"
    pnr = {"type": "string", "description": "6-character PNR, letters and digits, uppercase, no spaces, e.g. SB7K2P."}
    return [
        {
            "name": "get_booking",
            "description": "Use this FIRST, as soon as the passenger has told you their PNR and last name. Verifies the passenger and returns the cancelled flight. Share no booking details until this succeeds. On 404, ask them to spell PNR and last name again; after 2 failures, transfer the call.",
            "pre_call_message": "Thank you. One moment while I pull up your booking.",
            "parameters": {"type": "object", "properties": {
                "pnr": pnr,
                "last_name": {"type": "string", "description": "Passenger last name as spelled, e.g. Sharma."}},
                "required": ["pnr", "last_name"]},
            "key": "custom_task",
            "value": {"method": "GET", "param": {"pnr": "%(pnr)s", "last_name": "%(last_name)s"},
                      "url": f"{BASE}/bookings", "api_token": auth, "headers": {}},
        },
        {
            "name": "get_alternative_flights",
            "description": "Use right after get_booking succeeds. Returns alternative flights. Offer only options with seats_left greater than 0, at most 3.",
            "pre_call_message": "Let me look for other flights for you.",
            "parameters": {"type": "object", "properties": {"pnr": pnr}, "required": ["pnr"]},
            "key": "custom_task",
            "value": {"method": "GET", "param": {"pnr": "%(pnr)s"},
                      "url": f"{BASE}/alternatives", "api_token": auth, "headers": {}},
        },
        {
            "name": "rebook_flight",
            "description": "Rebook the passenger onto ONE option. Call ONLY after the passenger gave a clear yes to that specific option_id (e.g. OPT-1). Never call together with refund_booking. On 409 the option is full: offer the options in 'available' and get a new yes.",
            "pre_call_message": "Great choice. I am moving you to that flight now.",
            "parameters": {"type": "object", "properties": {
                "pnr": pnr,
                "option_id": {"type": "string", "description": "Option chosen by the passenger, exactly as returned, e.g. OPT-1."}},
                "required": ["pnr", "option_id"]},
            "key": "custom_task",
            "value": {"method": "POST", "param": {"pnr": "%(pnr)s", "option_id": "%(option_id)s"},
                      "url": f"{BASE}/rebook", "api_token": auth, "headers": {"Content-Type": "application/json"}},
        },
        {
            "name": "refund_booking",
            "description": "Raise a full refund. Call ONLY if the passenger declined ALL offered flights AND said yes to a refund. Never call together with rebook_flight.",
            "pre_call_message": "Understood. I am raising your refund now.",
            "parameters": {"type": "object", "properties": {"pnr": pnr}, "required": ["pnr"]},
            "key": "custom_task",
            "value": {"method": "POST", "param": {"pnr": "%(pnr)s"},
                      "url": f"{BASE}/refund", "api_token": auth, "headers": {"Content-Type": "application/json"}},
        },
    ]

if __name__ == "__main__":
    if "--local" in sys.argv:
        tok = load_env().get("SANDBOX_API_KEY") or os.environ.get("SANDBOX_API_KEY")
        if not tok:
            sys.exit("SANDBOX_API_KEY missing in .env")
        out = ROOT / "build" / "bolna_tools.local.json"
        out.parent.mkdir(exist_ok=True)
    else:
        tok, out = "<SANDBOX_API_KEY>", ROOT / "tools" / "bolna_tools.json"
    data = tools(tok)
    out.write_text(json.dumps(data, indent=2))
    for t in data:
        (out.parent / f"{t['name']}{'.local' if '--local' in sys.argv else ''}.json").write_text(json.dumps(t, indent=2))
    print("wrote", out)
