# Track 12L restored-source acquisition

The pre-approval command is outside CI:

```text
uv run patchpilot-evals restored-source-host-preflight \
  --parent PARENT \
  --runtime-cache RUNTIME_CACHE \
  --model-cache MODEL_CACHE
```

`PARENT` is the operator-controlled directory that would later hold `patchpilot-evals-track12l`. The command does not create that prefix. `RUNTIME_CACHE` and `MODEL_CACHE` are the retained historical roots used only for manifest comparison.

The command reads official GitHub JSON metadata and sends `HEAD` for the approved runtime and candidate routes. It accepts zero binary body bytes. It does not send `Accept: application/octet-stream`. It does not transfer the runtime or the candidate, extract an archive, load a graph, load the runtime library, create a model session, tokenize a prompt, or call `Run`. Signed query values are not stored.

On a passed preflight it writes two mode `0600` files:

- `candidates/local-records/track12l-operator-checkpoint.json`
- `candidates/local-records/track12l-checkpoint-summary.json`

The summary omits the device id and tmpfiles rule text. Both files stay outside Git. The checkpoint binds the plan digest, the canonical identity digest, the revalidation result, the route observations, the storage observation, the promotion proof, the cleanup confinement, and one fresh unconsumed attempt id. A failed preflight does not issue an attempt id.

Repository Contracts runs only:

```text
uv run patchpilot-evals restored-source-acquisition-plan-validation
uv run patchpilot-evals restored-source-preflight-validation
uv run patchpilot-evals track12l-implementation-review-validation
```

Those validators read the canonical records and do not contact a network. The review validator does not resume the consumed attempt.

The 2026-12-11 host preflight passed and wrote the local checkpoint. That checkpoint awaits operator approval. It does not itself approve transfer.

After explicit approval of that checkpoint, the host command below is also outside CI:

```text
uv run patchpilot-evals restored-source-acquire \
  --approval APPROVAL \
  --parent PARENT \
  --runtime-cache RUNTIME_CACHE \
  --model-cache MODEL_CACHE
```

`APPROVAL` is the local approval binding. The command rechecks the approval, the sealed runtime metadata, the route classes, storage, and the historical manifests before it accepts a payload body byte. It then creates only the approved source roots, transfers the runtime and the eight candidate files once, verifies them, inspects the graph, creates one session with `Run` mechanically absent, seals the evidence, and promotes both trees by same-filesystem no-replace rename. A mismatch stops the attempt. The attempt id cannot be reused.

The approved attempt on 2026-12-11 consumed `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064` and stopped with `RUNTIME ACQUISITION FAILED`. The failure code is `provider-unresolved`. The preserved runtime staging tree remains outside the repository. That attempt is not reusable. The acceptance is [track12l-implementation-review.md](../provenance/track12l-implementation-review.md). Its review digest is `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2`.

The architecture is [restored-source-controlled-acquisition.md](../architecture/restored-source-controlled-acquisition.md). Recovery is [track12l-failure-recovery.md](track12l-failure-recovery.md). Evidence is [track12l-acquisition-evidence.md](../provenance/track12l-acquisition-evidence.md). The live session record is [intelligence-track-12l.md](../execution-records/intelligence-track-12l.md).
