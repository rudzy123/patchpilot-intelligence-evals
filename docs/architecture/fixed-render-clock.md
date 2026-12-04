# Fixed render clock

The adopted clock is policy version `fixed-render-clock-1.0.0`. The instant is `2026-01-01T00:00:00Z`. The timezone is `UTC`. The locale is `C`. The approved format allowlist contains only `%d %B %Y`. The output is `01 January 2026`.

Any other format fails closed with `clock-format-denied`. A missing clock fails closed with `clock-denied`. A timezone other than `UTC` or a locale other than `C` fails closed with `host-clock` before rendering. There is no host-clock, host-timezone, or host-locale fallback. `preservesPublisherSemantics` stays false. The publisher function remains local `datetime.now().strftime`, and this policy does not call it.

Eleven regression fixtures reach the single `strftime_now("%d %B %Y")` call. The `system-override` fixture does not. That fixture is not selected to avoid the clock.

The Track 12B clock record stays unadopted. This record is the later PatchPilot adoption.

The record is [fixed-render-clock.json](../../candidates/discovery/fixed-render-clock.json). Its schema is [fixed-render-clock.schema.json](../../schemas/fixed-render-clock.schema.json). The protocol note is [patchpilot-rendering-protocol.md](patchpilot-rendering-protocol.md).
