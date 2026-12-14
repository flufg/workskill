# workskill

Reusable Codex skills for engineering workflows and structured discussions.

## Skills

- [`linux-client-whitebox-test-flow`](skills/linux-client-whitebox-test-flow/) — recoverable, auditable Linux client testing with supplemental cycles, release bundles, multi-node Profiles, and checkpointed or continuous authorization.
- [`linux-client-bug-troubleshooter`](skills/linux-client-bug-troubleshooter/) — evidence-driven Linux client diagnosis from descriptions, screenshots, logs, SSH, or an authorized remote desktop session; produces engineer-facing material checklists, bounded collection scripts, decision-ready solutions, and Bug reports without modifying product code.
- [`build-client`](skills/build-client/) — user-triggered VMware Workstation and Linux SSH build/test execution with discoverable private, project, or session Profiles; keeps concrete infrastructure and organization build providers outside the public skill.
- [`linux-client-request-analyzer`](skills/linux-client-request-analyzer/) — turn requirements into a traceable Linux client module breakdown, platform matrix, and architecture and scenario diagrams.
- [`linux-client-newmodule-implementer`](skills/linux-client-newmodule-implementer/) — implement a new Linux client module from an approved design using the target repository’s build and deployment conventions.
- [`linux-client-mod-modifier`](skills/linux-client-mod-modifier/) — change an existing Linux client module with targeted verification of compatibility and behavior.
- [`linux-client-test-engineer`](skills/linux-client-test-engineer/) — develop and run reproducible module-level unit, stress, and performance tests.
- [`code-review`](skills/code-review/) — check changes against requirements and design decisions, trace findings to code, and prioritize them by impact.
- [`code-walkthrough`](skills/code-walkthrough/) — explain a specific change interactively by following its actual call paths through the source.
- [`caveman`](skills/caveman/) — give concise technical replies while preserving exact commands, error messages, and decisions that need confirmation.
- [`inner-knights-roundtable`](skills/inner-knights-roundtable/) — explore a question through contrasting perspectives, round summaries, and a final map of the discussion.

## Install a skill

Copy the complete skill directory into your Codex skills directory. Keep its
`SKILL.md` and all included resource directories together.

```bash
cp -R skills/<skill-name> "$CODEX_HOME/skills/"
```

Each skill documents its own environment boundary:

- `linux-client-whitebox-test-flow` uses private or sanitized environment Profiles
  for repeatable test infrastructure.
- `linux-client-bug-troubleshooter` never persists customer environments or access
  credentials. SSH, Sunlogin, and ToDesk access is limited to the currently
  authorized case session; missing evidence becomes a checklist for the engineer
  to coordinate with the customer.
- `build-client` discovers saved environment Profiles, asks before persisting a
  newly supplied environment, and treats identity drift as a hard stop rather
  than silently replacing the binding.
- `code-review` uses the documents, task context, and change range you provide.
  It reports findings in the conversation by default and leaves the code and PR untouched.
- `caveman` keeps brief replies scoped to the current conversation. Say
  `normal mode` to switch back, or ask for a short answer just once.
- `inner-knights-roundtable` keeps optional preferences in a Git-ignored local
  directory. The moderator can run the discussion with a single agent.

Never commit secrets, customer access details, diagnostic evidence, or private
infrastructure data to this repository.

## Repository layout

```text
skills/      Installable skill packages
docs/        Human-oriented design and usage notes
```

## Design notes

- [Linux client white-box test flow](docs/linux-client-whitebox-test-flow.md)
- [Linux client Bug troubleshooting](docs/linux-client-bug-troubleshooter.md)
- [Build client](docs/build-client.md)
- [Linux client development and code walkthrough](docs/linux-client-development.md)
- [Roundtable discussions](docs/inner-knights-roundtable.md)

## License

Licensed under the [MIT License](LICENSE). You may use, modify, and distribute
this project while preserving the copyright and license notice.

Contributions are welcome through pull requests. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) before submitting changes.
