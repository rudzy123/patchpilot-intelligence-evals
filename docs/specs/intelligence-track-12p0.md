# Intelligence Track 12P-0: Acquisition Executor Hardening and Synthetic Rehearsal

> **Authority:** This committed specification is the bounded execution contract for `patchpilot-intelligence-evals`. Repository security rules and historical sealed evidence prevail. Stop on conflicts. This Session is code-and-fixture-only; it grants no live acquisition, diagnostic access to preserved external bytes, runtime loading, or operator approval.

## 1. Principal Architect decision and mission

The independent architecture review of synchronized main after Track 12O identified a credible systemic problem: the first real acquisition attempt has also been the first end-to-end integration test. It found duplicated attempt-bound executors, incomplete post-consumption error recording, an unverified graph-domain assumption, and artifact roots under age-managed `/var/tmp`. These findings are advisory until checked against the repository; Cursor must verify the cited code and history, not accept the review as new authority.

**Mission:** Establish one candidate-parameterized, testable, fail-closed acquisition executor with a synthetic end-to-end rehearsal before another single-use live attempt. Define a prospective graph operator/domain policy and durable-root prerequisite. Preserve all sealed historical identities and consumed attempts. Do not conduct a live attempt.

- Repository: `patchpilot-intelligence-evals` only.
- Branch: `feat/intelligence-track-12p0-acquisition-rehearsal`.
- Authority commit: `docs(spec): define Intelligence Track 12P-0`.
- Proposed outcome commit, if accepted: `refactor(evals): harden and rehearse acquisition executor`.
- Baseline: Track 12O merged, inventory contract `candidate-inventory-canonicalization-1.0.0`, digest `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f`, review digest `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`.
- Track 12N attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942` remains consumed, inventory gate failed, no seals or promotion.

## 2. Scope and non-negotiable boundaries

**Allowed:** read repository code and committed evidence; inspect first-party documentation and pinned headers as metadata; change reusable executor code; introduce candidate descriptors and synthetic test doubles; add state journal, deterministic failure handling and preflight checks; run local tests and read-only review; update concise documentation and execution record.

**Forbidden:** download runtime or candidate bytes; read, hash, parse, mount, chmod, move, delete or reuse preserved Track 12N external artifacts; create real external attempt roots; invoke the real ONNX Runtime library; parse the actual preserved model graph; create a real ONNX session; call `Run`; issue operator approval; create a new live plan/checkpoint/attempt; seal or promote real artifacts; change dependencies without new authority; modify historical records; commit, push, PR or merge by Cursor.

**Frozen product authority:** `candidateExecuted=false`, `empiricalScreenPassed=false`, `weightedScore=null`, `selectionOutcome=no-selection`, `productionReady=false`. CPU-only and mechanical no-Run boundaries remain intact.

## 3. Governing design decisions

### A. One parameterized executor

Create one reusable execution path taking validated inputs:

- sealed acquisition plan and version;
- machine-specific checkpoint;
- independent operator approval evidence (only synthetic approval in tests);
- executor code identity and validated environment probe;
- candidate descriptor (file roles, graph path, external-data paths, runtime and provider bindings);
- transport, filesystem, sandbox and clock abstractions for synthetic tests.

**No** attempt ID, operator name/time, device ID, observed free bytes, host path, source URL, or plan/checkpoint digest embedded as executable module constants. Values must be validated at runtime from authority records. Preserve historical executors as historical evidence where required, but do not let a new live plan select them. Prefer one shared implementation rather than a third copy. Do not rewrite historical outcomes or remove validators needed to replay them.

### B. Synthetic full-path rehearsal before live use

Use a fake HTTPS opener serving tiny deterministic bytes, a synthetic plan/checkpoint/approval, a temporary filesystem and a fake hardened-launcher interface. Exercise **the same orchestration entrypoint** that future live execution will use, not only isolated helper functions or source-text order checks.

The positive rehearsal must traverse: approval validation, attempt consumption, transfer, byte and inventory verification, safe extraction, graph-inspection interface, synthetic CPU-only no-Run load-proof interface, sealing, atomic no-replace promotion, and re-verification. The fake launcher must never load ONNX Runtime or execute a model. Negative rehearsals inject a failure at each phase, including failure after consumption, and assert no unauthorized downstream work.

### C. Durable state and exception containment

Once an attempt is consumed, record each state transition in a bounded append-only, fsynced journal, including phase, failure code, timestamp, previous-state binding and safe redacted exception type. Validate recovery from interruption and partial journal writes. Catch unexpected `Exception` at the **outer orchestration boundary after consumption** and persist `unclassified-error` with safe type information; do not catch `BaseException`, silently continue, or treat an unknown failure as success. Preserve an explicit pre-consumption failure path. A state-write or fsync failure must itself fail closed and be reported as evidence incomplete.

### D. Graph domain/operator policy

The independent review suspects `MatMulNBits` may appear under `com.microsoft`, while existing graph gating rejects all nonstandard domains. **This is not verified for the pinned SmolLM3 graph.** Do not add a blanket `com.microsoft` exemption.

Review the exact pinned ONNX Runtime version's first-party operator documentation/source and existing graph policy. Produce a closed proposed allowlist of `(domain, op_type, version/opset constraints)` **only where first-party evidence supports CPU availability**, and mark graph-specific use as `unobserved`. Update synthetic fixtures to represent realistic domain-qualified operators. If a safe allowlist cannot be established statically, record `graph-policy-unresolved` and block a later live attempt. Actual preserved graph inspection is **not authorized** in this Session.

### E. Durable root and approval integrity

Define a future external root outside age-managed `/var/tmp`, operator-owned, mode `0700`, symlink-free, on approved filesystem(s), with sufficient capacity and same-device promotion pairs. Do not create it here. A future preflight must fail if cleanup policy can age out promoted artifacts.

Define how a future operator approval binds **the exact merged, green-CI executor commit SHA** as well as plan, checkpoint, attempt, routes, roots and environment. Prefer an operator-only confirmation or signature not writable by the Agent; if the mechanism is not yet feasible, record the residual and block live execution rather than pretending an Agent-writable file is independent approval.

The execution path must reject dirty/uncommitted executor code and lack of verifiable required CI checks on the exact execution SHA. Do not claim a current ruleset is enforced solely from a committed `not-applied` governance record; report the need for operator read-back separately.

## 4. Ordered tasks

1. **Authority and evidence audit.** Verify clean main/branch ancestry, Track 12O seal, consumed Track 12N attempt, existing executor duplication, state handling, graph policy and test gaps. Read all applicable `AGENTS.md` and security rules.
2. **Architecture contract.** Define a candidate-neutral descriptor, sealed-input interface, code-SHA/CI gate, journal/state semantics, fake transport and fake sandbox. Identify historical paths that must remain read-only.
3. **Consolidate the executor.** Implement one orchestration path; retain historical replay without copying forward attempt constants. Integrate Track 12O's shared verifier.
4. **Contain failures.** Implement fsynced transition journal, recovery and outer unexpected-exception classification, including failure of evidence persistence.
5. **Graph and storage policy.** Establish evidence-backed proposed operator/domain allowlist (or unresolved blocker), realistic synthetic fixtures, and a durable-root preflight contract. No live graph access or host changes.
6. **End-to-end synthetic rehearsal.** Prove success through fake promotion and re-verification, then inject failures at each phase; test dirty/unverified commit refusal, approval tampering, no-Run and CPU-only restrictions.
7. **Verification and independent review.** Frozen sync, Ruff, strict mypy, complete pytest, Track 12O and Track 12N review validators, all merged validators, workflow/dependency checks, docs/links, prohibited-artifact scan, `git diff --check`, fresh independent read-only verifier. Do not run live network/acquisition commands.
8. **Handoff.** Complete execution record with actual evidence, exact changed paths, residuals and recommended live Session prerequisites; stop before outcome commit.

## 5. Acceptance criteria and stop conditions

**Pass only if:** the shared executor is parameterized; the synthetic positive path reaches reverified fake promotion; every injected failure after consumption leaves a durable attributable record; no historical record or external artifact changes; CPU-only/no-Run remain enforced; the graph allowlist is evidence-backed or explicitly blocks live use; durable root and independent approval/green-CI requirements are specified; all required checks pass.

**Stop** on unverified source/ABI assumptions, inability to prevent historical-attempt reuse, incomplete journal durability, unsafe exception swallowing, graph allowlist ambiguity, need for real payloads, or inability to enforce code identity/approval integrity. Do not broaden into candidate prompt, tokenizer, scoring or production integration work.

Final disposition exactly one:

- `acquisition-executor-rehearsed-and-hardened`
- `acquisition-executor-rehearsal-incomplete`
- `blocked-by-unresolved-authority`

A successful Track 12P-0 authorizes **no transfer**. The next live acquisition Session requires a new committed plan and checkpoint, a fresh attempt, independently verified operator approval and a green merged executor SHA.

## 6. Review workflow and handoff

Return: baseline/ancestry; verified findings; shared executor contract; synthetic positive and per-phase negative evidence; journal and exception behavior; proposed graph allowlist with source references; durable-root/approval/CI gates; changed files; verification; independent verifier; frozen authority; proposed outcome commit.

End exactly one:

`INTELLIGENCE TRACK 12P-0 READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

`INTELLIGENCE TRACK 12P-0 BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`

Copilot performs Principal Architect review. A **fresh separate Cursor Agent chat** applies only authorized bounded corrections and performs final independent verification. Rudolf controls commit, protected PR, merge and main synchronization.
