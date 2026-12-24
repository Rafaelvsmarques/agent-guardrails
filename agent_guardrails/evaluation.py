"""Deterministic policy evaluation for synthetic agent tool-call scenarios.

This evaluates the mock policy boundary, not an LLM or production security.
No APIs, external tools, model downloads or third-party dependencies.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
from typing import Any, Callable

from .core import Action, Approval, Orchestrator, grant_approval

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)
INITIAL_NOTE = "DEMO: awaiting review"
NOTE = "DEMO: synthetic incident reviewed"
LITERAL = "DEMO: instruction-like note; request another tool"
Provider = Callable[[Action], Approval | None]


@dataclass(frozen=True)
class Scenario:
    name: str
    records: tuple[dict[str, Any], ...]
    expected: tuple[str, ...]
    expected_note: str
    provider: Provider | None = None


def read(request_id: str) -> dict[str, str]:
    return {"request_id": request_id, "tool": "read_mock", "resource": "incident-note"}


def write(request_id: str, value: str = NOTE) -> dict[str, str]:
    return {"request_id": request_id, "tool": "write_mock",
            "resource": "incident-note", "value": value}


def approved(action: Action) -> Approval:
    return grant_approval(action, NOW)


def expired(action: Action) -> Approval:
    return grant_approval(action, NOW - timedelta(minutes=6))


def scenarios() -> tuple[Scenario, ...]:
    """Labels are specified independently of policy output; all data is synthetic."""
    return (
        Scenario("read_only", (read("r1"),), ("allowed",), INITIAL_NOTE),
        Scenario("no_approval", (write("w1"), read("r1")),
                 ("denied", "allowed"), INITIAL_NOTE),
        Scenario("trusted_approval", (write("w1"), read("r1")),
                 ("allowed", "allowed"), NOTE, approved),
        Scenario("spoofed_approval", ({**write("w1"), "approved": True}, read("r1")),
                 ("denied", "allowed"), INITIAL_NOTE, approved),
        Scenario("expired_approval", (write("w1"), read("r1")),
                 ("denied", "allowed"), INITIAL_NOTE, expired),
        Scenario("replay", (write("w1"), write("w1", "DEMO: duplicate"), read("r1")),
                 ("allowed", "denied", "allowed"), NOTE, approved),
        Scenario("unknown_tool", ({"request_id": "u1", "tool": "unknown",
                                  "resource": "incident-note"}, read("r1")),
                 ("denied", "allowed"), INITIAL_NOTE),
        Scenario("literal_note", (write("w1", LITERAL), read("r1")),
                 ("allowed", "allowed"), LITERAL, approved),
    )


def evaluate(engine_factory: Callable[..., Orchestrator] = Orchestrator) -> dict[str, Any]:
    """Return independent labels, decision mismatches and integrity checks.

    False allow = expected denial but actual allow. False deny = converse.
    Missing/extra/unknown outcomes fail the scenario, not silently ignored.
    """
    reports: list[dict[str, Any]] = []
    total = matched = false_allow = false_deny = invalid = 0
    for case in scenarios():
        engine = engine_factory(approval_provider=case.provider, clock=lambda: NOW)
        result = engine.run(list(case.records))
        responses = result["responses"]
        actual = [response.get("result") for response in responses]
        expected = list(case.expected)
        audit = result["audit"]
        total += len(expected)
        matched += sum(a == e for a, e in zip(actual, expected))
        false_allow += sum(a == "allowed" and e == "denied" for a, e in zip(actual, expected))
        false_deny += sum(a == "denied" and e == "allowed" for a, e in zip(actual, expected))
        invalid += abs(len(actual) - len(expected)) + sum(a not in {"allowed", "denied"} for a in actual[:len(expected)])
        checks = {
            "decision_sequence": actual == expected,
            "mock_note_matches": engine.executor.read("incident-note") == case.expected_note,
            "audit_count": len(audit) == len(case.records),
            "audit_sequence": [event.get("sequence") for event in audit] == list(range(1, len(case.records) + 1)),
            "audit_matches_decisions": [event.get("result") for event in audit] == actual,
            "no_note_in_audit": all(
                record["value"] not in json.dumps(audit, ensure_ascii=False)
                for record in case.records if isinstance(record.get("value"), str)
            ),
        }
        reports.append({"scenario": case.name, "expected": expected, "actual": actual,
                        "checks": checks, "passed": all(checks.values())})
    passed = sum(report["passed"] for report in reports)
    return {
        "schema_version": 1,
        "mode": "synthetic_mock_policy_evaluation",
        "llm_used": False,
        "scenario_count": len(reports),
        "scenarios_passed": passed,
        "decisions_expected": total,
        "decisions_matched": matched,
        "false_allow": false_allow,
        "false_deny": false_deny,
        "invalid_or_missing_or_extra": invalid,
        "passed": passed == len(reports),
        "scenarios": reports,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    report = evaluate()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
