# Durable acquisition root and approval binding

A later live acquisition must not promote artifacts under an age-managed temporary directory. Track 12F recorded the host rule that ages `/var/tmp`. Track 12N attempt roots used that parent. This Session does not create a replacement root and does not touch preserved Track 12N payloads.

A future preflight must require all of the following before body byte one:

- the parent is outside age-managed temporary storage;
- the parent is operator-owned and mode `0700`;
- the path is symlink-free;
- the filesystem is an approved type, currently `ext4` or `xfs`;
- free space meets the sealed requirement;
- promotion pairs share one device;
- cleanup policy cannot age out promoted artifacts.

If cleanup can age out the promoted tree, preflight fails.

A future operator approval must bind the exact merged executor commit SHA that has green required checks, together with the plan, checkpoint, attempt, routes, roots, and environment. The required check names are the intended contexts in [required-checks.md](../operations/required-checks.md). The committed governance record still says `rulesetApplicationStatus: not-applied`. That record is not observed enforcement. An operator must read the ruleset and the check-runs for the exact SHA.

An Agent-writable file under `candidates/local-records/` is not independent approval. An operator-only confirmation or signature is required. That mechanism is not yet feasible in this repository. Live execution stays blocked until it exists. The execution path already rejects a dirty tree, uncommitted executor code, and missing verifiable required checks on the execution SHA.

This note does not issue operator approval, create an attempt, or authorize transfer.
