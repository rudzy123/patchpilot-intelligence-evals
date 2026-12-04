# Tokenizer special-token authority

Token facts in Track 12B come from bounded metadata retrieved on 2026-12-04. `tokenizer.json` stays undownloaded. No pad mapping is invented. No token-level equivalence is claimed. The README sample is not graph evidence.

EOS agrees. Config and generation config use id `128012`. The token string is `<|im_end|>`. Added-token content for `128012` is `<|im_end|>`. The template emits that string. Classification is `sources-agree`.

BOS id `128000` is in config and generation config. Tokenizer `bos_token` is null. Added-token content for `128000` is `<|begin_of_text|>`. The template does not emit `bos_token`. Prepend behavior stays unresolved. Classification is `unresolved`.

Pad id `128004` agrees in config and generation config. Added-token content is `<|finetune_right_pad_id|>`. Tokenizer `pad_token` and `special_tokens_map` say `<|im_end|>`. No `padding_side` field is present. Classification is `unresolved`. `padOverrideRequired` stays false. Batch size 1 with an all-ones attention mask does not require writing a pad id.

`response_template` exists at the pin and does not establish the PatchPilot response schema. Parent revision `af50613703fb6f10ffcb21b27ad48edcb8334232` has the same template hashes and no `response_template`. Mutable `main` on 2026-12-04 matches the pin for both template files. Mutable `main` is not authoritative. Pre-pin history is drift only.

The record is [special-token-authority.json](../../candidates/discovery/special-token-authority.json). The pad review is [track12b-pad-token-review.md](../discovery/track12b-pad-token-review.md).
