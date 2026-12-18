# Track 12N implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-18
- review authority: PatchPilot Principal Systems Architect
- session: `intelligence-track-12n`
- verdict: `CANDIDATE ACQUISITION FAILED`
- acquisition disposition: `candidate-acquisition-failed`
- failure code: `inventory-mismatch`
- deciding gate: `inventory-mismatch`
- attempt state: `transfer-rejected`
- attempt phase: `candidate`
- attempt ID: `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`
- attempt consumed: true
- attempt resumable: false
- approval binding: `valid`
- Principal Architect checkpoint review: `approved`
- checkpoint review verdict: `APPROVED FOR EXPLICIT OPERATOR AUTHORIZATION`
- committed plan field `operatorApproval`: `not-issued`
- plan digest: `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`
- checkpoint digest: `082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39`
- ABI contract: `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`
- runtime source: `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`
- runtime archive SHA-256: `matched`
- runtime library SHA-256: `matched`
- dependency closure: `matched`
- corrected CPU ABI static check: `passed`
- dynamic provider binding verified: false
- candidate file count: 8
- candidate file sizes: `matched`
- candidate file SHA-256 identities: `matched`
- accepted body bytes: 2,865,853,878
- inventory membership: `consistent-with-expected-paths`
- inventory ordering comparison: `failed`
- inventory verification gate: `failed`
- graph inspection: `not-started`
- external-data confinement: `not-evaluated`
- sandbox launched: false
- model session created: false
- `Run` invoked: false
- candidate executed: false
- runtime verification seal: `not-issued`
- candidate verification seal: `not-issued`
- promotion: `not-attempted`
- closeout digest: `not-issued`
- `selectionOutcome`: `no-selection`
- `empiricalScreenPassed`: false
- `weightedScore`: null
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

The structured record is [track12n-implementation-review.json](../../candidates/authorization/track12n-implementation-review.json). Its schema is [track12n-implementation-review.schema.json](../../schemas/track12n-implementation-review.schema.json). Its `reviewDigest` is `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The execution record is [intelligence-track-12n.md](../execution-records/intelligence-track-12n.md).

This acceptance does not rewrite the acquisition plan or the pre-approval checkpoint. The committed plan disposition stays `corrected-abi-acquisition-plan-sealed-awaiting-operator-approval`. Its `operatorApproval` stays `not-issued` and its `attemptId` stays `not-issued`. Consumption is the separate local record for attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`.

## Four separate facts

These facts stay separate.

1. The runtime archive, the extracted library, and the dependency closure are verified matches. The archive SHA-256 is `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9` and the accepted size is 11,413,655 bytes. The library `libonnxruntime.so.1.31.1` SHA-256 is `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea` and the size is 29,345,384 bytes. The dependency closure is `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`. The corrected CPU ABI static check passed. Dynamic provider binding was not verified, and the hardened child was not launched. This match does not classify the archive as corrupt.
2. The candidate byte identities match. The quarantine contains the eight expected regular files and 2,854,440,223 logical bytes. Every expected size matches. Every expected SHA-256 matches, including the four local digests recorded where an upstream digest is unavailable. No unexpected file or symlink was reported. Accepted body bytes are 2,865,853,878, the archive size plus the candidate logical bytes.
3. The inventory comparison failed because of ordering. The plan inventory retained this order: `onnx/model_q4.onnx`, `onnx/model_q4.onnx_data`, `tokenizer.json`, `tokenizer_config.json`, `chat_template.jinja`, `config.json`, `special_tokens_map.json`, `generation_config.json`. The directory walk was sorted. That sorted walk equals the sorted plan paths. Comparing the sorted walk with the original plan order produced `inventory-mismatch`. This is an inventory-ordering implementation defect. It is not evidence of artifact corruption. The inventory verification gate stays failed.
4. The acquisition attempt failed. Approval binding was valid and single-use. The Principal Architect checkpoint review was `approved`. The attempt is consumed in state `transfer-rejected`. It must not be resumed. Graph inspection did not start. External-data confinement was not evaluated. No session was created. `Run` was not invoked. Neither verification seal was issued. Promotion was not attempted. The closeout digest was not issued. The preserved runtime staging tree and candidate quarantine remain failure evidence.

## Candidate identities

| Path | Bytes | SHA-256 |
|---|---:|---|
| `onnx/model_q4.onnx` | 300,023 | `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` |
| `onnx/model_q4.onnx_data` | 2,842,501,120 | `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` |
| `tokenizer.json` | 11,574,059 | `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` |
| `tokenizer_config.json` | 56,919 | `0f0673f9fa75dec75a5a4355187a9b5da6a07416cfd9f2b3b39e2a7f0d8d59d6` |
| `chat_template.jinja` | 5,575 | `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` |
| `config.json` | 2,056 | `785178cae2140c0fe64dd7cf1f8ddb12c79f180661643ed6f08900960f261745` |
| `special_tokens_map.json` | 289 | `12403efb970f069ba62ddf3b66166a27254be4a198166b61ad1ee604bd3a4515` |
| `generation_config.json` | 182 | `3458d62b3f9654f4bbe285223b0f4e5a1e67cae61c92bb6aeaadf04468bf9e01` |

`tokenizer_config.json`, `config.json`, `special_tokens_map.json`, and `generation_config.json` have no sealed upstream digest. The values above are the local SHA-256 identities recorded from the transferred bytes.

## Approval binding

The local approval matched plan digest `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`, checkpoint digest `082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39`, canonical identity `e28fad238542ab0204b7faac0db44b64235f5a492170f4cd7662d90c95886500`, ABI contract `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`, source-authority digest `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`, evidence-set digest `0f4d521ad1f159559a9750be99a41a8d6f8f1729ebc03fda0ad943fe4a56608d`, inventory digest `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`, route observation `095bf36fc25f0f6e4a34eb01b2a88c5c214bcc70a75a0d5db23e1375008a8deb`, payload manifest `82bfcbbd039195f8e92980c55233c7a34033eb300ea1703c44972f34b6c794cd`, and evidence manifest `772db7997acf3baf989304534259b290be34cc881af5787032d22c23ddc5a9b0`. The approval time is `2026-12-18T11:37:00Z`. The approver is Rudolf Musika. The pre-approval checkpoint file was not rewritten.

## Prospective correction

This review does not modify the executor's inventory comparator and does not bypass the failed check. The required correction, before any later acquisition attempt, is:

- compare inventory membership independently of enumeration order;
- reject duplicate relative paths;
- reject unexpected paths;
- reject missing paths;
- validate exact file types;
- validate exact sizes;
- validate exact SHA-256 values;
- reject symlink and path traversal;
- use deterministic canonical ordering only for serialization;
- preserve the sealed acquisition-plan identity;
- provide synthetic shuffled-order regression tests;
- require a fresh plan and a fresh operator checkpoint before any new transfer.

None of those steps was performed in Track 12N. The correction does not authorize reuse of attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`. `replacementPlanDigest` stays `not-issued`.

## Preserved evidence

The runtime staging tree and the candidate quarantine stay in place. This review does not delete them, change their permissions, rewrite downloaded files, issue verification seals, or promote either artifact. It does not perform graph inspection, create a session, or call `Run`.

## Frozen authority

```text
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
runInvoked: false
graphLoaded: false
modelSessionCreated: false
acquisitionAuthorized: false
payloadTransferAuthorized: false
```

Repository Contracts validates `track12n-implementation-review-validation` and does not call Run. The validator does not transfer a payload, resume this attempt, mutate an external root, modify the inventory comparator, load a graph, or create a session. Historical Track 12D through Track 12M records stay unchanged.
