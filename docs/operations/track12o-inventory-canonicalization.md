# Track 12O inventory canonicalization

Repository Contracts validates the correction. It does not run an acquisition, open a preserved attempt, or call Run.

```bash
uv run patchpilot-evals candidate-inventory-canonicalization-validation
uv run patchpilot-evals track12o-implementation-review-validation
```

The command checks the versioned contract digest, the sealed Track 12N plan, checkpoint, review, and consumed attempt, and the live executors' use of `verify_transferred_inventory`. The pinned plan's file count is eight. The reusable verifier does not hard-code that count.

Synthetic tests cover plan order, reverse order, shuffled order, directory-walk order, duplicate paths, missing and unexpected paths, same-count substitution, size, SHA-256, symlinks, directories, FIFOs, sockets, hard links, traversal, and normalization collisions. Device-node creation on this host returned errno 1, `Operation not permitted`, and that fixture was skipped. The skip is not a pass. A failed inventory check returns before graph inspection, session creation, sealing, or promotion. The accepted review is [track12o-implementation-review.md](../provenance/track12o-implementation-review.md). Its digest is `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`, produced by `review_digest`.

This procedure does not authorize:

- reuse of attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`
- a fresh plan, operator approval, or attempt id
- payload transfer or an external root
- reading or promoting the preserved Track 12N quarantine
- graph inspection, ONNX Runtime session creation, or Run
- a verification seal

`operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false.

The contract is [candidate-inventory-canonicalization.md](../architecture/candidate-inventory-canonicalization.md). The specification is [intelligence-track-12o.md](../specs/intelligence-track-12o.md). The session record is [intelligence-track-12o.md](../execution-records/intelligence-track-12o.md).
