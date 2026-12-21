# Closed graph operator policy

The historical inspector still rejects every nonstandard domain. A blanket `com.microsoft` exemption stays prohibited.

First-party ONNX Runtime `v1.31.1` evidence at commit `6af1a932e2286d5c58166085d24c68783033edee` supports one CPU tuple:

| Domain | Operator | Operator-set version | CPU kernel | CPU types | Provider | Graph use |
|---|---|---|---|---|---|---|
| `com.microsoft` | `MatMulNBits` | 1 | version 1 | `float`, `MLFloat16` | `CPUExecutionProvider` | `unobserved` |

The schema also lists `bfloat16`. The pinned CPU kernel registration does not. The closed policy rejects `bfloat16` for this tuple. Other `com.microsoft` operators stay rejected.

The closed inspector enforces domain, operator, opset version, activation and weight dtypes, and CPU provider. It stops on unknown operators, unsupported types or versions, unsafe external-data references, or provider uncertainty. Rejection does not create a session.

The actual SmolLM3 graph remains unobserved. The prospective policy may be applied only after a future separately approved acquisition and verified-unsealed inspection. Gate D is `passed` as that prospective closed policy. Live graph-policy adoption stays withheld.
