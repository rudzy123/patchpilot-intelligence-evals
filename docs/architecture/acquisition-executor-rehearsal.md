# Acquisition executor rehearsal

Track 12P-0 consolidates acquisition into one candidate-parameterized entrypoint, `execute_acquisition`. The entrypoint takes a sealed plan, a machine checkpoint, independent approval evidence, a candidate descriptor, a code-identity probe, and injected transport, clock, graph-inspection, and load-proof interfaces. Attempt ids, operator names, device ids, observed free bytes, host paths, source URLs, and plan or checkpoint digests are runtime inputs. They are not module constants on the new executor.

Historical Track 12L and Track 12N executors stay in place for sealed replay. A new live plan must not select those attempt-bound modules. Track 12O inventory verification stays `verify_transferred_inventory`.

The same entrypoint is the synthetic rehearsal path. Tests supply a fake HTTPS transport, tiny payloads, temporary directories, synthetic approval, and a fake hardened launcher. The launcher does not load ONNX Runtime and does not call `Run`. Live mode is blocked in this Session.

After attempt consumption, each transition is appended to a bounded journal and fsynced. An unexpected `Exception` after consumption is recorded as `unclassified-error` with the exception type only. `BaseException` is not caught. A journal write or fsync failure is `evidence-incomplete`. Recovery never continues and never promotes.

The contract is [acquisition-executor-rehearsal-contract.json](../../candidates/authorization/acquisition-executor-rehearsal-contract.json). The proposed graph policy is [proposed-graph-operator-allowlist.md](proposed-graph-operator-allowlist.md). Durable-root and approval requirements are [durable-acquisition-root-and-approval.md](durable-acquisition-root-and-approval.md). The specification is [intelligence-track-12p0.md](../specs/intelligence-track-12p0.md). On 2026-12-19 the Principal Systems Architect accepted the synthetic executor and failure-journaling implementation. The review digest is `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`, produced by `review_digest`. Live acquisition authority remains withheld.

`operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false.
