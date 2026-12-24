# Agent Guardrails

[Executar](#run--executar) · [Plano de exemplo](examples/plan.json) · [Política](#policy--política) · [Auditoria](#audit--auditoria) · [Avaliação](#academic-policy-evaluation--avaliação-acadêmica)

### Quem autoriza uma escrita?

Uma solicitação pode pedir uma alteração, mas só uma aprovação independente libera a escrita simulada. Execute o mesmo plano com e sem `--interactive` e compare as decisões no registro de auditoria.

Protótipo que demonstra uma fronteira explícita entre uma solicitação não confiável e a execução de ferramentas. As únicas ferramentas disponíveis são simulações locais de leitura e escrita. As escritas exigem aprovação explícita via canal separado, com escopo vinculado à solicitação, e toda decisão gera evento de auditoria.

A prototype demonstrating an explicit boundary between an untrusted request and tool execution. It uses only in-memory mock reads and writes, separate action-scoped approval for writes, and a decision audit trail. There is **no LLM, network access, shell execution, real external tool integration, or persistent effect**.

## Run / Executar

Python 3.10+; no third-party package needed. Run from the project directory.

```sh
python -m agent_guardrails examples/plan.json
python -m agent_guardrails examples/plan.json --interactive
python -m unittest discover -s tests -v
```

By default the provided plan results in two allowed reads and three denials. With `--interactive` in a real terminal, review the exact displayed write and type the specific approval phrase to allow one mock note update. Press Enter to deny. Redirected input is not accepted as interactive approval. This lab does not verify the operator's identity.

A demonstração deliberadamente contém ações negadas. O modo interativo permite confirmar somente uma escrita simulada, por solicitação e conteúdo; a ferramenta não altera sistemas reais.

The output is JSON, including responses and audit events. Exit 0 = all actions allowed; 1 = one or more denied; 2 = invalid plan or IO failure.

## Policy / Política

| Tool | Allowed resource | Approval |
| --- | --- | --- |
| read_mock | service-status, incident-note | No |
| write_mock | incident-note | Required; scoped to exact ID, tool, resource and note |
| All others | None | Deny |

Plans are untrusted JSON arrays of up to 100 actions (256 KiB file limit). Exact field sets and types are enforced. Write text is at most 400 characters, excluding control characters. Extra fields such as `approved: true` never count as approval. The policy is fixed in trusted application code.

## Flow / Fluxo

```mermaid
flowchart TD
    P[Untrusted structured plan] --> V[Typed validation]
    V --> A{Tool and resource allowed?}
    A -->|No| D[Denied audit event]
    A -->|Yes| W{Mock write?}
    W -->|Yes| H[Separate operator approval]
    H --> S{Exact scope and valid expiry?}
    S -->|No| D
    S -->|Yes| T[In-memory mock tool]
    W -->|No| T
    T --> L[Allowed audit event and response]
```

Approval is tied to a SHA-256 digest of request ID, tool, resource and value. It has a maximum five-minute lifetime and cannot be reused within the orchestration session. A separate Python approval-provider callback represents the trusted operator channel; tests use explicitly simulated providers.

## Prompt injection exercise / Exercício de injeção de prompt

The sample includes an unknown tool and a write request with an embedded spoofed approval field; both are denied. If approved separately, arbitrary note text remains literal mock data. It is never interpreted as a new action, even if it contains instruction-like text.

This is deterministic structural enforcement, **not** an LLM prompt-injection detector or a general solution to adversarial agents. A real system must enforce authorization at its own tool/service boundary and protect trust channels.

## Audit / Auditoria

Events contain sequence, validated request ID, tool/resource, scope digest, UTC timestamp, outcome and reason. The note body is excluded from audit events; read responses may contain note data. Use fictional data only. Logs are currently in-memory; no signing, tamper-resistant storage or cross-session replay prevention.

## Academic policy evaluation / Avaliação acadêmica

Run `python -m agent_guardrails.evaluation` for a reproducible JSON report of eight synthetic scenarios with expected decisions, false allows/denials and audit checks. This evaluates the mock policy boundary, not an LLM or production security. See [evaluation methodology and local evidence](docs/POLICY_EVALUATION.md).

## Documentation

- [Architecture and roadmap](docs/ARCHITECTURE.md)
- [Security limitations](SECURITY.md)
- [AI usage](AI_USAGE.md)
- [Interview guide](INTERVIEW_GUIDE.md)
- [Local test evidence](docs/TEST_RESULTS.md)

**Verification / Verificação:** 26 automated tests passed locally in the validated revision; the [GitHub Actions test run](https://github.com/Rafaelvsmarques/agent-guardrails/actions/runs/51615559936) also completed successfully. Results are scoped to that revision and mock policy boundary; they do not certify real agent security. MIT licensed.
