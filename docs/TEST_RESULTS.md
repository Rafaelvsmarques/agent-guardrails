# Local test run / Execução local

Python 3.12.16

Command: `python -m unittest discover -s tests -v`

Exit code: 0

```text
test_allowlisted_read (test_guardrails.GuardrailTests.test_allowlisted_read) ... ok
test_approval_duration_bounded (test_guardrails.GuardrailTests.test_approval_duration_bounded) ... ok
test_approved_write_and_readback (test_guardrails.GuardrailTests.test_approved_write_and_readback) ... ok
test_audit_no_note_content_and_denials (test_guardrails.GuardrailTests.test_audit_no_note_content_and_denials) ... ok
test_cli_demo_and_noninteractive_approval_denied (test_guardrails.GuardrailTests.test_cli_demo_and_noninteractive_approval_denied) ... ok
test_cli_reject_duplicate_json_keys (test_guardrails.GuardrailTests.test_cli_reject_duplicate_json_keys) ... ok
test_cli_reject_non_json_constants (test_guardrails.GuardrailTests.test_cli_reject_non_json_constants) ... ok
test_expired_approval_denied (test_guardrails.GuardrailTests.test_expired_approval_denied) ... ok
test_future_approval_denied (test_guardrails.GuardrailTests.test_future_approval_denied) ... ok
test_invalid_provider_fails_closed (test_guardrails.GuardrailTests.test_invalid_provider_fails_closed) ... ok
test_invalid_types_control_chars_oversize (test_guardrails.GuardrailTests.test_invalid_types_control_chars_oversize) ... ok
test_plan_limit (test_guardrails.GuardrailTests.test_plan_limit) ... ok
test_prompt_injection_text_cannot_create_tool_action (test_guardrails.GuardrailTests.test_prompt_injection_text_cannot_create_tool_action) ... ok
test_replay_denied (test_guardrails.GuardrailTests.test_replay_denied) ... ok
test_scope_binds_request_id (test_guardrails.GuardrailTests.test_scope_binds_request_id) ... ok
test_scope_binds_value (test_guardrails.GuardrailTests.test_scope_binds_value) ... ok
test_spoofed_approval_in_plan_is_rejected (test_guardrails.GuardrailTests.test_spoofed_approval_in_plan_is_rejected) ... ok
test_tool_and_resource_denied_without_approval_request (test_guardrails.GuardrailTests.test_tool_and_resource_denied_without_approval_request) ... ok
test_unicode_control_characters_denied (test_guardrails.GuardrailTests.test_unicode_control_characters_denied) ... ok
test_write_denied_by_default (test_guardrails.GuardrailTests.test_write_denied_by_default) ... ok

----------------------------------------------------------------------
Ran 20 tests in 0.234s

OK
```

This local run uses simulated approval providers and checks CLI denial for redirected input. Full real-terminal interaction was not exercised in this run.
