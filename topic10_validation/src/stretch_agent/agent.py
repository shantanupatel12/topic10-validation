"""Stretch: validation changes what a minimal agent does."""
import argparse
from src.common.pipeline import Model, generate, live_model
from src.common.samples import raw
from src.common.trace import Tracer
from src.task4_quarantine.quarantine import Rejected

def run_agent(goal: str, model: Model, tracer: Tracer) -> str:
    try:
        ticket = generate(goal, model, tracer)
    except Rejected:
        action = "escalate_to_human"
    else:
        action = "page_oncall" if ticket["severity"] >= 4 else "send_reply"
    tracer.log("tool_call", tool=action)
    return action

def scripted(*names: str) -> Model:
    replies = iter(names)
    return lambda prompt: raw(next(replies))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--live", action="store_true")
    live = p.parse_args().live
    tracer = Tracer("stretch_agent")
    goal = "Customer C001 cannot log in."
    models = {"live": live_model()} if live else {
        "repaired": scripted("range", "good"), "always_bad": scripted("banned", "banned", "banned")}
    for label, model in models.items():
        print(label, "->", run_agent(goal, model, tracer))
