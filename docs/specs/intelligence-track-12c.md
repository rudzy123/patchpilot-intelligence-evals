Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.

# Intelligence Track 12C: PatchPilot Rendering Protocol Override Review

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12C
- **Mission:** Decide whether to adopt a candidate-specific, PatchPilot-controlled deterministic rendering protocol for the pinned `HuggingFaceTB/SmolLM3-3B-ONNX` q4 identity, seal its exact template, clock, reasoning-mode, renderer, special-token, and fixture authority, and determine whether controlled acquisition planning may proceed in principle.
- **Base commit:** The parent of the authority commit adding this specification and its execution record. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.
- **Expected repository state:** Track 12B merged; disposition `protocol-override-review-required`; no canonical template selected; fixed clock unadopted; reasoning mode unfixed; pad authority unresolved; acquisition planning, transfer, loading, and execution unauthorized; no payload downloaded.
- **Branch:** `docs/intelligence-track-12c-rendering-protocol`
- **Change type:** Review-only, zero-payload governance and protocol-identity decision. No candidate acquisition, graph loading, inference, cache mutation, selection, release, or deployment.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12C`
- **Recommended outcome commit:** `docs(evals): govern SmolLM3 rendering protocol`

## Architectural Outcome

Track 12C must answer:

> Should PatchPilot adopt a distinct deterministic rendering protocol for the pinned SmolLM3 q4 candidate, and if so, what exact immutable protocol identity governs all later acquisition and empirical screening?

Track 12C must decide:

1. Whether the exact standalone pinned `chat_template.jinja` is adopted as the canonical input template.
2. Whether standalone-first precedence is adopted as a PatchPilot rule rather than presented as publisher intent.
3. Whether a fixed UTC/C clock is adopted for the sole approved `strftime_now("%d %B %Y")` call.
4. Whether `/no_think` is the only authorized reasoning mode for the Finding Explanation Assistant.
5. Which bounded renderer implementation, version, globals, filters, tests, and undefined-variable behavior are authoritative.
6. Whether batch-size-1 screening may proceed with an all-ones attention mask and no written pad token.
7. Which EOS and BOS facts are authoritative and which padding facts remain unresolved.
8. The exact protocol-rendering identity digest inputs.
9. Whether the twelve sealed fixture outputs remain binding regression fixtures.
10. Whether later acquisition planning becomes authorized in principle.

Track 12C must end with exactly one disposition:

- `patchpilot-rendering-protocol-adopted`;
- `publisher-evidence-required`;
- `protocol-override-withheld`;
- `candidate-artifact-ineligible`;
- `blocked-by-unresolved-authority`.

Even an adopted result does not authorize payload transfer.

## Governing Authority

Before editing, Cursor must reread:

- every repository `AGENTS.md`;
- `README.md`, `SECURITY.md`, `CONTRIBUTING.md`, `NOTICE`, `LICENSE`, `.gitignore`, `pyproject.toml`, and `uv.lock`;
- protected workflows and Repository Contracts;
- response-contract governance and protocol-identity authority;
- Track 11A prospective governance;
- Track 12 discovery and implementation review;
- Track 12A acquisition-readiness review;
- Track 12B template evidence, byte comparison, fixtures, dual-template results, clock review, Jinja subset review, special-token review, readiness decision, and implementation review;
- all current schemas, validators, and tests.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Authorized Candidate Identity

- Publisher: `HuggingFaceTB`
- Repository: `HuggingFaceTB/SmolLM3-3B-ONNX`
- Revision: `583cadea149c60c0a737786f61ace5775e165d99`
- Precision: `q4`
- Format: `onnx`
- Graph: `onnx/model_q4.onnx`
- External data: `onnx/model_q4.onnx_data`

No other revision, precision, template, tokenizer, or artifact may contribute authority.

## Track 12B Baseline

Track 12C must preserve:

- disposition: `protocol-override-review-required`;
- canonical template selected: false;
- protocol identity sealed: false;
- override required: true;
- reasoning mode fixed: false;
- acquisition planning authorized: false;
- acquisition authorized: false;
- payload transfer authorized: false;
- empirical screen passed: false;
- selection outcome: `no-selection`;
- calibration: `not-approved`;
- comparison winner: null;
- production ready: false.

### Exact templates

- Embedded: 5,573 bytes; SHA-256 `253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184`.
- Standalone: 5,575 bytes; SHA-256 `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec`.
- Exact difference: standalone inserts `0x20 0x20` at offset 1229, line 35, column 1.
- All 12 committed fixture pairs rendered byte-identically.
- No semantic difference was declared.

### Clock and modes

- Sole clock call: `strftime_now("%d %B %Y")`.
- Eleven fixtures reach it; `/system_override` does not.
- Host time, timezone, and locale were not used.
- Frozen-clock candidate: `2026-01-01T00:00:00Z`, UTC, locale `C`, output `01 January 2026`.
- Publisher default: `/think`; supported alternative: `/no_think`; authorized mode remains unfixed.

### Tokens

- EOS: ID `128012`, `<|im_end|>`, sources agree.
- BOS: ID `128000`, `<|begin_of_text|>`, tokenizer BOS unset, prepend behavior unresolved.
- Pad ID: `128004`, bounded metadata maps to `<|finetune_right_pad_id|>`.
- Tokenizer and special-token map pad string: `<|im_end|>`.
- Padding side absent; general pad authority unresolved.
- `tokenizer.json` remains undownloaded; token-level equivalence is not established.

## Invariants

### Review-only and zero-payload

Track 12C must not:

- download graph, external data, `tokenizer.json`, model weights, or runtime payloads;
- clone the upstream repository;
- install a dependency beyond frozen sync;
- load the ONNX graph or create a model session;
- invoke `Run` or hosted inference;
- create an acquisition or execution plan, digest, approval, cache, quarantine root, verified root, or result root;
- modify Track 12B records;
- authorize candidate selection, integration, release, or deployment.

### Proposed PatchPilot-controlled protocol

Track 12C must evaluate this complete proposal as one indivisible protocol identity:

1. **Canonical template:** exact standalone pinned `chat_template.jinja`, 5,575 bytes, SHA-256 `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec`.
2. **Precedence:** standalone-first is an explicit PatchPilot rule. It is not represented as publisher intent.
3. **Clock policy:** fixed instant `2026-01-01T00:00:00Z`, timezone UTC, locale `C`, approved format `%d %B %Y`, output `01 January 2026`; every other format fails closed.
4. **Reasoning mode:** `/no_think` is mandatory for Finding Explanation Assistant prompts.
5. **System override:** prohibited for ordinary evaluation prompts; allowed only in separately governed fixtures.
6. **Renderer:** exact repository implementation and version, closed Jinja subset, no filesystem/environment/network/import/subprocess/reflection/host-clock access.
7. **Undefined values:** false only in conditionals; interpolation or serialization of undefined values fails closed.
8. **Padding:** batch size 1, all-ones attention mask, no padding position, no pad ID written during the mandatory six-run screen. No general EOS-as-pad rule is adopted.
9. **Termination:** EOS ID `128012` remains authoritative.
10. **BOS:** unresolved prepend behavior remains explicit; no BOS is injected unless later tokenizer evidence authorizes it.
11. **Fixtures:** all 12 Track 12B fixtures and output digests become regression evidence for rendering only.
12. **Tokenization:** token-level proof remains a post-acquisition requirement after `tokenizer.json` is verified.

The proposal may be adopted only as a **PatchPilot-controlled rendering protocol**, never as an unmodified publisher protocol.

### Candidate-neutral versus candidate-bound authority

The safety constraints are candidate-neutral:

- deterministic clock;
- no host state;
- bounded renderer;
- fail-closed undefined behavior;
- exact protocol identity;
- no hidden normalization.

The exact template, tokens, reasoning mode, and fixtures are candidate-bound to the pinned SmolLM3 identity.

### No hidden normalization

The canonical template digest applies to exact bytes. No trimming, whitespace collapse, line-ending conversion, Unicode normalization, JSON reserialization, or template rewriting is permitted.

### Clock governance

If adopted, the fixed-clock policy must have:

- policy version;
- exact instant;
- timezone;
- locale;
- approved format allowlist;
- rejection behavior;
- no host fallback;
- protocol digest contribution.

### Reasoning-mode governance

`/no_think` may be adopted because the product needs bounded, schema-oriented output and must not request or retain chain-of-thought-like material. The record must distinguish product protocol choice from publisher default behavior.

The protocol must fail closed if rendered output indicates `/think`, implicit thinking, or an unfixed mode.

### Renderer authority

The record must bind:

- implementation module and version;
- source digest;
- supported constructs;
- approved globals and filters;
- undefined-variable semantics;
- exception behavior;
- test-fixture version;
- no-host-state guarantees.

The renderer must not claim arbitrary Jinja or Transformers equivalence.

### Padding boundary

The batch-size-1 empirical screen may avoid padding only when:

- exactly one sequence is present;
- attention mask is all ones for every input token;
- no pad position is emitted;
- the graph accepts the resulting shape;
- later no-Run graph inspection and load proof confirm the interface.

General padding remains unresolved and cannot be generalized to batching or production.

### Protocol digest

The canonical protocol digest must cover canonical JSON containing at least:

- governance version;
- candidate identity and revision;
- template path, bytes length, and SHA-256;
- precedence rule;
- clock policy;
- reasoning mode;
- renderer identity;
- supported Jinja subset identity;
- undefined behavior;
- EOS/BOS/padding policy;
- fixture-set identity;
- all twelve rendered-output digests;
- response-schema identity placeholder or governing digest;
- protocol version.

Use the repository's authoritative canonical digest function. Do not hand-edit the digest.

### Adoption rule

`patchpilot-rendering-protocol-adopted` requires:

- the full proposal is approved;
- one exact template is selected;
- the fixed clock is adopted;
- `/no_think` is fixed;
- renderer identity is sealed;
- all 12 fixtures reproduce;
- undefined and unsupported behavior fails closed;
- padding policy is sufficient for batch-size-1 planning;
- no Track 12B identity changes;
- no new unresolved authority blocks planning;
- historical records remain unchanged.

### Acquisition readiness effect

If adopted, Track 12C may set:

```text
acquisitionPlanningReadiness:
  controlled-acquisition-planning-authorized-in-principle
```

This authorizes only a later acquisition-plan Session. It does not authorize payload transfer.

If adoption fails, acquisition planning remains unauthorized.

### Historical preservation

Track 12C must not rewrite Track 12, 12A, or 12B evidence. New records provide later governance authority while preserving historical findings.

### Frozen authority

Regardless of outcome:

- `acquisitionAuthorized: false`;
- `payloadTransferAuthorized: false`;
- `empiricalScreenPassed: false`;
- `weightedScore: null`;
- `selectionOutcome: no-selection`;
- `calibrationStatus: not-approved`;
- `comparisonWinner: null`;
- `productionReady: false`.

## Assumed Repository State

Before editing, Cursor must prove:

- repository root and synchronized `main`;
- Track 12B merged;
- authority commit parent equals `origin/main`;
- clean working tree after the authority commit;
- Track 12B implementation-review digest validates;
- both template identities and the two-byte difference match;
- all 12 fixture-output digests match;
- canonical template remains unselected;
- clock remains unadopted;
- reasoning mode remains unfixed;
- acquisition planning remains unauthorized;
- zero prohibited payload bytes were saved;
- no project runtime dependency changed;
- historical candidate remains unchanged;
- production authority remains frozen.

If any assumption is false, stop.

## Allowed Change Surface

Permitted:

- this specification;
- the Track 12C execution record;
- protocol-override architecture and governance;
- canonical-template adoption record;
- clock-policy adoption record;
- reasoning-mode adoption record;
- renderer-contract record;
- padding-boundary record;
- protocol-rendering identity;
- acquisition-planning readiness update;
- schemas, validators, deterministic tests, documentation, and Repository Contracts integration.

Not permitted:

- payload download;
- graph loading or inference;
- dependency installation;
- acquisition plan or execution plan;
- plan digest or operator approval;
- cache or result-root creation;
- historical-record mutation;
- candidate selection or PatchPilot integration;
- release or deployment.

## Required Repository Additions

Create the conceptual equivalent of:

```text
docs/
├── architecture/
│   ├── patchpilot-rendering-protocol.md
│   ├── fixed-render-clock.md
│   └── smollm3-reasoning-and-padding-boundary.md
├── governance/
│   └── candidate-rendering-protocol-overrides.md
├── provenance/
│   └── track12c-rendering-protocol-review.md
├── operations/
│   └── future-template-bound-acquisition-prerequisites.md
├── specs/
│   └── intelligence-track-12c.md
└── execution-records/
    └── intelligence-track-12c.md

schemas/
├── rendering-protocol-override.schema.json
├── fixed-render-clock.schema.json
├── reasoning-mode-policy.schema.json
├── bounded-renderer-contract.schema.json
├── batch-one-padding-policy.schema.json
├── protocol-rendering-identity.schema.json
└── rendering-protocol-readiness.schema.json

candidates/
├── discovery/
│   ├── rendering-protocol-override.json
│   ├── fixed-render-clock.json
│   ├── reasoning-mode-policy.json
│   ├── bounded-renderer-contract.json
│   ├── batch-one-padding-policy.json
│   └── protocol-rendering-identity.json
└── authorization/
    └── rendering-protocol-readiness.json

src/patchpilot_intelligence_evals/
├── rendering_protocol_override.py
├── fixed_render_clock.py
├── reasoning_mode_policy.py
├── bounded_renderer_contract.py
├── batch_one_padding_policy.py
├── protocol_rendering_identity.py
└── rendering_protocol_readiness.py

tests/
├── test_rendering_protocol_override.py
├── test_fixed_render_clock.py
├── test_reasoning_mode_policy.py
├── test_bounded_renderer_contract.py
├── test_batch_one_padding_policy.py
├── test_protocol_rendering_identity.py
└── test_rendering_protocol_readiness.py
```

Exact names may differ only to follow repository conventions. Do not create empty placeholders.

## Required Structured Records

Create closed schemas and records for:

1. rendering-protocol override;
2. fixed rendering clock;
3. reasoning-mode policy;
4. bounded-renderer contract;
5. batch-size-1 padding policy;
6. protocol-rendering identity;
7. rendering-protocol readiness.

Every schema must:

- have a stable ID and version;
- use `additionalProperties: false`;
- identify the exact candidate and revision;
- distinguish publisher evidence from PatchPilot policy;
- bind exact template bytes and digest;
- bind clock and mode policy;
- bind renderer and fixture identities;
- retain unresolved general padding authority;
- prohibit claims of tokenization proof;
- prohibit acquisition instructions, plan digests, approvals, payload paths, secrets, and host identity;
- preserve all frozen authority fields.

## Ordered Execution Plan

### Task 1: Verify the Track 12B baseline

Confirm synchronized Git state, review digest, templates, fixtures, clock, token findings, and frozen authority. Record evidence in the execution record.

### Task 2: Define the PatchPilot rendering-protocol override

Represent the complete proposal as a candidate-specific but explicitly PatchPilot-controlled policy. Validate candidate neutrality of the safety portions.

### Task 3: Decide canonical template and precedence

Decide whether standalone pinned bytes and standalone-first precedence are adopted. Do not claim publisher intent. Test no-normalization and identity closure.

### Task 4: Decide clock and reasoning mode

Decide whether to adopt the fixed UTC/C clock and `/no_think`. Verify fail-closed format and mode behavior.

### Task 5: Seal renderer and padding contracts

Bind renderer implementation/version, undefined behavior, approved constructs, and no-host-state controls. Define batch-size-1 no-padding behavior while preserving unresolved general pad authority.

### Task 6: Create protocol identity and readiness decision

Generate the canonical protocol digest and apply the adoption rule. Update readiness only in principle.

### Task 7: Verification and independent review

Run frozen sync, Ruff, mypy, complete pytest, Track 12C validators, all merged validators, policy checks, prohibited-artifact scan, documentation checks, and Git checks. Assign a fresh independent verifier.

### Task 8: Principal Architect handoff

Complete the execution record with evidence, deviations, files changed, verification, independent review, final authority state, proposed commit, and PR summary. Stop before commit.

## Stop Conditions

Stop if:

1. Authority commit parent differs from `origin/main`.
2. Track 12B is not merged or its evidence differs.
3. A historical record would need mutation.
4. The proposal requires payload download, tokenizer download, graph loading, inference, or a new dependency.
5. Exact template bytes or fixture outputs cannot be reproduced.
6. The clock cannot fail closed.
7. `/no_think` cannot be bound without rewriting template bytes.
8. Renderer identity or no-host-state guarantees cannot be sealed.
9. Batch-size-1 planning requires inventing a pad mapping.
10. Protocol digest cannot be reproduced deterministically.
11. Acquisition readiness would require claiming token-level or runtime verification.
12. Work exceeds one PR-sized branch.

## Verification

Pass requires:

- `uv sync --frozen`;
- `uv run ruff format --check .`;
- `uv run ruff check .`;
- `uv run mypy src tests`;
- `uv run pytest`;
- Track 12B implementation-review validation;
- every Track 12C schema and record validator;
- exact template and fixture digest tests;
- no-normalization tests;
- fixed-clock and format-allowlist tests;
- host-clock, timezone, and locale denial tests;
- `/no_think` enforcement tests;
- `/think` and unfixed-mode rejection tests;
- bounded-renderer identity and undefined-behavior tests;
- supported-construct and prohibited-capability tests;
- batch-size-1 no-padding tests;
- general-padding non-authorization tests;
- protocol-digest reproducibility tests;
- readiness and frozen-authority tests;
- every merged Track validator;
- corpus, baseline, fixture, comparison, and calibration validation;
- workflow-policy and dependency-architecture-policy validation;
- documentation and relative-link checks;
- prohibited-artifact scan;
- `git diff --check`;
- `git status --short --branch`.

Also confirm:

- no payload or tokenizer was downloaded;
- no graph/model session/Run occurred;
- no dependency or lockfile changed;
- no plan, approval, cache, quarantine root, verified root, or result root exists;
- no historical artifact changed;
- no candidate selection or production authority was introduced.

## Handoff Requirements

Return:

1. Outcome and final verdict
2. Base commit, branch, and authority-commit evidence
3. Track 12B baseline
4. Adopted or withheld canonical template
5. Precedence rule
6. Clock decision
7. Reasoning-mode decision
8. Renderer contract
9. Jinja subset and undefined behavior
10. EOS/BOS/padding policy
11. Fixture and rendered-output identities
12. Protocol identity and digest
13. Acquisition-planning readiness
14. Files changed
15. Deviations
16. Verification results
17. Independent-verifier findings
18. Dependency and artifact impact
19. Frozen authority state
20. Proposed outcome commit and PR summary
21. Exact next recommendation

Final verdict must be exactly one of:

- `PATCHPILOT RENDERING PROTOCOL ADOPTED`
- `PUBLISHER EVIDENCE REQUIRED`
- `PROTOCOL OVERRIDE WITHHELD`
- `CANDIDATE ARTIFACT INELIGIBLE`
- `BLOCKED BY UNRESOLVED AUTHORITY`

End with exactly one:

`INTELLIGENCE TRACK 12C READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12C BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
