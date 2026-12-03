# Track 12 candidate landscape

Two identities are fully analyzed. The landscape is not padded. Other published files in the same ONNX repository are recorded in the source register or the exclusion record, and they are not additional landscape rows.

## smollm3-3b-onnx-q4

Normalized identity: `HuggingFaceTB / HuggingFaceTB/SmolLM3-3B-ONNX / 583cadea149c60c0a737786f61ace5775e165d99 / q4 / onnx`.

The publisher card states Apache-2.0. The ONNX Runtime example names `onnx/model_q4.onnx` and `onnx/model_q4.onnx_data` and builds a float32 cache. Published graph plus external data plus tokenizer and configuration files is 2,854,440,223 bytes. The 8,192-token resident estimate is 5,404,577,055 bytes. Both are inside the ceilings. Context in config is 65,536. The chat template contains official tool-call JSON, so the outcome is `requires-empirical-screening`. Remote code is not required. `discoveryScore` is 94. `weightedScore` stays null.

## smollm3-3b-onnx-fp16

Normalized identity: `HuggingFaceTB / HuggingFaceTB/SmolLM3-3B-ONNX / 583cadea149c60c0a737786f61ace5775e165d99 / fp16 / onnx`.

This is the same revision and a different artifact. The publisher example does not name the fp16 files. Published size is 6,178,840,919 bytes. The 8,192-token resident estimate uses a float16 cache and is 8,124,997,975 bytes. Both are inside the ceilings. The outcome is `requires-empirical-screening`. `discoveryScore` is 93. This identity is not equivalent to the q4 identity.

## Ranking

Both rows pass the discovery mandatory criteria. The q4 row ranks first because its runtime evidence is the documented runtime example. The fp16 row is second. No third ranking-eligible publisher ONNX identity in the approximate 1B to 3B class closed without a mandatory exclusion.

The record is [landscape.json](../../candidates/discovery/landscape.json). Scoring rules are in [governed-candidate-discovery.md](../architecture/governed-candidate-discovery.md).
