# Track 12N corrected-ABI acquisition

The pre-approval command is outside CI:

```text
uv run patchpilot-evals corrected-abi-host-preflight \
  --parent PARENT \
  --runtime-cache RUNTIME_CACHE \
  --model-cache MODEL_CACHE
```

`PARENT` is the operator-controlled directory that would later hold `patchpilot-evals-track12n`. The command does not create that prefix. `RUNTIME_CACHE` and `MODEL_CACHE` are the retained historical roots used only for manifest comparison. The four proposed roots must be absent, must not reuse a Track 12L path, and are not created by this command.

The command reads official GitHub JSON metadata and sends `HEAD` for the approved runtime and candidate routes. It accepts zero binary body bytes. It does not send `Accept: application/octet-stream`. It does not transfer the runtime or the candidate, extract an archive, load a graph, load the runtime library, create a model session, tokenize a prompt, or call `Run`. Signed query values are not stored. The sandbox is not launched. `seccomp` is not claimed.

On a passed preflight it writes two mode `0600` files:

- `candidates/local-records/track12n-operator-checkpoint.json`
- `candidates/local-records/track12n-checkpoint-summary.json`

The summary omits the device id and tmpfiles rule text. Both files stay outside Git. The checkpoint binds the plan digest, the ABI contract digest, the canonical identity digest, the revalidation result, the route observations, the storage observation, the promotion proof, the cleanup confinement, the isolation prerequisites, and one fresh unconsumed attempt id. A failed preflight does not issue an attempt id. The consumed Track 12L attempt is not reused.

Repository Contracts runs only:

```text
uv run patchpilot-evals corrected-abi-acquisition-plan-validation
uv run patchpilot-evals corrected-abi-preflight-validation
uv run patchpilot-evals track12n-implementation-review-validation
```

Those validators read the canonical records and do not contact a network. They do not issue operator approval, resume the consumed attempt, or call `Run`.

The host acquisition command is also outside CI:

```text
uv run patchpilot-evals corrected-abi-acquire \
  --approval APPROVAL \
  --parent PARENT \
  --runtime-cache RUNTIME_CACHE \
  --model-cache MODEL_CACHE
```

It reads the mode `0600` checkpoint `candidates/local-records/track12n-operator-checkpoint.json`. It consumes the bound attempt before transfer and does not issue a second attempt. Repository Contracts does not run it. Attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942` is consumed. Its disposition is `candidate-acquisition-failed` and its failure code is `inventory-mismatch`. That attempt is not resumable.

The architecture is [corrected-abi-controlled-acquisition.md](../architecture/corrected-abi-controlled-acquisition.md). The live session record is [intelligence-track-12n.md](../execution-records/intelligence-track-12n.md). The acceptance is [track12n-implementation-review.md](../provenance/track12n-implementation-review.md). The specification is [intelligence-track-12n.md](../specs/intelligence-track-12n.md).
