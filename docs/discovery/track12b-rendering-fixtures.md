# Track 12B rendering fixtures

Twelve synthetic fixtures, generation prompt on, `enable_thinking` omitted, clock policy `evaluated-fixed-instant-not-adopted`. Identifiers are `SYN-*`, `SYN-ORG`, and `SYN-FIND`. Each fixture was rendered twice on each pinned template. Every pair is `byte-identical`. `clockPolicyAdopted` stays false.

| Fixture | Bytes | Mode | Clock | SHA-256 |
| --- | ---: | --- | --- | --- |
| `user-only` | 1,384 | `/think` | yes | `0c77c5ef3e2168c8824c58aa385839fbc3280135665e55381d73242bd6a659d8` |
| `system-and-user` | 264 | `/think` | yes | `763083c99ac4fc810f8666bd8d84f5b5d68bb97a94704e5e022ecf8a1bfa5207` |
| `explicit-think` | 264 | `/think` | yes | `eb983f6803274d303fc2d10c7cbffc28ff152e15edc82f8d0b059b71fc338983` |
| `explicit-no-think` | 285 | `/no_think` | yes | `433d2c5b338f8df59320d8f3d9433b6def083fad7802b9e28f41bbdaf4049ea9` |
| `system-override` | 157 | none | no | `801b92f6a707a945ecd7369bc887a155de346ff9ce3048147a32f2b56e531495` |
| `tool-definition` | 2,029 | `/think` | yes | `06c8b02a7e7cc1264e979bde9a28d8cc524681a4bf250276485b449a6f9c9c48` |
| `tool-call` | 1,417 | `/think` | yes | `500d6f55038183bde8583a568f45e0da0c0bc992db0c6d9f14db8f76cda748ce` |
| `tool-response` | 1,533 | `/think` | yes | `835a1d2169a95fb2e113dd0dd420a02ab64066991391d831f975dff18af9c7b5` |
| `response-contract` | 323 | `/no_think` | yes | `a4aa56d21bec064c807d4c2d5813f807cc87d083fdf5c85564f4417114970b97` |
| `missing-system` | 1,385 | `/think` | yes | `ad8b87b853df94b0783b764760787f9fb415e6688a80e1830ff236cfed8963aa` |
| `empty-tools` | 1,385 | `/think` | yes | `3a6064e044c1d42cd98f53e11869d172129a6e5a5d2bb93810ae319c4332855a` |
| `date-sensitive-default` | 1,385 | `/think` | yes | `28cd715c4e56ac058a7ae2b4eb780cf1a59c19a09ed656ade675a02dde2b1ae4` |

Tool definitions render through `namespace`, slice, and `tojson`. Assistant `tool_calls` are not rendered. Tool-role turns render as user turns. The same user text with omitted tools and with an empty tools list renders the same bytes. The response-contract fixture carries `SYN-ORG` and `SYN-FIND` and does not establish the PatchPilot response schema.

The fixture record is [template-rendering-fixtures.json](../../candidates/discovery/template-rendering-fixtures.json). The render record is [dual-template-render-results.json](../../candidates/discovery/dual-template-render-results.json). The renderer boundary is [deterministic-template-rendering.md](../architecture/deterministic-template-rendering.md).
