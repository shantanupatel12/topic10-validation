from src.common.samples import CASES, raw
from src.common.trace import Tracer
from src.task4_quarantine.quarantine import Rejected, validate

if __name__ == "__main__":
    tracer = Tracer("task4_quarantine")
    for name in [*CASES, "parse"]:
        try:
            validate(raw(name), tracer)
            print(name, "-> RETURNED")
        except Rejected as e:
            print(name, "-> QUARANTINED", e.path.name)
