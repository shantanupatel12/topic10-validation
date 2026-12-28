"""Task 2: schema check plus domain rules."""
Result = tuple[bool, str]

CUSTOMERS = {"C001", "C002", "C003"}
BANNED = ("guaranteed refund", "legal advice", "delete all data")
FIELDS = {"title": str, "severity": int, "customer_id": str, "owner": str, "reply": str}

def schema(p: dict) -> Result:
    if set(p) != set(FIELDS):
        return False, f"fields must be exactly {sorted(FIELDS)}"
    bad = [k for k, t in FIELDS.items() if type(p[k]) is not t]
    return (not bad, f"wrong type: {bad}" if bad else "")

def severity_range(p: dict) -> Result:
    s = p.get("severity")
    ok = type(s) is int and 1 <= s <= 5
    return ok, "" if ok else "severity must be an integer 1-5"

def known_customer(p: dict) -> Result:
    c = p.get("customer_id")
    ok = isinstance(c, str) and c in CUSTOMERS
    return ok, "" if ok else "unknown customer_id"

def no_banned_phrases(p: dict) -> Result:
    text = f"{p.get('title', '')} {p.get('reply', '')}".lower()
    hits = [b for b in BANNED if b in text]
    return (not hits, f"forbidden phrase: {hits}" if hits else "")

def critical_has_owner(p: dict) -> Result:
    s, owner = p.get("severity"), p.get("owner")
    ok = not (type(s) is int and s >= 4) or (isinstance(owner, str) and bool(owner.strip()))
    return ok, "" if ok else "severity 4-5 needs an owner"
