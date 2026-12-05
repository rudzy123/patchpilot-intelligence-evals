# SmolLM3 Track 12G acquisition

The pre-approval command is outside CI:

```text
uv run patchpilot-evals corrected-acquisition-host-preflight \
  --parent PARENT \
  --runtime-cache RUNTIME_CACHE \
  --model-cache MODEL_CACHE
```

`PARENT` is the operator-controlled directory that would later hold `patchpilot-evals-track12g`. The command does not create that prefix. `RUNTIME_CACHE` and `MODEL_CACHE` are the retained historical roots used only for manifest comparison.

The command accepts zero payload body bytes. It does not transfer the runtime or the candidate, load a graph, create a model session, or call `Run`. It writes `candidates/local-records/track12g-pretransfer-checkpoint.json` with mode `0600`. Signed query values are not stored.

Repository Contracts runs only:

```text
uv run patchpilot-evals corrected-acquisition-preflight-validation
```

That validator reads the canonical record and does not contact a network.

The 2026-12-05 host preflight failed before approval. The verdict is `PREFLIGHT FAILED BEFORE APPROVAL`. The local checkpoint cannot receive operator approval. Do not rerun that preflight, correct the runtime route, issue an attempt id, create a root, or transfer payload bytes from this result. The acceptance record is [track12g-implementation-review.md](../provenance/track12g-implementation-review.md).

The architecture is [corrected-operator-controlled-acquisition.md](../architecture/corrected-operator-controlled-acquisition.md). Recovery is [track12g-failure-recovery.md](track12g-failure-recovery.md). Evidence is [track12g-acquisition-evidence.md](../provenance/track12g-acquisition-evidence.md).
