# Private Build Recipe contract

The public Skill owns admission, transport, queueing, receipts, readback, and VM
state restoration. The private Build Recipe owns project-specific scope names and
the private provider that performs the actual remote build.

Use `assets/build-recipe.template.json` and keep the recipe beside its environment
Profile as `build-recipe.json`. Its provider reference must use
`provider:profile/...`; the referenced script is stored below the same Profile's
`providers/` directory, outside the public Skill.

Pin the provider's lowercase SHA-256 in `runner.expectedSha256`. Validation and
admission fail on any provider drift. After an intentional edit, review the exact
diff and update the pinned hash as its own explicit recipe change.

## Scope contract

Each scope declares:

- a stable lowercase identifier;
- a short description suitable for user selection;
- `execution: remote-non-gui`;
- the exact number of required artifact readback lines.

The SSH adapter rejects undeclared scopes. The provider receives only the selected
scope as one quoted argument and is streamed to `bash -s`; it is not installed or
persisted on the guest by the public adapter.

Do not put GUI actions, credentials, deployment, Git operations, broad cleanup, or
hard power actions in a build provider. Do not use `eval`, interpolate untrusted
input into shell, silently select a broader scope, or fall back to another source
tree. Keep project roots, component mappings, toolchain quirks, and organization
procedures in the private provider rather than `SKILL.md` or public references.

## Artifact readback

After verifying a nonempty artifact, emit exactly:

```text
==> ARTIFACT_READBACK path=<no-whitespace-path> size=<bytes> sha256=<64-lowercase-hex> mtime=<epoch>
```

The public adapter parses those lines, compares their count to the selected scope,
and records the metadata in the audit. An exit code of zero without the required
readbacks fails.

The fictional `assets/providers/remote-build.sh` demonstrates the protocol.
Replace it in a private candidate directory before using the Profile.

## Source and test binding

`vm-build --source-manifest` accepts UTF-8 JSON with a `files` array and optional
`candidateCommit`. Each file entry contains its absolute guest `path` and
`sha256`. Use `null` for a deleted path. The provider should build from the
listed inputs and ensure any prepared workspace consumes the same content.
The adapter checks the declared files before and after provider execution and
records the manifest hash in its action binding.

For functional testing, pass the artifact's exact path and SHA-256 to
`vm-run --expect-artifact PATH=SHA-256`. The test script should use that binary.
The adapter verifies it under the guest execution lock before and after the test.

## Change invalidation

The recipe and provider are hashed for the run. Any change to the Profile, recipe,
provider, source manifest, candidate, dependency input, or symlink target after a
build invalidates that build evidence. Re-run the exact admitted scope with a new
receipt.
