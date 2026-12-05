# SmolLM3 acquisition runbook

This runbook stops at the operator checkpoint. It does not transfer a file.

1. Confirm the plan digest `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` in [smollm3-acquisition-plan.json](../../candidates/authorization/smollm3-acquisition-plan.json).
2. Confirm the checkpoint digest `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240` in [acquisition-operator-checkpoint.json](../../candidates/authorization/acquisition-operator-checkpoint.json). `operatorApproval` is `not-issued`.
3. Read the eight paths, sizes, and upstream identities. The logical total is 2,854,440,223 bytes.
4. Read the host allowlist: `huggingface.co`, then at most one HTTPS redirect to `us.aws.cdn.hf.co`. A different host invalidates the plan before body bytes are accepted.
5. Read the timeouts: connect 30 seconds, header and idle 120 seconds, whole file 2,700 seconds, automatic retries 0.
6. Read the free-space floor of 7,614,409,548 bytes. Actual free space is pending. A shortfall requires a separate cleanup Session and does not delete historical artifacts.
7. Stop. Do not create a cache, quarantine root, verified root, or result root. Do not approve the digest in this Session.

Repository Contracts validates the records and does not transfer bytes. Recovery is [acquisition-crash-recovery.md](acquisition-crash-recovery.md). Cleanup is [acquisition-attempt-cleanup.md](acquisition-attempt-cleanup.md). The architecture is [smollm3-controlled-acquisition.md](../architecture/smollm3-controlled-acquisition.md).
