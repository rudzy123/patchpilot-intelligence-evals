# SmolLM3 runtime path decision

Track 12I chooses the shortest safe path from the Track 12H unavailable result to useful SmolLM3 candidate evidence. The landscape is [smollm3-runtime-landscape.json](../../candidates/authorization/smollm3-runtime-landscape.json). The decision is [smollm3-runtime-path-decision.json](../../candidates/authorization/smollm3-runtime-path-decision.json). The decision record keeps `reviewStatus` `pending-principal-architect-review`. The acceptance is [track12i-implementation-review.md](../provenance/track12i-implementation-review.md), status `accepted-by-principal-systems-architect`. The session note is [track12i-runtime-path-decision.md](../provenance/track12i-runtime-path-decision.md).

The decision is `wait-for-exact-runtime-restoration`. `WAIT FOR EXACT RUNTIME RESTORATION` is that sealed decision-token name. It preserves ONNX Runtime `v1.31.1`. Restoration has been observed, so `furtherWaitingRequired` is false. The next step is official source-authority confirmation, not passive waiting. On 2026-12-08 the release-by-tag request returned HTTP 200. The git tag is a commit object at `6af1a932e2286d5c58166085d24c68783033edee`. Asset `onnxruntime-linux-x64-1.31.1.tgz` is `uploaded`, 11,413,655 bytes, and its official digest matches the sealed archive digest. `selectedRuntime` stays `not-selected`. `runtimeQualificationAuthorized` stays false.

## What the comparison uses

Three stable releases were analyzed. The cap is five.

`v1.31.1` is the preserved contract. `v1.32.0` is the one replacement considered for Path B. Its Linux x64 CPU archive is `onnxruntime-linux-x64-1.32.0.tgz`, asset `743056229`, 13,425,244 bytes, official digest present, tag commit `fab30a46491a40f5e4c968b80e8a59acbbb91b53`. `v1.31.0` is the predecessor named by the v1.31.1 release notes. It is not a second replacement. GPU archives in each release stay unselected.

The compatibility page states that newer ONNX Runtime versions support models that worked with prior versions, and that every version supports ONNX opset 7 and higher. Its version table ends at ONNX Runtime 1.20, opset 21, IR 10. v1.31.1 and v1.32.0 are absent from that table. The v1.32.0 release notes state ONNX 1.23.2 and opset 28 support for named operators. They do not state an IR version. A newer release note is not graph-specific load proof.

The execution-provider index names `CPUExecutionProvider` and the default CPU provider. The guessed CPU provider page returned HTTP 404 and establishes nothing. The install page separates the CPU package from GPU packages that require CUDA and cuDNN. Archive member composition was not unpacked. Load proof stays `unobserved`.

The operator-kernel index newest pinned row is 1.20. It has no 1.31 or 1.32 row. The mutable main kernel document is not authority. The quantization guide describes `MatMulNBits` as quantizer output. The SmolLM3 graph review still has unresolved opset, quantization operators, and external-data path behavior. Existing runtime class stays `plausible-requires-load-proof`.

Track 12H stays `RUNTIME ASSET OFFICIALLY UNAVAILABLE`. Its records were recomputed and not rewritten. The Track 12G checkpoint stays non-approvable and non-reusable.

## Scores

| Criterion | Weight | Path A | Path B | Path C |
|---|---:|---:|---:|---:|
| Time to six-run schema evidence | 25 | 18 | 11 | 4 |
| Official artifact availability | 20 | 20 | 16 | 2 |
| Compatibility confidence | 20 | 14 | 8 | 3 |
| Reuse of SmolLM3 evidence | 15 | 15 | 11 | 4 |
| Security-boundary stability | 10 | 10 | 4 | 2 |
| Qualification cost | 10 | 8 | 4 | 1 |
| Total | 100 | 85 | 54 | 16 |

No mandatory failure fired. Equal totals would break on official artifact availability, then compatibility confidence, then preserved-exact before a new runtime before discovery. `weightedScore` stays null. These totals are path scores.

Path A reuses the candidate evidence and the v1.31.1 contract. The release object is not marked immutable, so a later confirmation must stop if the tag commit, archive name, size, or official digest diverges. That mutability does not make the artifact unidentified. The path requires the digest match. It does not reuse the failed checkpoint or a historical runtime from age-managed storage.

Path B would change the adapter pin, the expected library identity, and the dependency closure. Path C would keep the harness, response contract, isolation profile, and corpus, and would discard the SmolLM3 inventory, template, rendering protocol, and acquisition plans. Discovery was not performed.

## Next session

The next session is `future-v1311-source-authority-confirmation`. It confirms the restored release identity and may seal source authority. Its authority is metadata confirmation only. It does not qualify a replacement runtime, create an acquisition plan, issue an attempt, approve an operator, transfer a payload, load a graph, create a session, or call Run.

Before the six-run screen, the program still requires source-authority confirmation, a replacement acquisition-plan update or source-authority binding, operator checkpoint and approval, an attempt ID, fresh runtime and candidate transfer, byte verification, graph inspection, no-Run load proof, sealing and promotion, candidate-neutral screen readiness, and the mandatory six-run screen. Until that screen passes, weighted candidate scoring, full semantic evaluation, calibration changes, comparison selection, integration, shadow mode, and production use stay deferred. Acquisition and no-Run proof are prerequisites to reaching the six-run screen.

`operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false.
