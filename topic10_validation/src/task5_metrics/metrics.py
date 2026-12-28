"""Task 5: pass rate per validator over 100 runs. Each validator sees every payload."""
import json, random
from src.common.samples import CASES
from src.common.trace import ROOT
from src.task1_chain.chain import CHAIN

def measure(runs: int = 100, seed: int = 10) -> dict:
    if runs < 1:
        raise ValueError("runs must be >= 1")
    rng = random.Random(seed)
    names = list(CASES)
    weights = [30 if n == "good" else 10 for n in names]
    passed = {c.__name__: 0 for c in CHAIN}
    overall = 0
    for _ in range(runs):
        payload = CASES[rng.choices(names, weights)[0]]
        results = [(c.__name__, c(payload)[0]) for c in CHAIN]
        for rule, ok in results:
            passed[rule] += ok
        overall += all(ok for _, ok in results)
    return {"source": "synthetic payloads, not model output", "runs": runs, "seed": seed,
            "pass_rate_pct": {k: round(100 * v / runs, 1) for k, v in passed.items()},
            "overall_pass_pct": round(100 * overall / runs, 1)}

if __name__ == "__main__":
    report = measure()
    (ROOT / "outputs" / "metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
