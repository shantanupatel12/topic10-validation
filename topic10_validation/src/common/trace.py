"""JSONL tracing. Every field is redacted before it is written."""
import json, time
from pathlib import Path
from src.task3_safety.safety import redact

ROOT = Path(__file__).resolve().parents[2]

class Tracer:
    def __init__(self, name: str) -> None:
        self.path = ROOT / "traces" / f"{name}.jsonl"
        self.path.parent.mkdir(exist_ok=True)
        self.events: list[dict] = []

    def log(self, event: str, **data: object) -> None:
        row = {"ts": round(time.time(), 3), "event": event, **redact(data)}
        self.events.append(row)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, default=str) + "\n")
