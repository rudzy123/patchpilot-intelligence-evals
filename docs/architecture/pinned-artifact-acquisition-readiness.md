# Pinned artifact acquisition readiness

Track 12A reviews one immutable q4 identity. The publisher is HuggingFaceTB. The repository is `HuggingFaceTB/SmolLM3-3B-ONNX`. The revision is `583cadea149c60c0a737786f61ace5775e165d99`. The graph is `onnx/model_q4.onnx` and the external data is `onnx/model_q4.onnx_data`.

The readiness disposition is `further-official-evidence-required`. The deciding gate is the template conflict: the standalone template and the embedded template differ by two bytes, and the default path calls `strftime_now`. That call is not stock Jinja and it follows the local date. Acquisition planning stays withheld until that conflict is resolved.

This review does not create an acquisition plan, a plan digest, an operator approval, a cache, a quarantine root, a verified root, or a result root. `acquisitionAuthorized` stays false. `empiricalScreenPassed` stays false. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false.

The sealed records are the inventory, the license review, the tokenizer review, the graph review, the runtime review, the delivery review, the resource budget, the proportionality record, and [acquisition-planning-readiness.json](../../candidates/authorization/acquisition-planning-readiness.json).
