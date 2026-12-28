"""Token budget, per-call timeout and capped exponential backoff."""
import concurrent.futures as cf
import time
from typing import Callable, TypeVar
from src.common.trace import Tracer

T = TypeVar("T")

class BudgetExceeded(RuntimeError): pass
class TransientError(RuntimeError): pass

def check_budget(text: str, limit: int, tracer: Tracer) -> None:
    used = len(text) // 3 + 1  # conservative estimate
    if used > limit:
        tracer.log("budget_rejected", estimated=used, limit=limit)
        raise BudgetExceeded(f"estimated {used} tokens > budget {limit}")

def with_timeout(fn: Callable[[], T], seconds: float) -> T:
    pool = cf.ThreadPoolExecutor(max_workers=1)
    try:
        return pool.submit(fn).result(timeout=seconds)
    except cf.TimeoutError:
        raise TransientError(f"timeout after {seconds}s") from None
    finally:
        pool.shutdown(wait=False, cancel_futures=True)

def call_with_retry(fn: Callable[[], T], tracer: Tracer, attempts: int = 3,
                    timeout: float = 20.0, base_delay: float = 0.5) -> T:
    for n in range(1, attempts + 1):
        try:
            return with_timeout(fn, timeout)
        except TransientError as e:
            tracer.log("transient_error", attempt=n, error=str(e))
            if n == attempts:
                raise
            delay = base_delay * 2 ** (n - 1)
            tracer.log("backoff", seconds=delay)
            time.sleep(delay)
    raise ValueError("attempts must be >= 1")
