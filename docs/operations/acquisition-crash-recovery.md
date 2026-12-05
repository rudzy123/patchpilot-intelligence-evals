# Acquisition crash recovery

Recovery never treats a file's presence as success. Each state has one action. Ambiguous evidence requires operator review. A consumed attempt id is not reused. A partial file is rejected. An interrupted verification is not promoted until a complete new seal exists. Recovery itself does not promote.

| State | Recovery action |
|---|---|
| `planned` | Remain planned |
| `awaiting-operator-approval` | Remain awaiting approval |
| `approved` | Recheck preflight before transfer |
| `transferring` | Reject the partial file and require a new attempt |
| `transferred` | Recompute digests before continuing |
| `verifying` | Reject incomplete verification |
| `verified-unsealed` | Require inspection before a session |
| `inspecting` | Require a complete inspection |
| `load-proof-pending` | Do not infer a pass from presence |
| `load-proof-passed` | Require a complete reseal before promotion |
| `sealed` | Promote only through the no-replace rename after the seal validates |
| `promotion-ready` | Rename only when the destination is absent and on the same filesystem |
| `promoted` | Retain the artifact |
| Failure states | Preserve evidence and require operator review |

The template is [acquisition-attempt-state-template.json](../../candidates/templates/acquisition-attempt-state-template.json). Historical acquisition recovery remains [acquisition-recovery.md](acquisition-recovery.md). Track 12D does not resume a transfer.
