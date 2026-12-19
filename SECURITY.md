# Security boundaries

This prototype deliberately exposes no actual filesystem, shell, network, credentials or third-party tools. It runs with fictional mock data. Only run trusted Python source; an adversary with arbitrary local Python execution can modify policy, approval provider or memory.

| Risk | Mitigation | Remaining limitation |
| --- | --- | --- |
| Untrusted command or tool request | Strict schema and static allowlist | No real external authorization service |
| Plan claiming approval | Extra fields rejected; approval callback separate | Local process/operator is trusted |
| Changed action after approval | Scope digest includes ID, tool, resource, exact value | Not a signed capability |
| Stale or replayed approval | TTL, request ID tracking and consumed scopes per instance | No persistent/cross-process replay state |
| Prompt-injection-like text | No recursive instruction parsing; mock text remains data | No LLM or language-based attack detection |
| Terminal escape sequence | Control characters rejected in text and JSON escaped for display | Operator may still be socially engineered; approval identity unverified |
| Audit privacy | No raw note body in audit event | Responses can reveal mock notes; digest may expose guesses about short input; logs not signed |
| Resource exhaustion | 256 KiB plan, 100 actions, 400-char write text | Local process and state still require trusted environment |

Approval provider and Python caller are part of the trust boundary. The mocked executor is not resistant to direct invocation by trusted process code. A real implementation must enforce policy at independent service boundaries and require authenticated human approval, strong authorization, tamper-resistant audit and security testing. No production-ready or compliance claim is made.
