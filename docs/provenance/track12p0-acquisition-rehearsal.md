# Track 12P-0 acquisition-executor rehearsal

This Session consolidates acquisition into one parameterized executor and rehearses that entrypoint with synthetic fixtures. It does not conduct a live attempt.

Verified repository findings:

- `corrected_abi_execution.py` and `restored_source_execution.py` are duplicated attempt-bound executors with embedded plan, checkpoint, attempt, operator, device, and free-space constants.
- Existing tests cover helper functions and missing-approval refusal. They do not rehearse the full acquisition path.
- After consumption, unexpected exceptions can escape because the historical executors catch only a closed set of error types.
- Attempt state is written at finalization. Transitions are not fsynced as they occur.
- The historical graph gate rejects every nonstandard domain, including `com.microsoft`. First-party ONNX Runtime `v1.31.1` evidence shows `MatMulNBits` is a `com.microsoft` CPU operator. SmolLM3 graph use remains unobserved.
- Historical attempt roots used age-managed `/var/tmp`.
- Operator approval files are Agent-writable local records, and the committed ruleset record stays `not-applied`.

The rehearsal contract digest is recorded in [acquisition-executor-rehearsal-contract.json](../../candidates/authorization/acquisition-executor-rehearsal-contract.json). On 2026-12-19 the Principal Systems Architect accepted the synthetic executor and failure-journaling implementation. The verdict is `ACQUISITION EXECUTOR REHEARSED AND HARDENED`. The disposition is `acquisition-executor-rehearsed-and-hardened`. The review digest is `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`, produced by `review_digest`. The sealed contract field `reviewStatus` stays `pending-principal-architect-review`. Live acquisition authority remains withheld. This note does not authorize transfer, a new plan, or operator approval. The acceptance is [track12p0-implementation-review.md](track12p0-implementation-review.md).

`selectionOutcome` stays `no-selection`. `productionReady` stays false.
