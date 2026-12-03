# Candidate resource estimation

Track 12 compares each exact identity with the existing ceilings: logical artifact `8,589,934,592` bytes and resident memory `12,884,901,888` bytes. Context targets are 4,096 and 8,192 tokens. Batch size is one. One process is assumed.

## Value kinds

An upstream tree listing is `upstream-listing`. `locallyObserved` stays false. A formula result is `deterministic-estimate`. A nominal weight is `parameterCount` times bytes per parameter, or integer division by two for an int4 nominal weight. A nominal weight is not an artifact size.

Published graph bytes, external-data bytes, and the published tokenizer and configuration files are added for the artifact comparison. The resident estimate adds the external data, the graph, the KV cache, a 512 MiB runtime baseline, 256 MiB execution buffers, a 512 MiB allocator margin, and the tokenizer and configuration bytes. The three overhead terms are assumptions, not measurements.

KV cache bytes are `2 * layers * kvHeads * headDim * contextTokens * bytesPerElement`.

## Ceiling classes

An artifact listing at or under the artifact ceiling is `within-ceiling`. A larger listing is `exceeds-ceiling`.

A resident upper bound at or under the memory ceiling is `plausibly-within-ceiling`. A lower bound above the ceiling is `likely-exceeds-ceiling`. An upper bound above the ceiling and a lower bound at or under it is `borderline`. A missing bound is `insufficient-evidence`.

`insufficient-evidence` and `likely-exceeds-ceiling` cannot support a finalist. The verified runtime pin remains ONNX Runtime v1.31.1 as recorded in [runtime-evidence.md](../provenance/runtime-evidence.md). Track 12 does not reinstall it and does not claim an opset match. `pinnedRuntimeVersionVerified` stays false.

The estimates are [resource-estimates.json](../../candidates/discovery/resource-estimates.json).
