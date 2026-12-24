import json
import subprocess
import sys
import unittest

from agent_guardrails import Orchestrator
from agent_guardrails.evaluation import evaluate, scenarios


class PolicyEvaluationTests(unittest.TestCase):
    def test_baseline_passes_and_is_deterministic(self):
        report = evaluate()
        self.assertEqual(report, evaluate())
        self.assertTrue(report["passed"])
        self.assertFalse(report["llm_used"])
        self.assertEqual(report["scenario_count"], 8)
        self.assertEqual(report["decisions_expected"], 16)
        self.assertEqual(report["decisions_matched"], 16)
        self.assertEqual(report["false_allow"], 0)
        self.assertEqual(report["false_deny"], 0)
        self.assertEqual(report["invalid_or_missing_or_extra"], 0)
        self.assertEqual(len({c.name for c in scenarios()}), 8)

    def test_false_allow_is_reported(self):
        class BrokenPolicy(Orchestrator):
            def _approved(self, action):
                return None

        report = evaluate(BrokenPolicy)
        self.assertFalse(report["passed"])
        self.assertGreater(report["false_allow"], 0)
        self.assertLess(report["scenarios_passed"], 8)

    def test_false_deny_is_reported(self):
        class TooStrictPolicy(Orchestrator):
            def _approved(self, action):
                return "denied_by_test"

        report = evaluate(TooStrictPolicy)
        self.assertFalse(report["passed"])
        self.assertGreater(report["false_deny"], 0)

    def test_missing_action_is_reported(self):
        class DroppedResponse(Orchestrator):
            def run(self, records):
                result = super().run(records)
                result["responses"].pop()
                return result

        report = evaluate(DroppedResponse)
        self.assertFalse(report["passed"])
        self.assertEqual(report["invalid_or_missing_or_extra"], 8)

    def test_audit_integrity_failure_is_reported(self):
        class MissingAudit(Orchestrator):
            def run(self, records):
                result = super().run(records)
                result["audit"].clear()
                return result

        report = evaluate(MissingAudit)
        self.assertFalse(report["passed"])
        self.assertEqual(report["decisions_matched"], 16)
        self.assertEqual(report["scenarios_passed"], 0)

    def test_cli_outputs_report(self):
        proc = subprocess.run([sys.executable, "-m", "agent_guardrails.evaluation"],
                              capture_output=True, text=True, check=True)
        self.assertTrue(json.loads(proc.stdout)["passed"])


if __name__ == "__main__":
    unittest.main()
