from src.common.samples import CASES
from src.common.trace import Tracer
from src.task3_safety import safety

if __name__ == "__main__":
    tracer = Tracer("task3_safety")
    for name in ("good", "secret", "pii"):
        for check in (safety.no_secrets, safety.no_pii):
            ok, reason = check(CASES[name])
            tracer.log("egress_check", case=name, rule=check.__name__, ok=ok, reason=reason, payload=CASES[name])
            print(tracer.events[-1])
