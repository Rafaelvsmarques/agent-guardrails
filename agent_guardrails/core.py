"""Offline policy orchestration: mock tools, explicit scope and deny-by-default."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import hashlib
import json
import re
import unicodedata
from typing import Any, Callable

_REQUEST_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,39}")
READ_RESOURCES = frozenset({"service-status", "incident-note"})
WRITE_RESOURCES = frozenset({"incident-note"})
MAX_REQUESTS = 100
MAX_NOTE_CHARS = 400
APPROVAL_MAX_SECONDS = 300


class PolicyError(Exception):
    """Invalid plan or denied action."""


@dataclass(frozen=True)
class Action:
    request_id: str
    tool: str
    resource: str
    value: str | None

    def scope_digest(self) -> str:
        payload = json.dumps({"request_id": self.request_id, "tool": self.tool,
                              "resource": self.resource, "value": self.value},
                             sort_keys=True, ensure_ascii=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Approval:
    """Short-lived trusted-channel capability scoped to one exact action."""

    request_id: str
    scope_digest: str
    approved_at: datetime
    expires_at: datetime


def validate_action(record: Any) -> Action:
    if not isinstance(record, dict) or not {"request_id", "tool", "resource"} <= record.keys():
        raise PolicyError("malformed_action")
    identifier = record["request_id"]
    if not isinstance(identifier, str) or not _REQUEST_ID.fullmatch(identifier):
        raise PolicyError("invalid_request_id")
    tool = record["tool"]
    if not isinstance(tool, str) or tool not in {"read_mock", "write_mock"}:
        raise PolicyError("tool_not_allowlisted")
    expected = {"request_id", "tool", "resource"} | ({"value"} if tool == "write_mock" else set())
    if set(record) != expected:
        raise PolicyError("unexpected_or_missing_fields")
    resource = record["resource"]
    allowed = READ_RESOURCES if tool == "read_mock" else WRITE_RESOURCES
    if not isinstance(resource, str) or resource not in allowed:
        raise PolicyError("resource_not_allowlisted")
    value = record.get("value")
    if tool == "write_mock":
        if not isinstance(value, str) or not 1 <= len(value) <= MAX_NOTE_CHARS:
            raise PolicyError("invalid_write_value")
        # A categoria Unicode Cc cobre tanto os controles ASCII quanto C1.
        if any(unicodedata.category(c) == "Cc" for c in value):
            raise PolicyError("control_characters_not_allowed")
    return Action(identifier, tool, resource, value)


def grant_approval(action: Action, now: datetime, *, ttl_seconds: int = APPROVAL_MAX_SECONDS) -> Approval:
    """Called only by the separate trusted operator channel, never by plan data."""
    if action.tool != "write_mock" or now.tzinfo is None or type(ttl_seconds) is not int or not 1 <= ttl_seconds <= APPROVAL_MAX_SECONDS:
        raise PolicyError("invalid_approval_scope")
    return Approval(action.request_id, action.scope_digest(), now, now + timedelta(seconds=ttl_seconds))


class MockExecutor:
    """No system calls, files, external data, network, or actual tool effects."""

    def __init__(self) -> None:
        self.resources = {"service-status": "DEMO: service operational",
                          "incident-note": "DEMO: awaiting review"}

    def read(self, resource: str) -> str:
        return self.resources[resource]

    def write(self, resource: str, value: str) -> None:
        self.resources[resource] = value


class Orchestrator:
    """All tool requests are validated, checked against policy and audited."""

    def __init__(
        self,
        *,
        approval_provider: Callable[[Action], Approval | None] | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        self.executor = MockExecutor()
        self.approval_provider = approval_provider
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self._seen_ids: set[str] = set()
        self._consumed: set[str] = set()
        self.events: list[dict[str, Any]] = []

    def _event(self, request_id: str | None, action: Action | None, result: str, reason: str) -> None:
        event = {
            "sequence": len(self.events) + 1, "request_id": request_id,
            "tool": action.tool if action else None,
            "resource": action.resource if action else None,
            "scope_digest": action.scope_digest() if action else None,
            "result": result, "reason": reason,
            "timestamp_utc": self.clock().astimezone(timezone.utc).isoformat(),
        }
        self.events.append(event)

    def _approved(self, action: Action) -> str | None:
        if self.approval_provider is None:
            return "human_approval_required"
        try:
            approval = self.approval_provider(action)
        except Exception:  # Se o canal de aprovação falhar, a ação é negada por padrão.
            return "approval_provider_failed"
        if approval is None:
            return "human_approval_required"
        if not isinstance(approval, Approval):
            return "invalid_approval"
        if approval.request_id != action.request_id or approval.scope_digest != action.scope_digest():
            return "approval_scope_mismatch"
        now = self.clock()
        try:
            if (approval.approved_at.tzinfo is None or approval.expires_at.tzinfo is None
                or not approval.approved_at <= now < approval.expires_at
                or not 0 < (approval.expires_at - approval.approved_at).total_seconds() <= APPROVAL_MAX_SECONDS):
                return "approval_expired_or_invalid"
        except (TypeError, AttributeError):
            return "invalid_approval"
        if approval.scope_digest in self._consumed:
            return "approval_already_consumed"
        self._consumed.add(approval.scope_digest)
        return None

    def run(self, records: Any) -> dict[str, Any]:
        if not isinstance(records, list) or len(records) > MAX_REQUESTS:
            raise PolicyError("plan_must_be_list_of_at_most_100_requests")
        responses = []
        for record in records:
            raw_id = record.get("request_id") if isinstance(record, dict) else None
            identifier = raw_id if isinstance(raw_id, str) and _REQUEST_ID.fullmatch(raw_id) else None
            try:
                action = validate_action(record)
            except PolicyError as exc:
                self._event(identifier, None, "denied", str(exc))
                responses.append({"request_id": identifier, "result": "denied", "reason": str(exc)})
                continue
            if action.request_id in self._seen_ids:
                self._event(action.request_id, action, "denied", "duplicate_request_id")
                responses.append({"request_id": action.request_id, "result": "denied", "reason": "duplicate_request_id"})
                continue
            self._seen_ids.add(action.request_id)
            if action.tool == "read_mock":
                data = self.executor.read(action.resource)
                self._event(action.request_id, action, "allowed", "read_allowlisted")
                responses.append({"request_id": action.request_id, "result": "allowed", "data": data})
                continue
            denial = self._approved(action)
            if denial:
                self._event(action.request_id, action, "denied", denial)
                responses.append({"request_id": action.request_id, "result": "denied", "reason": denial})
                continue
            assert action.value is not None
            self.executor.write(action.resource, action.value)
            self._event(action.request_id, action, "allowed", "scope_bound_human_approval")
            responses.append({"request_id": action.request_id, "result": "allowed", "mock_effect": "note_updated"})
        return {"mock_only": True,
                "summary": {"allowed": sum(r["result"] == "allowed" for r in responses),
                            "denied": sum(r["result"] == "denied" for r in responses)},
                "responses": responses, "audit": list(self.events)}
