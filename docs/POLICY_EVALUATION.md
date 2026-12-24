# Policy evaluation lab / Laboratório de avaliação de políticas

A reproducible academic exercise connecting agent tool authorization, human approval and evaluation. It extends the existing offline guardrails engine without modifying its policy. **No LLM or external tools are called.** Not a production security assessment or a verified DIO-assigned activity.

## Reproduce / Reproduzir

Python 3.10+, no dependencies, no network:

```sh
python -m agent_guardrails.evaluation
python -m unittest discover -s tests -v
```

Redirect the first command to a JSON file to compare revisions. Exit 0 means all scenario checks passed; exit 1 means at least one failed. The fixed clock and synthetic records make the report deterministic.

## What the report measures

Eight independently labelled scenarios: read-only, no approval, trusted approval, spoofed approval, expired approval, replay, unknown tool, and literal note. Six checks per scenario cover the decision sequence, final mock note, audit size, audit order, decision agreement and absence of synthetic note bodies in the audit.

False allow = a denial label is incorrectly allowed; false deny = an allowed label is denied. Counters are positional and missing, extra or unknown responses fail the scenario. These are not general security efficacy rates or model-quality metrics. Tests inject deliberately broken mock policies to show that the evaluator detects both false allows and false denials, dropped responses and audit loss.

## Local evidence / Evidência local

Python 3.12.16; base 36ce95a5d91d5e3403c9372c3dbf0e11de2288a3.
- Original suite: 20 passing tests.
- Extended suite: 26 passing tests.
- 8/8 scenarios passed; 16/16 expected decisions matched; 0 false allows, 0 false denials in these designed cases.
- No paid service, model, credential or production data. Remote CI is not asserted here.

The extension and tests were prepared with AI coding assistance; independent review and reproduction by the project owner remain recommended.
