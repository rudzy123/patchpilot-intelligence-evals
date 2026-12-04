# Track 12A runtime compatibility

Graph properties that require the q4 graph bytes stay `unresolved`. That includes opset, input and output names and types, quantization operators, KV-cache names, rank, and dtype, external-data references inside the graph, custom domains, and whether one graph is sufficient. A code example is not graph evidence. The config cache-dtype map has no q4 entry. The external-data sibling is present and `use_external_data_format` is true. No custom operator is identified.

The classification against ONNX Runtime v1.31.1 and `CPUExecutionProvider` is `plausible-requires-load-proof`. The pinned card shows an ordinary ONNX Runtime session for this q4 pair. It does not name v1.31.1 or the CPU provider. `pinnedRuntimeVersionVerified` stays false. A later no-Run load proof is required before that pin can be treated as verified. A new runtime is not identified.

The records are [graph-metadata-review.json](../../candidates/discovery/graph-metadata-review.json) and [runtime-compatibility-review.json](../../candidates/discovery/runtime-compatibility-review.json).
