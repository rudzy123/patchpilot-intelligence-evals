# Track 12P-1 live readiness gate

Repository Contracts validates the readiness gates. The validators do not transfer a payload, create a real external root, load a graph, create a session, issue operator approval, or call `Run`.

```bash
uv run patchpilot-evals independent-operator-approval-validation
uv run patchpilot-evals executor-sha-attestation-validation
uv run patchpilot-evals durable-storage-policy-validation
uv run patchpilot-evals closed-graph-operator-policy-validation
uv run patchpilot-evals live-acquisition-readiness-validation
uv run patchpilot-evals track12p1-implementation-review-validation
```

Operator read-back, when a later Session needs current GitHub or host evidence:

```text
gh api repos/rudzy123/patchpilot-intelligence-evals/commits/COMMIT_SHA/check-runs
gh api repos/rudzy123/patchpilot-intelligence-evals/rulesets/26864084
gh api repos/rudzy123/patchpilot-intelligence-evals/rules/branches/main
```

`COMMIT_SHA` is the merged Track 12P-1 outcome after that merge exists. Do not treat the Track 12P-0 SHA as the future live executor SHA.

This procedure does not authorize a new plan, checkpoint, attempt, operator approval, payload transfer, durable-root creation, graph load, session, or `Run`.

The accepted review is [track12p1-implementation-review.md](../provenance/track12p1-implementation-review.md). Its digest is `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf`, produced by `review_digest`.

`operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false.
