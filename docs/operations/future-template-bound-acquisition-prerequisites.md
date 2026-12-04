# Future template-bound acquisition prerequisites

Track 12B does not authorize acquisition planning. A later protocol-override review has these prerequisites. That review still needs its own decision before any acquisition plan exists.

1. Adopt one exact pinned byte string without normalization. Transformers 4.47.0 and 4.53.3 would load the standalone file. This session does not adopt that selection.
2. Adopt or reject the frozen clock explicitly. The evaluated instant `2026-01-01T00:00:00Z`, timezone `UTC`, locale `C`, format `%d %B %Y`, output `01 January 2026`, is not adopted here and does not preserve local `datetime.now().strftime`.
3. Fix one reasoning mode. The publisher default is `/think`. `/no_think` is supported and is not the default. Do not select `/system_override` only to avoid the clock.
4. Leave the pad conflict unresolved. Pad id `128004` and the tokenizer pad string `<|im_end|>` disagree. Do not invent a mapping. Batch-size-1 screening must not write a pad id.
5. Withhold token-identity claims until tokenizer payload evidence exists. `tokenizer.json` stays unretrieved.
6. Do not create an acquisition plan, a plan digest, an operator approval, a cache, a quarantine root, a verified root, or a result root in that review unless a later decision authorizes it.

The readiness record is [template-readiness-decision.json](../../candidates/authorization/template-readiness-decision.json). The decision note is [track12b-readiness-decision.md](../discovery/track12b-readiness-decision.md).
