# SmolLM3 reasoning and padding boundary

## Reasoning mode

`/no_think` is the only authorized reasoning mode for Finding Explanation Assistant prompts. That choice is a PatchPilot product rule. The publisher default remains `/think` and is preserved as a fact. The README sample does not create that rule.

Ordinary prompts render with `enable_thinking` set to false and the adopted clock. The rendered `Reasoning Mode:` line must be exactly `/no_think`. An omitted `enable_thinking` value is unfixed and fails closed. A system message that still selects `/think` after `/no_think` is removed fails closed. The long Thought/Solution persona is rejected. The empty `<think>` span emitted by the `/no_think` template branch is the publisher suppression marker. It is not a request for chain-of-thought material.

`/system_override` is prohibited for ordinary evaluation prompts. It remains available only as the separately governed `system-override` regression fixture. The template bytes are not rewritten.

The mode record is [reasoning-mode-policy.json](../../candidates/discovery/reasoning-mode-policy.json). Its schema is [reasoning-mode-policy.schema.json](../../schemas/reasoning-mode-policy.schema.json).

## Renderer

The authoritative renderer is `patchpilot_intelligence_evals.bounded_template_renderer`. Its source digest is `a4c9d4eabab4a06558d512b5f2959be80f2c06e2f98f8a360b562f8787e90237`. The contract version is `bounded-renderer-contract-1.0.0`.

Approved globals are `add_generation_prompt`, `enable_thinking`, `messages`, `namespace`, `strftime_now`, and `tools`. The approved filter is `tojson`. The approved tests are `defined` and `string`. The approved methods are `lstrip`, `replace`, and `rstrip`. Undefined names are false only in conditionals. Interpolation or serialization of an undefined value fails closed. Unsupported syntax fails closed. The implementation does not claim arbitrary Jinja or Transformers equivalence.

Filesystem, environment, network, import, subprocess, reflection, and host-clock access stay closed. The supported subset identity is the `jinjaSubsetIdentity` field of the contract, the SHA-256 of the canonical construct classification.

The contract is [bounded-renderer-contract.json](../../candidates/discovery/bounded-renderer-contract.json). Its schema is [bounded-renderer-contract.schema.json](../../schemas/bounded-renderer-contract.schema.json).

## EOS, BOS, and padding

EOS ID `128012`, `<|im_end|>`, stays authoritative. BOS ID `128000`, `<|begin_of_text|>`, stays unresolved for prepend behavior. No BOS is injected.

The batch-size-1 screen uses one sequence, an all-ones attention mask, no pad position, and no written pad ID. That boundary is sufficient for batch-size-1 planning. It does not confirm that a later no-Run graph inspection will accept the shape. General padding stays `unresolved`. Pad ID `128004` still maps, in bounded metadata, to `<|finetune_right_pad_id|>`, while the tokenizer pad string remains `<|im_end|>`. No EOS-as-pad rule is adopted. No mapping is invented.

Token-level proof stays false. `tokenizer.json` stays undownloaded. Graph load and `Run` stay unauthorized.

The padding record is [batch-one-padding-policy.json](../../candidates/discovery/batch-one-padding-policy.json). Its schema is [batch-one-padding-policy.schema.json](../../schemas/batch-one-padding-policy.schema.json). The protocol note is [patchpilot-rendering-protocol.md](patchpilot-rendering-protocol.md).
