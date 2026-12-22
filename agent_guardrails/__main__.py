"""Run structured, untrusted plans locally; approval uses a separate terminal channel."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

from .core import Action, Approval, Orchestrator, PolicyError, grant_approval


def unique_fields(pairs):
    data = {}
    for k, v in pairs:
        if k in data:
            raise PolicyError("duplicate_json_key")
        data[k] = v
    return data


def reject_non_json_constant(_value):
    # PT-BR: O parser aceita extensões numéricas que não pertencem ao JSON.
    # EN: Reject non-standard numeric constants at the parsing boundary.
    raise PolicyError("invalid_json_constant")


def load_plan(path):
    with Path(path).open("rb") as f:
        raw = f.read(256 * 1024 + 1)
    if len(raw) > 256 * 1024:
        raise PolicyError("plan_too_large")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields,
                      parse_constant=reject_non_json_constant)


def interactive_approval(action: Action) -> Approval | None:
    # Entrada redirecionada não é um canal válido de aprovação humana.
    if not sys.stdin.isatty():
        return None
    print("Review exact MOCK write scope (no external effects):", file=sys.stderr)
    print(json.dumps({"request_id": action.request_id, "tool": action.tool,
                      "resource": action.resource, "value": action.value,
                      "scope_digest": action.scope_digest()}, ensure_ascii=True), file=sys.stderr)
    print(f"Type APPROVE {action.request_id} to allow this one action, or press Enter to deny: ", end="", file=sys.stderr, flush=True)
    if sys.stdin.readline().strip() == f"APPROVE {action.request_id}":
        return grant_approval(action, datetime.now(timezone.utc))
    return None


def main():
    parser = argparse.ArgumentParser(description="Evaluate a structured untrusted plan using mock tools only.")
    parser.add_argument("plan")
    parser.add_argument("--interactive", action="store_true", help="Ask for one-action approval via terminal")
    args = parser.parse_args()
    try:
        plan = load_plan(args.plan)
        report = Orchestrator(approval_provider=interactive_approval if args.interactive else None).run(plan)
        print(json.dumps(report, indent=2, ensure_ascii=True, allow_nan=False))
        return 1 if report["summary"]["denied"] else 0
    except (PolicyError, ValueError, OSError, RecursionError) as e:
        print(f"Agent Guardrails: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
