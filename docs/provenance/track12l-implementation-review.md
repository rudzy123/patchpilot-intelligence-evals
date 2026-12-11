# Track 12L implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-11
- review authority: PatchPilot Principal Systems Architect
- session: `intelligence-track-12l`
- verdict: `RUNTIME ACQUISITION FAILED`
- acquisition disposition: `runtime-acquisition-failed`
- failure code: `provider-unresolved`
- deciding gate: `provider-unresolved`
- attempt state: `transfer-rejected`
- attempt ID: `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064`
- attempt consumed: true
- attempt resumable: false
- approval binding: `valid`
- committed plan field `operatorApproval`: `not-issued`
- provider binding: `unresolved`
- runtime archive SHA-256: `matched`
- runtime library SHA-256: `matched`
- dependency closure: `matched`
- OrtApi slot count: 417
- expected CPU-provider table member: absent
- versioned global CPU-provider symbol: present
- candidate bytes transferred: 0
- candidate quarantine: `empty`
- graph inspection: `not-started`
- external-data confinement: `not-evaluated`
- session created: false
- `Run` invoked: false
- runtime verification seal: `not-issued`
- candidate verification seal: `not-issued`
- promotion: `not-attempted`
- closeout digest: `not-issued`
- `selectionOutcome`: `no-selection`
- `productionReady`: false

The structured record is [track12l-implementation-review.json](../../candidates/authorization/track12l-implementation-review.json). Its schema is [track12l-implementation-review.schema.json](../../schemas/track12l-implementation-review.schema.json). Its `reviewDigest` is `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The session evidence is [track12l-acquisition-evidence.md](track12l-acquisition-evidence.md). The execution record is [intelligence-track-12l.md](../execution-records/intelligence-track-12l.md).

This acceptance does not rewrite the replacement plan or the pre-approval checkpoint. The committed plan disposition stays `replacement-acquisition-plan-sealed-awaiting-operator-approval`. Its `operatorApproval` stays `not-issued` and its `attemptId` stays `not-issued`. Consumption is the separate local record for attempt `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064`.

## Four separate facts

These facts stay separate.

1. The runtime archive and the extracted library are verified digest matches. The archive SHA-256 is `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9` and the accepted size is 11,413,655 bytes. The library `libonnxruntime.so.1.31.1` SHA-256 is `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea` and the size is 29,345,384 bytes. The extracted tree contains that one shared library. This match does not classify the archive as corrupt. It does not classify the archive as incompatible.
2. The dependency closure `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd` matches an independent read of the preserved library. The executor stopped before its own closure check, so that match is not an executor pass.
3. The provider API-binding contract is unresolved. The executor required OrtApi member `SessionOptionsAppendExecutionProvider_CPU`. The v1.31.1 header's OrtApi struct has 417 function-pointer slots and that member is absent. `ORT_API_VERSION` is 31. The header text contains `OrtSessionOptionsAppendExecutionProvider_CPU` once, inside the `CreateSessionOptions` documentation comment. That occurrence is not a function prototype and is not an OrtApi slot. The comment is not adopted as an invocation contract. The preserved library exports `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`, and it also exports `OrtGetApiBase@@VERS_1.31.1`. The absent table member does not classify `CPUExecutionProvider` as unavailable. The versioned global symbol does not prove that invoking it is safe. GPU and custom provider availability was not evaluated, and no such provider was invoked.
4. The acquisition attempt failed. Approval binding was valid and single-use. The attempt is consumed in state `transfer-rejected`. It must not be resumed. No candidate byte was transferred. The candidate quarantine is empty. Graph inspection did not start. External-data confinement was not evaluated. No session was created. `Run` was not invoked. Neither verification seal was issued. Promotion was not attempted. The closeout digest was not issued.

## Approval binding

The local approval matched plan digest `a521a1342f7325f51a0547e3b0ff6f93dd779544cf0301be984750ce816dc91e`, checkpoint digest `8eba1373d622d8a672b7227b757f01a404d822145ef87dd0963c416a4d40f349`, canonical identity `b59e1acea23fef632a873ad9bfc5e878830c8da9cc175865acbd6f8504e6835b`, source-authority digest `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`, evidence-set digest `0f4d521ad1f159559a9750be99a41a8d6f8f1729ebc03fda0ad943fe4a56608d`, inventory digest `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`, payload manifest `82bfcbbd039195f8e92980c55233c7a34033eb300ea1703c44972f34b6c794cd`, and evidence manifest `772db7997acf3baf989304534259b290be34cc881af5787032d22c23ddc5a9b0`. The approval time is `2026-12-11T11:58:00Z`. The pre-approval checkpoint file was not rewritten.

## Prospective correction

This review does not modify the executor's provider-binding implementation and does not bypass the failed check. The required correction, before any later acquisition attempt, is:

- inspect the exact ONNX Runtime v1.31.1 C API header;
- establish whether CPU provider registration is supported through a directly exported function, a documented OrtApi member, or another official mechanism;
- bind the exact signature and ABI;
- preserve `CPUExecutionProvider`-only authority;
- verify that no GPU or custom provider becomes available;
- test the corrected binding with synthetic or otherwise non-consequential evidence before another acquisition attempt;
- require a fresh plan and a fresh operator checkpoint before any new transfer.

None of those steps was performed in Track 12L. `replacementPlanDigest` stays `not-issued`.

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
```

Repository Contracts validates `track12l-implementation-review-validation` and does not call Run. The validator does not transfer a payload, resume this attempt, mutate an external root, load a graph, or create a session. Historical Track 12D through Track 12K records stay unchanged.
