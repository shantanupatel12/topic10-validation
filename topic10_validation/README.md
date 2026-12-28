# Topic 10: Implement Validation in Code

## Setup
Python 3.10+. The offline run uses only the standard library.
For `--live`: `pip install -r requirements.txt` and set `OPENAI_API_KEY`.

## Run (Git Bash on Windows)
    ./run_all.sh                 # tests and every task (PY=python3 ./run_all.sh if needed)
    python -m src.task1_chain.demo
    python -m src.task2_rules.demo
    python -m src.task3_safety.demo
    python -m src.task4_quarantine.demo
    python -m src.task5_metrics.metrics
    python -m src.stretch_agent.agent [--live]

## Design
Order: secrets, PII, schema, severity range, known customer, banned phrases, critical owner.
The chain stops at the first failure. Metrics run every validator independently.

## Reflection
A model reply should be treated as untrusted input. This project puts a fixed chain of small validators between the reply and the application, and each one returns a pass flag with a reason. Small functions are easy to test alone and easy to reorder, and the logs show exactly which rule stopped a payload.

Order matters. The safety checks run first, so sensitive content is identified as such even when the payload is also malformed. Everything written to traces or quarantine passes through redaction, because a quarantine folder containing raw secrets would only move the leak somewhere else.

The schema check rejects missing fields, extra fields and wrong types, including a severity sent as a string. Business rules then cover what a schema does not: a known customer, forbidden promises, and an owner for critical tickets. A rejected reply is never returned. The pipeline asks for a correction up to a fixed step limit and then raises an error, and the small agent responds by escalating to a person.

The limits are real. Regular expressions miss unusual formats and can flag harmless numbers. Banned phrase matching is easy to evade by rewording. The metrics come from synthetic payloads with a chosen mix of faults, so they show that the validators work and not how often a real model fails. The thread timeout stops waiting but cannot kill the running call. The agent is a stand-in and is not the Topic 1 loop.

Next improvements would be a live model run, a stronger PII detector, rule configuration outside the code, and latency measurements per validator.

## Test output
```
test_agent (tests.test_tasks.TaskTests.test_agent) ... ok
test_chain_stops_at_first_failure (tests.test_tasks.TaskTests.test_chain_stops_at_first_failure) ... ok
test_chain_success (tests.test_tasks.TaskTests.test_chain_success) ... ok
test_guardrails (tests.test_tasks.TaskTests.test_guardrails) ... ok
test_metrics (tests.test_tasks.TaskTests.test_metrics) ... ok
test_quarantine (tests.test_tasks.TaskTests.test_quarantine) ... ok
test_rules (tests.test_tasks.TaskTests.test_rules) ... ok
test_safety (tests.test_tasks.TaskTests.test_safety) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.060s

OK
```


## Browser dashboard

A lightweight browser dashboard is available for demonstrating the validation pipeline.
It uses synthetic sample payloads and does not require an API key.

Run locally from this directory:

```bash
python dashboard.py
```

Then open `http://localhost:10000`. The dashboard shows deterministic validator
pass rates over 100 synthetic runs and lets you test the sample valid/invalid payloads.
Rejected payloads are redacted and written to `quarantine/`; they are not returned.
