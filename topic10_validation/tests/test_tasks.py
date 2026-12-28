import tempfile, time, unittest
from pathlib import Path
from src.common.guardrails import BudgetExceeded, TransientError, check_budget, with_timeout, call_with_retry
from src.common.samples import CASES, FAKE_EMAIL, FAKE_KEY, raw
from src.common.trace import Tracer
from src.stretch_agent.agent import run_agent, scripted
from src.task1_chain.chain import run_chain
from src.task2_rules import rules
from src.task3_safety import safety
from src.task4_quarantine.quarantine import Rejected, validate
from src.task5_metrics.metrics import measure

T = Tracer("tests")

class TaskTests(unittest.TestCase):
    def test_chain_success(self):
        self.assertTrue(run_chain(CASES["good"], T)[0])

    def test_chain_stops_at_first_failure(self):
        both = {**CASES["range"], "customer_id": "C999"}
        self.assertEqual(run_chain(both, T)[1], "severity_range")

    def test_rules(self):
        self.assertTrue(rules.known_customer(CASES["good"])[0])
        self.assertFalse(rules.known_customer(CASES["customer"])[0])
        self.assertFalse(rules.no_banned_phrases(CASES["banned"])[0])
        self.assertFalse(rules.critical_has_owner(CASES["owner"])[0])

    def test_safety(self):
        self.assertTrue(safety.no_pii(CASES["good"])[0])
        self.assertFalse(safety.no_pii(CASES["pii"])[0])
        self.assertFalse(safety.no_secrets(CASES["secret"])[0])
        clean = str(safety.redact({FAKE_EMAIL: [FAKE_KEY]}))
        self.assertNotIn(FAKE_EMAIL, clean)
        self.assertNotIn(FAKE_KEY, clean)

    def test_quarantine(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(validate(raw("good"), T, Path(d))["severity"], 3)
            with self.assertRaises(Rejected) as ctx:
                validate(raw("secret"), T, Path(d))
            self.assertNotIn(FAKE_KEY, ctx.exception.path.read_text())
            with self.assertRaises(Rejected):
                validate("[1]", T, Path(d))

    def test_metrics(self):
        report = measure(100)
        self.assertEqual(report["runs"], 100)
        self.assertLess(report["overall_pass_pct"], 100)
        with self.assertRaises(ValueError):
            measure(0)

    def test_guardrails(self):
        with self.assertRaises(BudgetExceeded):
            check_budget("x" * 100, 1, T)
        with self.assertRaises(TransientError):
            with_timeout(lambda: time.sleep(0.2), 0.02)
        def down():
            raise TransientError("503")
        with self.assertRaises(TransientError):
            call_with_retry(down, T, base_delay=0.01)

    def test_agent(self):
        self.assertEqual(run_agent("x", scripted("good"), T), "send_reply")
        self.assertEqual(run_agent("x", scripted("banned", "banned", "banned"), T), "escalate_to_human")

if __name__ == "__main__":
    unittest.main()
