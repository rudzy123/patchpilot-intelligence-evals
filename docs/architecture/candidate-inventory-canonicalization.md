# Candidate inventory canonicalization

Inventory equality is equality of exact normalized relative paths and the file attributes bound to those paths. Directory-walk order, transfer order, and plan-list order are separate sequences. A closed path set verifies in every one of those sequences.

The reusable verifier is `verify_candidate_inventory`. It accepts any caller-supplied expected inventory. The pinned SmolLM3 plan has eight files; that count is a property of the sealed plan, and the verifier does not hard-code it.

## Path identity

Relative paths use `check_relative_name` from the verification-seal path contract. A path must be canonical: UTF-8, relative, free of `..`, empty segments, NUL, backslash, and a leading slash. `posixpath.normpath` must return the same string. Approved artifact names stay the seal's approved suffixes and exact names. Case-folded collisions are rejected. The diagnostic names the deterministically sorted pair of conflicting paths, and those paths are not folded into one identity. Duplicate expected paths and duplicate observed paths are rejected before any comparison map or set is built.

Missing paths and unexpected paths are reported as sorted tuples. A same-count substitution reports both.

## File attributes

Inspection is descriptor-relative. The root is opened with `O_DIRECTORY|O_NOFOLLOW`. Each entry is `stat`ed with `follow_symlinks=False` and `dir_fd`. A symlink directory is not opened. File bytes are read only through `O_RDONLY|O_NOFOLLOW`. A symlink is rejected before its target bytes are hashed. Distinguishing a dangling link from a live link uses one no-open `stat` of the target, which is the same classification the verification seal performs with `exists`. FIFOs, sockets, devices, and other non-regular objects are rejected before a byte is read. A hard link (`st_nlink != 1`, or a repeated device and inode) is rejected before a byte is read. An unexpected directory is rejected. Parent directories of expected files remain containers.

Byte size is the `fstat` size. SHA-256 is streamed from an `O_RDONLY|O_NOFOLLOW` descriptor. When `upstreamIdentity` is `sha256`, the stream must match `expectedLocalSha256`. When it is `canonical-template-digest`, the stream must match that template digest. When it is `unavailable`, `expectedLocalSha256` stays null and the streamed digest is local evidence. A supplied `localSha256` must match the stream. The verifier does not invent an upstream digest for an unavailable file.

`inventory-membership-passed` means the normalized path sets are equal and every observed object that participates is a regular file. `complete-inventory-verification-passed` means membership passed and every size and required digest matched. A hash or size failure keeps membership passed and fails the complete gate. Either failure stops before graph inspection, session creation, a verification seal, or promotion.

## Canonical evidence

The existing `inventory_identity` digest sorts records by exact relative path and hashes `relativeName`, `logicalBytes`, and `sha256` with `canonical_dumps`. That is the only sort authorized for identity. Seal file lists that use `canonical_dumps` keep their existing list order because that digest does not sort arrays. Transfer records returned to the acquisition seal stay in plan iteration order. Historical plan, checkpoint, inventory, and review digests are not recomputed.

The correction contract version is `candidate-inventory-canonicalization-1.0.0`. The contract field `reviewStatus` stays `pending-principal-architect-review` because that field is inside the contract digest `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f`. The implementation review is accepted. Its digest is `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`, produced by `review_digest`.

## Prospective boundary

Attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942` stays consumed. Its inventory gate stays failed. A later transfer requires a fresh plan and a fresh operator checkpoint. Preserved quarantine bytes are not an input to this verifier, are not authorized for promotion, and are not authorized as a read-only diagnostic in this Session. A later read of those bytes would be a separate authorization and would still leave the consumed attempt unusable.

`acquisitionAuthorized` stays false. `payloadTransferAuthorized` stays false. `operatorApproval` stays `not-issued`. `selectionOutcome` stays `no-selection`. `productionReady` stays false.

The specification is [intelligence-track-12o.md](../specs/intelligence-track-12o.md). The session record is [intelligence-track-12o.md](../execution-records/intelligence-track-12o.md). The acceptance is [track12o-implementation-review.md](../provenance/track12o-implementation-review.md). The Track 12N acceptance stays [track12n-implementation-review.md](../provenance/track12n-implementation-review.md).
