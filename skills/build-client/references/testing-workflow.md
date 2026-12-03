# Build-client testing workflow

Use this workflow only after an explicit request to test, verify, benchmark,
smoke-test, or accept a selected target. Read
[virtual-lab-automation.md](virtual-lab-automation.md) first. For GUI work also
read [gui-testing.md](gui-testing.md); for Redis writes also read
[redis-test-injection.md](redis-test-injection.md).

## Resolve scope and record

Resolve exactly one environment Profile and one Build Recipe. Use only scopes and
artifacts declared by that recipe. If the target component, test type, pass
threshold, environment, or required capability cannot be determined safely, ask
the user; do not default to every component or production load.

Record results in the conversation by default. When the request identifies a
writable test record, use that destination. If a required decision remains
unresolved, send a separate interactive prompt rather than burying it in tool logs.
Keep routine build output separate from the test result.

## Read-only prerequisites

Check the applicable language/framework, source and candidate identity,
dependencies, selected recipe/provider, artifact, services, ports, fixtures,
monitoring access, cleanup plan, and measurable pass criteria. Do not install,
repair, restart, or mutate anything merely because a prerequisite is missing.

Require exact identity, applicable capabilities, and complete readback using the
paired adapter. Use a separate read-only SSH check for first-contact diagnosis.
Run SSH tests with `--expect-artifact PATH=SHA-256` for each executable they use.
For a desktop case, recheck the artifact under the same test queue before the
actual GUI launch.

## Execute one selected test

Before the side effect, present the exact selected test, expected outcome,
measurable pass criteria, bounded command or direct-console action, fixture and
cleanup plan. Performance work requires explicit confirmation of the target and
load bounds.

Claim the shared queue, read identity again, issue a fresh receipt, execute only
the admitted action, verify target/artifact state, verify cleanup, read identity
again, write evidence, then release the queue. An accepted command, existing
artifact, running PID, or opened window is not a pass.

Use only `NOT_RUN`, `PASS`, `FAIL`, and `ENV_UNAVAILABLE`. Capture timestamps,
Profile/recipe/provider hashes, queue owner and release state, receipt, identity,
exit and timeout state, decisive output/screenshots, artifact hashes, metrics,
cleanup readback, and uncovered risk.

## Failure handling

Isolate the failed criterion and run the smallest useful read-only check. Retry
after new evidence, a corrected prerequisite, or changed input.
Product fixes, dependency/configuration changes, fixture mutation, rebuild, or
retest require authorization unless the original request explicitly included
them. Mark a blocked criterion with its missing evidence and finish independent
checks within the current scope.

The final report identifies the exact candidate, environment, recipe scope,
evidence, result, cleanup state, remaining risk, and next decision. It never
pushes or publishes code.
