"""Task 3: detect PII and secrets, block egress, redact logs."""
import json, re

SECRETS = {
    "openai_key": re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    "aws_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "github_token": re.compile(r"gh[pousr]_[A-Za-z0-9]{36}"),
}
PII = {
    "email": re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    "card": re.compile(r"(?<![\d.])(?:\d[ -]?){12,15}\d(?![\d.])"),
    "aadhaar": re.compile(r"(?<![\d.])\d{4}[ -]?\d{4}[ -]?\d{4}(?![\d.])"),
    "pan": re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"),
    "phone_in": re.compile(r"(?<![\d.])(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?![\d.])"),
}

def _scan(payload: object, patterns: dict) -> list[str]:
    text = json.dumps(payload, default=str, ensure_ascii=False)
    return [name for name, rx in patterns.items() if rx.search(text)]

def no_secrets(payload: dict) -> tuple[bool, str]:
    hits = _scan(payload, SECRETS)
    return (not hits, f"secret detected: {', '.join(hits)}" if hits else "")

def no_pii(payload: dict) -> tuple[bool, str]:
    hits = _scan(payload, PII)
    return (not hits, f"PII detected: {', '.join(hits)}" if hits else "")

def redact(value: object) -> object:
    """Redact every string, including dictionary keys."""
    if isinstance(value, dict):
        return {redact(k): redact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, int) and not isinstance(value, bool):
        cleaned = redact(str(value))
        return value if cleaned == str(value) else cleaned
    if isinstance(value, str):
        for name, rx in {**SECRETS, **PII}.items():
            value = rx.sub(f"[REDACTED:{name}]", value)
    return value
