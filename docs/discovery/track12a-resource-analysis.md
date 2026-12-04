# Track 12A resource analysis

Required logical bytes are 2854440223. Quarantine peak is 2855656735. Verified steady state is 2855591199. Rename transition peak, including retained historical payloads and the safety margin, is 7614409548. Copy peak is 10468849771 and copy fallback stays prohibited. The free-space floor is the rename peak. Current free space was not measured.

Both context classes are `insufficient-evidence`. KV components at float16 and float32 are estimated from the pinned config. Weight residency is unbounded because this ONNX artifact does not publish an exact parameter count. The proportionality outcome is `withheld-pending-template-resolution`.

Delivery and storage evidence is in [zero-payload-delivery-review.json](../../candidates/discovery/zero-payload-delivery-review.json) and [acquisition-resource-budget.json](../../candidates/discovery/acquisition-resource-budget.json). Proportionality is in [acquisition-proportionality.json](../../candidates/discovery/acquisition-proportionality.json).
