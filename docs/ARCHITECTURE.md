# Architecture and decision records / Arquitetura e decisões

## Scenario
A fictional support agent can view a synthetic service status and incident note; updating the note must be approved by a human operator. This illustrates authorization in tool orchestration, not a real enterprise agent or a production security boundary.

## ADR-001: explicit structured input, no LLM
A list of JSON actions is untrusted input. Reject duplicate keys and non-JSON numeric constants during parsing; cap file size and action count. Reject unknown fields and invalid types. This baseline makes control behavior testable and repeatable without an LLM, credentials or network calls.

## ADR-002: deny by default at tool boundary
The orchestrator checks action shape, explicit tool/resource allowlists, and an approval gate for write operations. Only fixed mock resources are exposed. Text stored in a note or returned from a read is not executed or recursively parsed. The mock executor only updates process-local state.

## ADR-003: scoped, short-lived approval
A trusted caller separately grants a capability with request ID, exact content scope digest, issue/expiry times (max 300 seconds). The plan cannot mint it. An interactive terminal shows the exact action, asks for the corresponding phrase, and refuses redirected input. Valid request IDs are single-use per orchestration instance. Real-world identity verification, signatures and durable anti-replay require additional systems.

## ADR-004: audit decisions
Record allow/deny outcomes and reasons, not note bodies, along with sequence, UTC time and scope digest. A future hardened audit should store authorized events with retention, access control and integrity guarantees. The current returned data is not tamper-proof or suitable for regulatory evidence.

## Baseline metrics
For the fictional demo, no-human baseline gives 2 allowed actions and 3 denials. Test scenarios verify approval scope mismatch, expiry, duplicate ID, forbidden tools/resources, spoofed approval fields, invalid values, injection-like stored text, and fail-closed provider error. These counts are test evidence for the designed policy; they are not cybersecurity effectiveness rates.

## Roadmap
1. Independently review policy test cases and model invariants.
2. Design authenticated human approval service and signed, single-use capabilities.
3. Implement independent authorization at each real tool boundary, with least privilege.
4. Introduce durable tamper-evident audit storage and safe retention/redaction.
5. Add a model adapter whose outputs remain untrusted structured requests.
6. Conduct adversarial security testing before considering deployment.

## Business hypothesis
Potential application: support and automation teams reviewing controlled tool integrations. Mature products already offer RBAC, policy engines, identity, audit and approval workflows. The prototype demonstrates a mechanism only; no customer uptake, deployment, return on investment or production safety is claimed.
