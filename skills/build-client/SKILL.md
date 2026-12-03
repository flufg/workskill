---
name: build-client
description: On an explicit Linux-client request such as 「调试一下」, build affected recipe scopes and verify the changed behavior on a VMware/SSH debug VM. Supports bounded SSH terminal actions, build evidence, and VM lifecycle with privately configured Profiles and recipes.
---

# Build Client

Operate a Linux build guest through one reusable environment Profile and one
private Build Recipe. The public Skill contains no real address, personal path,
machine identity, credential, product artifact, or organization-only build
procedure.

## Authorization boundary

Require an explicit user request naming a build, test, verification, or VM power
action. A code change, requirement discussion, stale artifact, or earlier build
does not authorize another action.

Build and test authorization never authorizes commit, amend, rebase, tag, push,
release, deployment, hard stop, snapshot, unrelated restart, dependency install,
or configuration repair. Ask again immediately before any later Git push.

A one-shot operation restores a VM that it starts by verified soft shutdown.
Use `--keep-running` for a continuing task and record the startup boot hash to
guard its eventual closeout. An initially running VM stays available.

## Debug the current change

When 「调试一下」 requests execution in an active Linux client task, inspect the
current change and its direct dependencies, pick the matching declared recipe
scopes, build the affected binaries, then verify the changed behavior with those
binaries. Use the source manifest and bind tests to the build's artifact hashes.
Ask only about scope or environment decisions that materially affect the result.
Use one clear interactive prompt for a required decision. Continue independent
verification while a decision is pending.

Start with the target behavior and pass criteria. Diagnose only failures that
affect the selected result or block safe execution. Retry after a changed input,
corrected prerequisite, or new evidence. Record a blocked check and proceed with
other authorized checks that can run independently.

## Resolve the environment before connecting

Read [references/environment-profile.md](references/environment-profile.md),
then resolve the Profile without network access:

```powershell
python '<skill-directory>\scripts\profile_manager.py' resolve --project-root '<project-root>'
```

- `UNCONFIGURED`: ask only for non-secret environment and recipe information,
  scaffold a candidate, validate it, then ask the user to choose `PRIVATE`,
  `PROJECT`, or `SESSION`. Never choose persistence silently.
- `CHOICE_REQUIRED`: show safe Profile names and scopes, then ask the user to
  select exactly one.
- One match: reuse it without asking again, but run read-only identity, health,
  capability, credential-reference, and recipe-provider preflight every time.
- New user-supplied environment: validate it, then ask whether to save it.
- Changed host key, VM identity, machine ID, endpoint, or fingerprint: mark it as
  drift and stop. Never reinterpret drift as a new environment or replace the
  saved binding without explicit acceptance.

Profiles store only protected/provider/session references. Passwords, private-key
bodies, tokens, and passphrases must never appear in chat, JSON, commands, logs,
receipts, reports, or repository files. Interactive setup accepts secrets only
through no-echo prompts.

## Select the operation

Read the resolved recipe's `scopes`. Build exactly one named scope unless the user
explicitly requests a declared aggregate scope. Do not invent a scope, infer a
full build from `all`, or fall back to another recipe/provider.

The private provider must be referenced by `provider:profile/...`, execute without
a GUI, and emit one verified line per artifact:

```text
==> ARTIFACT_READBACK path=<path> size=<bytes> sha256=<64-hex> mtime=<epoch>
```

The expected count comes from the selected scope. Missing artifact evidence is a
failed build even when the command exits successfully.

For build-only requests, read
[references/build-recipe.md](references/build-recipe.md) and
[references/virtual-lab-automation.md](references/virtual-lab-automation.md).
For any test, coverage, performance, smoke, or acceptance request, also read
[references/testing-workflow.md](references/testing-workflow.md). For a graphical
test, also read [references/gui-testing.md](references/gui-testing.md). For Redis
test-data injection, also read
[references/redis-test-injection.md](references/redis-test-injection.md).

## Paired VMware and SSH contract

The selected Profile must contain exactly one local `vmware-workstation` provider
and one Linux `ssh` provider. They must share the exact `queueResource`,
`vmIdentity`, and guest endpoint.

- VMware owns status, start, direct GUI console, soft stop, and soft restart.
- SSH owns read, execute, and explicitly approved copy operations.
- Hard power, snapshots, guest power, guest reboot, and GUI launch through SSH are
  forbidden.
- The first read-only connection proves identity and connectivity only; it does
  not authorize a build, test, process launch, service change, or cleanup.
- Any Profile, host-key, VMX, machine-ID, queue, receipt, timeout, provider, or
  readback failure is fail-closed.

Run VMware commands in the Windows logon session that owns Workstation. If
`vmrun` reports the VM stopped while the selected SSH endpoint is reachable, stop
because the execution context is ambiguous.

## Setup and readiness

Validate the selected environment, recipe, local VMX identity, references, and
provider before any connection:

```powershell
python '<skill-directory>\scripts\vmware-client.py' --binding-id '<binding-id>' --project-root '<project-root>' profile-check
```

If the dedicated SSH key or managed known-host file is absent, ask the user to run
the one-time interactive setup:

```powershell
python '<skill-directory>\scripts\remote-client.py' --binding-id '<binding-id>' --project-root '<project-root>' setup
```

The expected SSH host-key fingerprint must already be confirmed out of band.
Setup may generate a dedicated key under the private Profile directory and install
its public key, but must never accept a password argument or environment variable.

If the machine ID is not pinned, obtain explicit initialization authorization:

```powershell
python '<skill-directory>\scripts\vmware-client.py' --binding-id '<binding-id>' --project-root '<project-root>' vm-init --pin-machine-id
```

Initialization may start the VM with `nogui`, verify the pinned VMX and SSH
identity, record the machine-ID hash, then restore the original power state with a
soft stop. It never replaces an existing different machine ID.

Use the read-only first-contact check when connectivity evidence is needed:

```powershell
python '<skill-directory>\scripts\remote-client.py' --binding-id '<binding-id>' --project-root '<project-root>' check
```

Continue only on exact host-key and machine identity, `exitCode=0`,
`timedOut=false`, and `selectedProfileReady=true`.

## Execute

Use the explicit request and resolved recipe to run the selected build:

```powershell
python '<skill-directory>\scripts\vmware-client.py' --binding-id '<binding-id>' --project-root '<project-root>' vm-build '<declared-scope>' --source-manifest '<manifest-file>' --keep-running
```

The adapter holds the host lifecycle queue across power-on, SSH readiness, the
remote queue and fresh receipt, provider execution, artifact and identity
readback, and restoration of the original power state. Never steal a queue, delete
an unreadable claim, weaken host-key checking, reuse a stale receipt, or infer
success from stdout or an existing artifact.

For terminal commands, use the bounded SSH entry point. Run setup, log reads,
process checks, and other terminal steps here, then use the visible console for
actual desktop interaction and visual assertions.

```powershell
python '<skill-directory>\scripts\vmware-client.py' --binding-id '<binding-id>' --project-root '<project-root>' vm-run --script '<script-file>' --expect-artifact '<remote-binary>=<sha256>' --keep-running
```

Use the actual build's executable path and SHA-256 for the test. For diagnostics
that do not use a build artifact, omit `--expect-artifact`. When the task closes,
use `vm-stop --expected-boot-id-sha256 '<startup-hash>'` only with the startup
receipt from the task that started the VM.

Standalone `vm-start`, `vm-stop`, `vm-restart`, and initialization still require
an explicit request naming that operation. `vm-stop` is soft only; restart is
soft-stop, verified stopped, start, then exact SSH identity readback.

## Candidate and evidence boundary

When invoked from a managed development workflow, require a sealed candidate
commit. Bind candidate SHA and any approved source-manifest SHA-256 to the external
test/build record. A source, dependency, symlink target, recipe, provider, Profile,
or candidate change invalidates earlier evidence.

Report the selected binding and scope, environment/recipe/provider hashes, receipt
hash, both queue release states, artifact hashes, test result when applicable, and
final VM power state. Stop without pushing.
