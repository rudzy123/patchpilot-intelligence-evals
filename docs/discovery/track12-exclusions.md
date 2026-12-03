# Track 12 exclusions

Excluded identities are not discovery-scored. `discoveryScore` stays null and `rankingEligible` stays false.

## Closed and prior records

`LiquidAI/LFM2.5-1.2B-Instruct` at source revision `b9d816ab510f9a28dca37cb182e9da8b0226e13c` stays closed. The ONNX repository `LiquidAI/LFM2.5-1.2B-Instruct-ONNX` at revision `10f72e70abf67ac0fd7ebf15bc5854726891d864` stays with it. A prompt-only change is not a new candidate. A newer revision of that repository is not ranked.

`gemma-3`, `olmo-2`, `qwen2.5`, and `smollm2` stay prior checkpoints, including another size, quantization, mirror, or revision. `smollm3` is a different family identity and is not covered by the `smollm2` exclusion. `qwen3` is not covered by the `qwen2.5` exclusion.

## This session

The SmolLM3 fp32 ONNX pair at the same revision publishes 12,334,174,552 graph-plus-data bytes. That exceeds the 8,589,934,592 byte artifact ceiling. The q4 and fp16 identities are not this artifact.

`Qwen/Qwen3-1.7B` at `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e` has no publisher ONNX graph. A community ONNX conversion is not authority.

`ibm-granite/granite-3.3-2b-instruct` at `707f574c62054322f6b5b04b6d075f0a8f05e0f0` has no publisher ONNX graph.

`microsoft/Phi-4-mini-instruct` at `cfbefacb99257ffa30c83adab238a50856ac3083` publishes modeling Python and is tagged `custom_code`. The safetensors parameter total is 3,836,021,760.

`LiquidAI/LFM3-1.7B` is not the historical candidate. Its license conditions commercial use on an annual-revenue threshold, and the source repository requires publisher Python. `LiquidAI/LFM3-1.7B-ONNX` at `57c125dfa29f2d39157e280b1d1f7480b8736d8d` publishes `configuration_lfm3.py` and carries the same license condition. Those exclusions do not depend on the recommended finalist, so discovery continues.

The record is [exclusions.json](../../candidates/discovery/exclusions.json).
