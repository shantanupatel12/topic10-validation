"""Log evidence for step limit, timeout, retry and token budget."""
import time
from src.common.guardrails import BudgetExceeded, TransientError, call_with_retry, check_budget
from src.common.pipeline import generate
from src.common.samples import raw
from src.common.trace import Tracer
from src.task4_quarantine.quarantine import Rejected

if __name__ == "__main__":
    tracer = Tracer("guardrails")
    for fn in (lambda: check_budget("x" * 600, 50, tracer),
               lambda: call_with_retry(lambda: time.sleep(0.2), tracer, timeout=0.05, base_delay=0.05),
               lambda: generate("x", lambda p: raw("range"), tracer)):
        try:
            fn()
        except (BudgetExceeded, TransientError, Rejected) as e:
            print("stopped:", e)
    for row in tracer.events:
        if row["event"] != "validator":
            print(row)
