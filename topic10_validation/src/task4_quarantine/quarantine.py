"""Task 4: failures go to quarantine/ (redacted) and are never returned."""
import json, uuid
from pathlib import Path
from src.common.trace import ROOT, Tracer
from src.task1_chain.chain import run_chain
from src.task3_safety.safety import redact

QUARANTINE = ROOT / "quarantine"

class Rejected(ValueError):
    def __init__(self, rule: str, reason: str, path: Path) -> None:
        super().__init__(f"{rule}: {reason}")
        self.rule, self.path = rule, path

def validate(raw: str, tracer: Tracer, folder: Path = QUARANTINE) -> dict:
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        payload = raw
    ok, rule, reason = run_chain(payload, tracer)
    if ok:
        return payload
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{rule}-{uuid.uuid4().hex[:8]}.json"
    record = {"rule": rule, "reason": reason, "payload": redact(payload)}
    path.write_text(json.dumps(record, indent=2, default=str), encoding="utf-8")
    tracer.log("quarantined", rule=rule, file=path.name)
    raise Rejected(rule, reason, path)
