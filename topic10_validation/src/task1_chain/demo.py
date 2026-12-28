from src.common.samples import CASES
from src.common.trace import Tracer
from src.task1_chain.chain import run_chain

if __name__ == "__main__":
    tracer = Tracer("task1_chain")
    for name in ("good", "range"):
        print(name, "->", run_chain(CASES[name], tracer))
