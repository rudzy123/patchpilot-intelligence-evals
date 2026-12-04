# Template clock policy

The pinned templates call `strftime_now("%d %B %Y")` once, on the branch that is not `/system_override`. Transformers v4.47.0 defines that function in `src/transformers/utils/chat_template_utils.py` lines 419–420 as `datetime.now().strftime(format)`. That is local naive time in the process locale. The same file replaces `tojson` with `json.dumps(..., ensure_ascii=False)`.

Implicit default, `/think`, `/no_think`, tools absent, tools present, and empty tools all reach the call. `/system_override` does not. It also drops the metadata block, and the rendered system content keeps the leading space that remains after `replace("/system_override", "").rstrip()`. This session does not select `/system_override` to bypass the clock.

When the function is absent, every non-override fixture fails with `clock-denied`. The override fixture still renders. Host clock, host timezone, and host locale stay prohibited.

The evaluated candidate is instant `2026-01-01T00:00:00Z`, timezone `UTC`, locale `C`, format `%d %B %Y`, output `01 January 2026`. Every other format is rejected. `adopted` stays false. The candidate does not preserve `datetime.now().strftime`. It would be a PatchPilot global. `preservesPublisherSemantics` stays false.

The publisher default leaves `enable_thinking` unset, which selects `/think` and the long Thought/Solution persona when custom instructions are absent. `/no_think` is publisher-supported and is not the default. The README sample uses `/no_think` and does not make it mandatory. `/no_think` contains the substring `/think`, so mode checks use the exact `Reasoning Mode:` line. This session fixes no mode.

The record is [deterministic-clock-policy.json](../../candidates/discovery/deterministic-clock-policy.json). Protocol identity is [protocol-rendering-identity.json](../../candidates/discovery/protocol-rendering-identity.json).
