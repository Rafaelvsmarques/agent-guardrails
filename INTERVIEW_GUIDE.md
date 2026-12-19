# Interview and learning guide / Guia de entrevistas

Relevant areas: support automation, junior software development, applied AI governance and defensive security. This is AI-assisted educational code, not proof of production experience.

1. Why treat agent output as untrusted? A model or user-provided plan can contain unexpected tool names, arguments or instructions; the executor must independently authorize actions.
2. What's the difference between validation and authorization? Validation checks shape and types; authorization checks whether the tool, resource and requested effect are permitted.
3. Why separate approval from the plan? If untrusted data can claim its own privileges, the boundary is meaningless. A trusted channel must issue approval.
4. What does scope binding accomplish? Exact action digest prevents using a grant for a different note, resource, tool or ID. A digest is not sufficient authentication alone.
5. Why time-limited and single-use? To reduce replay of stale authorizations. The current scope is only in-memory and per process.
6. Is this a prompt-injection detector? No. It treats text only as data and has no LLM. It demonstrates structural enforcement rather than detection.
7. Why audit denials? They are important to investigate attempted policy violations and understand model/tool behavior, while avoiding unnecessary sensitive payloads.

Exercises: Add a new mock read-only resource and write tests for read/write policy; show why a changed payload fails scope comparison; simulate a provider failure; explain why a real tool must perform its own authorization; design persistent replay protection.

Truthful profile summary: "AI-assisted Python mock agent orchestration lab with typed allowlist validation, scope-bound operator approval, fail-closed policy decisions and audited synthetic tool effects."
