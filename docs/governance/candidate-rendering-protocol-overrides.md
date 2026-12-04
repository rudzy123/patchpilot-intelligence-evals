# Candidate rendering protocol overrides

Safety constraints in the rendering protocol are candidate-neutral:

- a deterministic clock with no host fallback
- no host state in the renderer
- a bounded renderer
- fail-closed undefined behavior
- an exact protocol identity
- no hidden normalization

The exact template bytes, special-token facts, `/no_think` mode, and the twelve regression fixtures are candidate-bound to `HuggingFaceTB/SmolLM3-3B-ONNX` revision `583cadea149c60c0a737786f61ace5775e165d99`, precision `q4`, format `onnx`.

Standalone-first precedence is a PatchPilot rule for that identity. It is not represented as publisher intent. The protocol may be adopted only as a PatchPilot-controlled rendering protocol.

The Track 11A response-contract criterion stays the governing response-schema authority. Its record is not rewritten. The protocol digest binds that governance digest and the finding-explanation output schema identity. The Track 11A protocol-change classification record stays unchanged.

Historical Track 12B evidence stays the record of an unadopted evaluation. Track 12C adds a later identity. It does not mutate the earlier one.

The architecture note is [patchpilot-rendering-protocol.md](../architecture/patchpilot-rendering-protocol.md). The override record is [rendering-protocol-override.json](../../candidates/discovery/rendering-protocol-override.json). Its schema is [rendering-protocol-override.schema.json](../../schemas/rendering-protocol-override.schema.json).
