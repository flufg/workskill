# Linux client development

Install the complete directories for the tasks you use. Each skill accepts
the necessary inputs directly, so you can start from a requirement, a design,
a module, or a code change.

| Task | Input and handoff | Skill |
| --- | --- | --- |
| Scope a requirement | Use the source requirement and platform constraints. Carry the requirement IDs, module boundaries, and unresolved items into design. | [`linux-client-request-analyzer`](../skills/linux-client-request-analyzer/) |
| Implement a new module | Use an approved design and the target repository. Hand off the implementation, build entry, and verification status. | [`linux-client-newmodule-implementer`](../skills/linux-client-newmodule-implementer/) |
| Update an existing module | Use the change request and existing interfaces. Hand off the diff, compatibility impact, and regression evidence. | [`linux-client-mod-modifier`](../skills/linux-client-mod-modifier/) |
| Review a change | Compare the change with the applicable requirements. Carry the findings, open questions, and scenarios needing runtime verification into testing. | [`code-review`](../skills/code-review/) |
| Verify a module | Use the expected behavior and the module or candidate binary. Hand off runnable tests, results, and remaining gaps. | [`linux-client-test-engineer`](../skills/linux-client-test-engineer/) |
| Walk through a change | Use a diff, commit range, or the current task. Trace the behavior through the actual code with the reader. | [`code-walkthrough`](../skills/code-walkthrough/) |

Requirement analysis can start from local or supplied text and deliver Markdown
with Mermaid diagrams. Feishu access is optional. Publishing requires a
user-confirmed destination. Keep actual document links, build configuration,
environment details, and test evidence in the project or session where they
are authorized.

Use a configured debug environment for authorized builds.
[Build client](../skills/build-client/)

For a multi-component release, multi-node execution, or supplemental test cycle,
carry over the tested version, commands, evidence, and unverified cases.
[Linux client white-box test flow](../skills/linux-client-whitebox-test-flow/)
