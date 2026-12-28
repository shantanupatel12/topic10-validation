"""Task 1: composable validators run in a fixed order, stop at first failure."""
from typing import Callable
from src.common.trace import Tracer
from src.task2_rules import rules
from src.task3_safety import safety

Validator = Callable[[dict], tuple[bool, str]]

CHAIN: list[Validator] = [
    safety.no_secrets, safety.no_pii, rules.schema, rules.severity_range,
    rules.known_customer, rules.no_banned_phrases, rules.critical_has_owner,
]

def run_chain(payload: dict, tracer: Tracer, chain: list[Validator] = CHAIN) -> tuple[bool, str, str]:
    """Return (ok, failing_rule, reason)."""
    if not isinstance(payload, dict):
        return False, "parse", "payload is not a JSON object"
    for check in chain:
        ok, reason = check(payload)
        tracer.log("validator", rule=check.__name__, ok=ok, reason=reason)
        if not ok:
            return False, check.__name__, reason
    return True, "", ""
