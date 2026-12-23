# Track 12P-2 operator readiness

Repository Contracts validates the operator-readiness gates. The validators do not transfer a payload, create a real external root, generate a signing key, load a graph, create a session, issue operator approval, or call `Run`.

```bash
uv run patchpilot-evals independent-operator-signing-validation
uv run patchpilot-evals github-executor-authority-validation
uv run patchpilot-evals durable-storage-proposal-validation
uv run patchpilot-evals graph-policy-continuity-validation
uv run patchpilot-evals operator-acquisition-readiness-validation
uv run patchpilot-evals track12p2-implementation-review-validation
```

The accepted review is [track12p2-implementation-review.md](../provenance/track12p2-implementation-review.md). Its digest is `f3e462190a25b91feb6c46fd7fab40e23b6b24e7df1b8936d432d90041714de8`, produced by `review_digest`.

## Operator checkpoint A

The sealed readiness proposal names dedicated account `patchpilot-signer` or a hardware token with physical user presence. A separate Unix signing account alone is insufficient while the development user `rudzy123` belongs to `sudo`, `docker`, and `lxd`. Ordinary Unix filesystem permissions do not isolate the signer from an Agent with potential host-administration capabilities. Hardware-backed, independently operator-controlled signing is the preferred future direction, subject to compatibility and threat-model validation. This Session does not select or provision a real hardware signer. Private key path proposal: `/opt/patchpilot-evals/signer/ed25519.pem`. Public trust anchor proposal: `/etc/patchpilot-evals/operator-approval.pub`. Cursor must not generate, read, or request the real private key. After operator setup outside Cursor, confirm that uid 1000 cannot read the private key, switch to the signer, invoke an unattended signer, or replace the public key. Gate A stays `blocked` until that isolation is demonstrated.

## Operator checkpoint B

Read-only commands:

```text
gh api repos/rudzy123/patchpilot-intelligence-evals/commits/COMMIT_SHA/check-runs
gh api repos/rudzy123/patchpilot-intelligence-evals/rulesets/26864084
gh api repos/rudzy123/patchpilot-intelligence-evals/rules/branches/main
```

`COMMIT_SHA` is the subsequent acquisition Session's merged executor SHA. Distinguish pull-request checks from push checks. A missing required check is not a pass. Do not modify rulesets.

## Operator checkpoint C

Proposed path: `/srv/patchpilot-evals-artifacts`. Operator-only setup, after explicit approval outside Cursor:

```text
sudo install -d -o rudzy123 -g rudzy123 -m 0700 /srv/patchpilot-evals-artifacts
```

Post-setup read-back, read-only:

```text
findmnt -T /srv/patchpilot-evals-artifacts
stat /srv /srv/patchpilot-evals-artifacts
df -B1 /srv/patchpilot-evals-artifacts
```

This procedure does not authorize a new plan, checkpoint, attempt, operator approval, payload transfer, graph load, session, or `Run`.
