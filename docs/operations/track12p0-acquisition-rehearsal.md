# Track 12P-0 acquisition rehearsal

Repository Contracts validates the rehearsal contract. It does not run a live acquisition, open a preserved attempt, load ONNX Runtime, or call `Run`.

```bash
uv run patchpilot-evals acquisition-executor-rehearsal-validation
```

The synthetic rehearsal calls `execute_acquisition` with a fake transport, tiny payloads, temporary directories, synthetic approval, and a fake launcher. Success requires approval validation, attempt consumption, transfer, inventory verification, graph inspection, CPU-only no-Run load proof, sealing, no-replace promotion, and re-verification.

This procedure does not authorize:

- a new plan, checkpoint, attempt, or operator approval
- payload transfer or a real external root
- reading or promoting preserved Track 12N artifacts
- loading the actual runtime or model graph
- creating a real ONNX Runtime session or calling `Run`

`operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false.

The architecture note is [acquisition-executor-rehearsal.md](../architecture/acquisition-executor-rehearsal.md). The specification is [intelligence-track-12p0.md](../specs/intelligence-track-12p0.md). The session record is [intelligence-track-12p0.md](../execution-records/intelligence-track-12p0.md). The accepted review is [track12p0-implementation-review.md](../provenance/track12p0-implementation-review.md). Its digest is `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`, produced by `review_digest`.
