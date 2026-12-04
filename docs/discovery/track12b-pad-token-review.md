# Track 12B pad-token review

Pad authority stays unresolved.

| Source | Pad evidence |
| --- | --- |
| `config.json` | id `128004` |
| `generation_config.json` | id `128004` |
| `added_tokens_decoder` | `<|finetune_right_pad_id|>` |
| tokenizer `pad_token` | `<|im_end|>` |
| `special_tokens_map.json` | `<|im_end|>` |
| `padding_side` | absent, classification `unresolved` |

EOS id `128012` and string `<|im_end|>` agree across config, generation config, added tokens, and the template. BOS id `128000` is present in config and generation config, tokenizer `bos_token` is null, and added-token content is `<|begin_of_text|>`. The template does not emit `bos_token`.

`padOverrideRequired` stays false. `inventedMapping` stays false. `tokenizerJsonDownloaded` stays false. `batchSizeOneRequiresPadding` stays false. An all-ones attention mask for batch size 1 does not require a written pad id. `codeExampleIsGraphEvidence` stays false.

The record is [special-token-authority.json](../../candidates/discovery/special-token-authority.json). The architecture note is [tokenizer-special-token-authority.md](../architecture/tokenizer-special-token-authority.md).
