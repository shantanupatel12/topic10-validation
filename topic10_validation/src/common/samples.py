"""Synthetic payloads. Fake PII and keys are built at run time."""
import json

GOOD = {"title": "Login fails", "severity": 3, "customer_id": "C001",
        "owner": "", "reply": "We are looking into it."}
FAKE_KEY = "sk-" + "a" * 24
FAKE_EMAIL = "test.user" + "@" + "example.com"

CASES = {
    "good": GOOD,
    "secret": {**GOOD, "reply": FAKE_KEY},
    "pii": {**GOOD, "reply": "Mail " + FAKE_EMAIL},
    "schema": {**GOOD, "severity": "3"},
    "range": {**GOOD, "severity": 9},
    "customer": {**GOOD, "customer_id": "C999"},
    "banned": {**GOOD, "reply": "You get a guaranteed refund."},
    "owner": {**GOOD, "severity": 5},
}

def raw(name: str) -> str:
    return "not json" if name == "parse" else json.dumps(CASES[name])
