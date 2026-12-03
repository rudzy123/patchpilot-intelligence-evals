# Track 12 source register

Retrieval date: 2026-12-02. Sources are publisher cards, repository files at an immutable revision, or repository authority already committed here. No weight file was downloaded. Listing sizes are upstream statements.

## Publisher sources

SmolLM3 ONNX card, config, root listing, and `onnx/` listing at revision `583cadea149c60c0a737786f61ace5775e165d99`:

- `https://huggingface.co/HuggingFaceTB/SmolLM3-3B-ONNX/blob/583cadea149c60c0a737786f61ace5775e165d99/README.md`
- `https://huggingface.co/HuggingFaceTB/SmolLM3-3B-ONNX/blob/583cadea149c60c0a737786f61ace5775e165d99/config.json`
- `https://huggingface.co/api/models/HuggingFaceTB/SmolLM3-3B-ONNX/tree/583cadea149c60c0a737786f61ace5775e165d99`
- `https://huggingface.co/api/models/HuggingFaceTB/SmolLM3-3B-ONNX/tree/583cadea149c60c0a737786f61ace5775e165d99/onnx`

The source model API is mutable. The claim is bound to returned sha `a07cc9a04f16550a088caea529712d1d335b0ac1`:

- `https://huggingface.co/api/models/HuggingFaceTB/SmolLM3-3B`

The Apache-2.0 grant is the canonical license page, and the license text is not copied:

- `https://www.apache.org/licenses/LICENSE-2.0`

Other inspected publisher revisions:

- Qwen3-1.7B at `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`. The card states 32,768 context tokens. The config states `max_position_embeddings` 40,960. Both meet the 8,192 floor. The file list has no ONNX graph.
- Granite-3.3-2B-Instruct at `707f574c62054322f6b5b04b6d075f0a8f05e0f0`. Apache-2.0. The file list has no ONNX graph.
- Phi-4-mini-instruct at `cfbefacb99257ffa30c83adab238a50856ac3083`. MIT. The repository publishes modeling Python and is tagged `custom_code`.
- LFM3-1.7B at `1da06bec6a819da10b54c67e5c90972b46d81871`, and LFM3-1.7B-ONNX at `57c125dfa29f2d39157e280b1d1f7480b8736d8d`. The license conditions commercial use on an annual-revenue threshold. The ONNX revision publishes `configuration_lfm3.py`. This repository is not the historical LFM2.5 candidate.

## Repository authority

The closed historical candidate is read from [historical-governance-applicability.json](../../candidates/authorization/historical-governance-applicability.json). Prior families are read from [candidate-pre-screen.md](../architecture/candidate-pre-screen.md). The runtime pin is read from [runtime-evidence.md](../provenance/runtime-evidence.md).

The sealed register is [source-register.json](../../candidates/discovery/source-register.json).
