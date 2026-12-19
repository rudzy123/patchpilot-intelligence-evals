# Proposed graph operator allowlist

The historical no-Run inspector rejects every nonstandard domain. That includes `com.microsoft`. Track 12D recorded that the plan does not decide whether `com.microsoft` is a custom domain, and the gate fails closed.

Pinned ONNX Runtime `v1.31.1` first-party evidence at commit `6af1a932e2286d5c58166085d24c68783033edee`:

- `include/onnxruntime/core/graph/constants.h` defines `kMSDomain` as `com.microsoft`.
- `docs/ContribOperators.md` at tag `v1.31.1` documents `com.microsoft.MatMulNBits` since operator-set version 1.
- `onnxruntime/core/graph/contrib_ops/contrib_defs.cc` registers `MatMulNBits` in `kMSDomain` with `SinceVersion(1)`.
- `onnxruntime/contrib_ops/cpu/cpu_contrib_kernels.cc` registers CPU kernels for `MatMulNBits` at kernel version 1 for `float` and `MLFloat16`.

The proposed closed allowlist contains only that evidence-backed tuple:

| Domain | Operator | Operator-set version | CPU kernel | Graph use |
|---|---|---|---|---|
| `com.microsoft` | `MatMulNBits` | 1 | version 1, `CPUExecutionProvider` | `unobserved` |

A blanket `com.microsoft` exemption is not proposed. Other `com.microsoft` operators stay rejected unless a later Session adds a separately evidenced tuple. Standard domains remain the historical set. The pinned SmolLM3 graph was not inspected in this Session, so graph-specific operator use stays `unobserved`.

The historical `inspect_graph` default is unchanged. The proposed policy is available only through the new graph-inspection interface. Live acquisition stays blocked until Principal Architect adoption and a later authorized graph inspection.

The policy document digest is recorded in the Track 12P-0 contract. The architecture note does not authorize graph loading, session creation, or `Run`.
