# Future acquisition review prerequisites

These checks are evidence requirements for a later review. This document contains no transfer URL, no plan digest, and no operator approval. `acquisitionAuthorized` stays false. `containsAcquisitionInstructions` stays false. `containsExecutionInstructions` stays false. `planDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. `resultRootState` stays `not-created`.

A later review of the recommended q4 identity must:

- Bind `onnx/model_q4.onnx` and `onnx/model_q4.onnx_data` at revision `583cadea149c60c0a737786f61ace5775e165d99`. Do not substitute fp16, fp32, q4f16, int8, or the source safetensors.
- Confirm the graph opset against the verified ONNX Runtime v1.31.1 pin before any acquisition authority. This session does not claim that match. `pinnedRuntimeVersionVerified` stays false.
- Confirm a local load with no network and no publisher Python. The model-card example downloads files. That example is not download authority.
- Keep the six-of-six response-contract screen in front of weighted scoring, full-corpus evaluation, comparison, calibration, and selection.
- Re-read the Apache-2.0 statement at the pinned revision. The ONNX root listing does not include a separate license file.
- Treat the q4 artifact as different from the source checkpoint and from the shortlisted fp16 file.

The sealed checks are [acquisition-review-prerequisites.json](../../candidates/authorization/acquisition-review-prerequisites.json).
