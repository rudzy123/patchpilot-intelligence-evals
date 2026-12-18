# Track 12O implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-18
- review authority: PatchPilot Principal Systems Architect
- session: `intelligence-track-12o`
- verdict: `INVENTORY CANONICALIZATION CONTRACT CORRECTED`
- disposition: `inventory-canonicalization-contract-corrected`
- contract: `candidate-inventory-canonicalization-1.0.0`
- contract digest: `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f`
- Track 12N attempt: `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`
- Track 12N attempt consumed: true
- historical inventory gate: `failed`
- Track 12N review digest: `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`
- `newAcquisitionPlanCreated`: false
- `newAttemptIssued`: false
- `operatorApproval`: `not-issued`
- `payloadTransferAuthorized`: false
- `acquisitionAuthorized`: false
- `providerBindingDynamicallyVerified`: false
- `candidateExecuted`: false
- `empiricalScreenPassed`: false
- `weightedScore`: null
- `selectionOutcome`: `no-selection`
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

The structured record is [track12o-implementation-review.json](../../candidates/authorization/track12o-implementation-review.json). Its schema is [track12o-implementation-review.schema.json](../../schemas/track12o-implementation-review.schema.json). Its `reviewDigest` is `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The contract field `reviewStatus` stays `pending-principal-architect-review` because that field is inside the contract digest. This acceptance does not rewrite the contract. The execution record is [intelligence-track-12o.md](../execution-records/intelligence-track-12o.md). The specification is [intelligence-track-12o.md](../specs/intelligence-track-12o.md). The contract note is [candidate-inventory-canonicalization.md](../architecture/candidate-inventory-canonicalization.md).

## Bounded corrections

Two corrections were applied. The path-normalization policy stays `verification-seal.check_relative_name`.

1. When two observed relative paths collide under the existing case-folded identity rule, the diagnostic is the deterministically sorted pair of those paths. The failure code stays `case-collision`. Rejection stays in force. Canonical inventory identity is unchanged. Historical digests are unchanged.
2. `corrected_abi_execution.py` and `restored_source_execution.py` both call the shared verifier `verify_transferred_inventory`. Neither file defines a second comparison algorithm.

## Inventory invariant

- Expected and observed normalized relative-path sets must match.
- Duplicate expected and observed paths are rejected before mapping.
- Missing, unexpected, and substituted paths are rejected.
- Exact regular-file type is mandatory.
- Symlink, hardlink, FIFO, socket, device, traversal, and unsafe path objects are rejected.
- File size is verified through `fstat`.
- SHA-256 is streamed.
- The canonical-template digest is verified where required.
- Files without an upstream digest retain mandatory local SHA-256 evidence.
- Filesystem order, plan order, and transfer order do not determine identity.
- Canonical serialization remains deterministic.
- A failed inventory check blocks graph inspection, sealing, and promotion.

## Regression matrix

| Scenario | Expected | Observed | Status |
|---|---|---|---|
| Original plan order | pass | `inventory-membership-passed` and `complete-inventory-verification-passed` | passed |
| Reverse order | pass | same canonical evidence | passed |
| Shuffled order | pass | same canonical evidence; seed `20261218` | passed |
| Reverse directory-creation order | pass | canonical names are the sorted path list | passed |
| Stable canonical digest | identical | one SHA-256 across those orders | passed |
| Duplicate paths | reject | `duplicate-expected-path` and `duplicate-observed-path` | passed |
| Missing and unexpected files | reject | `missing-path` and `unexpected-path` | passed |
| Same-count substitution | reject | `inventory-mismatch` | passed |
| Wrong size | reject | `size-mismatch` | passed |
| Wrong SHA-256 | reject | `upstream-identity-mismatch`, `template-mismatch`, and `local-digest-mismatch` | passed |
| Live and dangling symlinks | reject | `symlink` and `dangling-symlink` | passed |
| Directory symlink escape | reject | `symlink` | passed |
| Unexpected directory | reject | `directory` | passed |
| FIFO | reject | `fifo` | passed |
| Socket | reject | `socket` | passed |
| Hard link | reject | `hard-link-uniqueness` | passed |
| Traversal | reject | `path-traversal` | passed |
| Duplicate separators | reject | `path-traversal` | passed |
| Dot segments | reject | `path-traversal` | passed |
| Absolute paths | reject | `absolute-path` | passed |
| Backslashes | reject | `path-traversal` | passed |
| NUL | reject | `path-traversal` | passed |
| Case-folded collisions | reject | `case-collision`; diagnostic is the deterministically sorted pair | passed |
| Downstream fail-closed behavior | blocked | graph inspection, sealing, and promotion are not reached | passed |
| Device node | reject when the platform permits a node | skipped | skipped |

The device-node fixture is skipped. Creation returned errno 1, `Operation not permitted`. That skip is not a pass.

## Historical preservation

- Track 12N plan digest unchanged: `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`
- Track 12N checkpoint digest unchanged: `082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39`
- Track 12N attempt remains consumed
- Track 12N inventory gate remains failed
- No historical review, plan, checkpoint, provenance, or local attempt record changed
- Preserved external payloads were not opened, hashed, moved, cleaned, chmodded, or modified
- No runtime or candidate payload was transferred

The Track 12N acceptance stays [track12n-implementation-review.md](track12n-implementation-review.md). Its review digest stays `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`. `executorInventoryComparatorModified` stays false on that historical review.

## Frozen authority

```text
newAcquisitionPlanCreated: false
newAttemptIssued: false
operatorApproval: not-issued
payloadTransferAuthorized: false
acquisitionAuthorized: false
providerBindingDynamicallyVerified: false
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
```

Operational authority stays unchanged and withheld. A later transfer still requires a fresh plan and a fresh operator checkpoint. Repository Contracts validates `track12o-implementation-review-validation` and does not call Run. The validator does not transfer a payload, open a preserved attempt, create an external root, load a graph, create a session, or issue a seal. The procedure is [track12o-inventory-canonicalization.md](../operations/track12o-inventory-canonicalization.md).
