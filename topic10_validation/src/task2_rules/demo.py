from src.common.samples import CASES
from src.task2_rules import rules

if __name__ == "__main__":
    for rule in (rules.severity_range, rules.known_customer,
                 rules.no_banned_phrases, rules.critical_has_owner):
        for name in ("good", "range", "customer", "banned", "owner"):
            ok, reason = rule(CASES[name])
            print(f"{rule.__name__:20} {name:9} {'PASS' if ok else 'FAIL ' + reason}")
