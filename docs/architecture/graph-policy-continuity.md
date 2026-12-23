# Closed graph-policy continuity

The merged closed policy still admits only `("com.microsoft", "MatMulNBits", 1)` on `CPUExecutionProvider` with CPU types `float` and `MLFloat16`. The digest remains `57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d`.

Blanket `com.microsoft` allowance stays prohibited. `bfloat16` stays rejected. The preserved Track 12N graph was not opened. The actual SmolLM3 graph remains unobserved. Dynamic CPU provider binding and no-Run session proof stay unverified.

Gate D is `passed` as that prospective closed policy. Live graph-policy adoption stays withheld.
