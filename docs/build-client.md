# Build client

`build-client` operates a Linux debug VM through a paired local VMware Workstation
controller and SSH connection. Say “调试一下” in an active Linux-client task to
request targeted builds and functional verification of the current change.

```mermaid
flowchart LR
    R[Explicit build/test request] --> D{Profile discovery}
    D -->|none| I[Scaffold and interview]
    I --> P{Persistence choice}
    P -->|PRIVATE / PROJECT / SESSION| V[Local validation]
    D -->|one match| V
    D -->|multiple| C[Ask user to select]
    C --> V
    V --> F{Identity and health preflight}
    F -->|drifted/unavailable| S[Stop]
    F -->|verified| Q[Claim host and remote queues]
    Q --> B[Run one private recipe scope]
    B --> E[Artifact and identity readback]
    E --> O[Release queues and verify expected power state]
```

The public package contains the admission rules, Profile manager, VMware/SSH
adapters, receipt and queue logic, tests, and fictional templates. It contains no
real IP address, personal path, VM identity, SSH key, known-host entry, product
artifact name, or organization-only build procedure.

Concrete environments live outside the repository under
`$CODEX_HOME/profiles/build-client/<binding>/` by default. Each binding contains
an environment Profile, a Build Recipe, and a private provider script. SSH keys
and managed host keys live separately under per-user Codex state, never in a
project Profile. A user can instead choose a sanitized project Profile or
session-only candidate.

Missing Profiles trigger configuration. A newly supplied environment is never
silently persisted. The user chooses `PRIVATE`, `PROJECT`, or `SESSION`. A changed
host key, VMX identity, machine ID, endpoint, or fingerprint is drift and stops
the workflow; it is not automatically saved as another environment.

Build scope names and expected artifact counts come from the private recipe. The
provider emits SHA-256 artifact readbacks while the public adapter owns bounded
SSH execution, source and test-artifact binding, target identity, queue ownership,
and guarded power restoration.

See the installable package at [`skills/build-client`](../skills/build-client/).
