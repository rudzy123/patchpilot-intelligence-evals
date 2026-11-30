Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.

# Intelligence Track 11: Candidate Rejection Disposition Review

## Identity

- **Repository:** `patchpilot-intelligence-evals`

- **Session ID:** Intelligence Track 11

- **Mission:** Review the completed Track 10A diagnostic evidence, determine whether the established systematic response-schema failure satisfies the committed candidate-rejection authority, formally close the candidate lifecycle, define external-artifact retention or cleanup, and preserve the validated evaluation architecture for future candidate work.

- **Base commit:** The parent of the specification-only commit introducing this file. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.

- **Expected repository state:** Track 10A merged; six diagnostic runs completed and sealed; six qualifying candidate-output schema failures across all six corpus categories; zero schema-valid responses; systematic-schema-failure threshold met; Track 11 readiness `ready-for-disposition-review`; rejection eligible for review but not yet authorized; candidate selection `no-selection`; calibration `not-approved`; comparison winner null; `productionReady` false.

- **Branch:** `docs/intelligence-track-11-candidate-rejection`

- **Change type:** Review-only candidate disposition, mandatory-criterion analysis, candidate lifecycle closure, artifact-retention decision, reusable-infrastructure inventory, future-candidate roadmap, closed schemas, deterministic validators, tests, documentation, and Repository Contracts integration. No acquisition, execution, plan creation, artifact mutation, candidate selection, integration, release, or deployment.

- **Commit policy:** One Conventional Commit after Principal Architect review.

- **Recommended commit:** `docs(evals): reject schema-incompatible candidate`

- **Automatic Git actions:** Cursor must not commit, push, create a pull request, merge, alter Git history, change GitHub settings, acquire or delete artifacts, create an execution plan, create a plan digest, create a result root, call ONNX Runtime `Run`, publish, release, or deploy.

## Architectural Outcome

Track 11 must answer:

> Does the completed Track 10A diagnostic establish a mandatory candidate failure sufficient to reject `LiquidAI/LFM2.5-1.2B-Instruct` from the current PatchPilot Finding Explanation Assistant evaluation program?

Track 11 must determine:

1. Whether the Track 10A diagnostic plan and threshold were authorized before execution.

2. Whether all six planned diagnostic runs completed and sealed.

3. Whether all six failures retain `candidate-output` authority.

4. Whether all six committed corpus categories were represented.

5. Whether any adapter, protocol, evaluator, truncation, output-limit, infrastructure, or security explanation remains.

6. Whether the systematic response-schema failure violates a mandatory explanation-suitability criterion.

7. Whether the candidate must be rejected.

8. Whether the candidate may receive a weighted score.

9. Whether the qualifying-candidate count remains zero.

10. Whether additional execution of this candidate is justified.

11. Whether the verified runtime and candidate payloads should be retained, archived, or cleaned up.

12. Which evaluation components should remain reusable.

13. Whether future candidate discovery is justified.

14. Whether calibration remains `not-approved`.

15. Whether comparison winner remains null.

16. Whether `productionReady` remains false.

Track 11 must end with exactly one disposition:

1. `candidate-rejected`;

2. `candidate-rejection-withheld`;

3. `further-evidence-required`;

4. `evaluation-program-closed-no-selection`;

5. `blocked-by-unresolved-authority`.

Track 11 must not operationally execute any disposition that requires external-artifact deletion. It may authorize a future explicit cleanup Session in principle.

## Governing Authority

Before analysis or editing, Cursor must reread:

- every repository `AGENTS.md`;

- `README.md`;

- `SECURITY.md`;

- `CONTRIBUTING.md`;

- `NOTICE`;

- `LICENSE`;

- `.gitignore`;

- `pyproject.toml`;

- `uv.lock`;

- every protected workflow;

- Repository Hardening 1 governance;

- every current architecture, provenance, operations, authorization, defect, closeout, readiness, disposition, and implementation-review document;

- every current JSON Schema;

- candidate protocol and subprocess contracts;

- immutable result-storage contract;

- response-schema authority;

- comparison and calibration contracts;

- current corpus, metrics, and promotion gates;

- Track 4 candidate eligibility, mandatory criteria, scoring, and selection authority;

- Track 5 artifact-cache and verification authority;

- Track 6A hardened execution profile;

- Track 6B corrected ONNX adapter;

- Track 7 candidate discovery, finalist, suitability, selection, and Track 8 authorization records;

- Track 7A storage and atomic-promotion records;

- Track 7B memory and suitability records;

- Track 8A acquisition, artifact identities, load proof, and closeout;

- Track 8B, Track 8B-R1, and Track 8B-R2 evidence and reviews;

- Track 9 evidence review and continuation authorization;

- Track 9A stopped continuation and attributed response;

- Track 10 candidate-disposition review and six-run authorization;

- Track 10A plan, six diagnostic runs, summary, closeout, readiness, observed-execution correction, and implementation review;

- current CLI commands and tests;

- Intelligence Track 2 through Track 10A specifications;

- synchronized protected-CI evidence from `main`.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

Do not perform new public candidate, runtime, or model research.

## Authoritative Evidence Baseline

Track 11 must preserve these facts unless a committed inconsistency is discovered.

### Candidate identity

- Candidate: `LiquidAI/LFM2.5-1.2B-Instruct`

- Source revision:

  `b9d816ab510f9a28dca37cb182e9da8b0226e13c`

- ONNX revision:

  `10f72e70abf67ac0fd7ebf15bc5854726891d864`

- Precision: FP32

- Runtime: ONNX Runtime `v1.31.1`

- Candidate and runtime remain externally verified

- Candidate selection remains `no-selection`

### Storage and memory evidence

- Same-filesystem atomic storage model passed

- 4,096-token cold peak: `7,284,371,456` bytes

- 4,096-token warm peak: `8,511,131,648` bytes

- 8,192-token cold peak: `9,816,231,936` bytes

- 8,192-token warm peak: `12,271,669,248` bytes

- Resident ceiling: `12,884,901,888` bytes

- Minimum headroom: `613,232,640` bytes

- Memory conclusion: `within-ceiling-with-limited-headroom`

- One candidate process at a time remains mandatory

- Larger context and concurrent execution remain unauthorized

These are valid positive technical findings and must remain historical evidence after rejection.

### Track 10A diagnostic authority

- Track 10A plan digest:

  `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75`

- Plan was approved before execution

- Diagnostic case selection used:

  `minimum-case-id-within-committed-category`

- Six categories were represented

- One repetition was used per case

- Zero retries were used

- Threshold was fixed before execution

### Systematic-failure threshold

The precommitted threshold required:

- six completed and sealed runs;

- at least four qualifying candidate-output schema failures;

- failures spanning at least three categories;

- complete candidate-output attribution for every counted failure;

- no blocking adapter, protocol, evaluator, truncation, output-limit, infrastructure, or security explanation.

### Track 10A observed result

- Completed sealed runs: `6`

- Missing runs: `0`

- Unsealed runs: `0`

- Candidate-output schema failures: `6`

- Affected categories: `6`

- Schema-valid responses: `0`

- Unresolved responses: `0`

- Infrastructure failures: `0`

- Threshold met: `true`

- Diagnostic conclusion:

  `systematic-schema-failure-established`

- Response-shape consistency:

  `divergent`

- Observed `runInvoked`: `true`

- Observed `modelSessionCreated`: `true`

- Observed `generationObserved`: `true`

- Observed `realModelExecuted`: `true`

### Attribution quality

Every counted failure had:

- bounded raw output retained;

- UTF-8 passed;

- extraction passed;

- JSON parsing passed;

- intended response schema applied;

- adapter comparison matched;

- adapter inner-field mutation false;

- truncation false;

- output limit within limit;

- failure authority `candidate-output`;

- complete network, isolation, memory, and cleanup evidence;

- no blocking infrastructure or security explanation.

### Security and execution evidence

For all six runs:

- OS-level network denial passed;

- hardened isolation passed;

- process cleanup passed;

- cgroup telemetry was complete;

- OOM events were zero;

- maximum cgroup peak was `5,901,160,448` bytes;

- resident ceiling remained `12,884,901,888` bytes.

### Track 11 readiness

- Readiness outcome:

  `ready-for-disposition-review`

- Rejection eligible for review:

  `true`

- Rejection authorized:

  `false`

- Selection authorized:

  `false`

- Full corpus authorized:

  `false`

- Next step:

  `disposition-review-eligible`

## Historical Plan Authority

The following plans remain consumed and non-reusable:

- Track 8B:

  `8280ec639abd60edad7d49c1129d691822c17be06d7ef15aa2fcb5425bdbf0a2`

- Track 8B-R1:

  `572fc9da2bf5c3d378a56764672617849d317df293fdbc29d85b40e70ae27d2b`

- Track 8B-R2:

  `2133054bea8db11822cc65f6ea9c45f1ba1500f1aef67d314fbccca764155350`

- Track 9A:

  `6c4a9e6c64a3afe3c1cbb36d19985880beb067fdb9b5634752e8c4d1482560f1`

The Track 10A diagnostic plan must also be closed as consumed and non-reusable.

No replacement plan may be issued in Track 11.

## Invariants

### Review-only Session

Track 11 must not:

- create a model session;

- call ONNX Runtime `Run`;

- generate candidate output;

- create an execution or measurement plan;

- create a plan digest;

- create operator approval;

- create a result root;

- acquire or replace artifacts;

- delete or mutate external artifacts;

- modify historical result roots;

- change the response schema, prompt, corpus, decoding, metrics, gates, thresholds, or limits;

- evaluate a new candidate.

Deterministic validation using synthetic records is permitted.

### Deterministic PatchPilot authority

Candidate output and Track 11 disposition remain evaluation authority only.

They must never become authoritative over:

- tenant or organization identity;

- asset identity;

- package identity;

- Product Match Evidence;

- affectedness;

- Finding creation;

- KEV interpretation;

- policy facts;

- P1-P4 priority;

- escalation;

- due dates;

- remediation-queue order;

- review state;

- Finding lifecycle;

- remediation completion;

- PatchPilot audit state.

### Evidence classification

Every material finding must be classified as:

- `candidate-evidence`;

- `measurement-infrastructure-evidence`;

- `security-boundary-evidence`;

- `program-disposition-evidence`;

- `unresolved`;

- `not-applicable`.

The systematic response-schema failure is candidate evidence.

The successful memory measurements are candidate evidence.

The corrected telemetry defects are measurement-infrastructure evidence.

The hardened isolation results are security-boundary evidence.

### Mandatory suitability criterion

Track 11 must identify the committed mandatory criterion violated by the systematic failure.

The expected criterion is equivalent to:

> The candidate must reliably produce the authorized, bounded, schema-compatible Finding Explanation Assistant response contract under the approved prompt, template, adapter, and runtime boundary.

The review must cite the exact committed authority.

Track 11 must not invent a new rejection rule.

### Mandatory-failure decision

Candidate rejection is supported only when all are true:

1. The criterion is mandatory.

2. The criterion applies to the exact candidate and intended first capability.

3. The diagnostic threshold was authorized before execution.

4. The complete diagnostic result satisfies that threshold.

5. Failure authority is candidate-output.

6. All category and attribution requirements were met.

7. No infrastructure or security explanation invalidates the outcome.

8. No unresolved authority conflict remains.

9. The rejection does not rely on an uncalibrated percentage gate alone.

10. The disposition record preserves the exact positive and negative evidence.

### Weighted-score rule

If the candidate fails a mandatory criterion:

- `weightedScore` must remain `null`;

- the candidate must not enter weighted ranking;

- `qualifyingCandidateCount` remains `0`;

- `selectionOutcome` remains `no-selection`.

A positive memory result does not restore eligibility after a mandatory suitability failure.

### Rejection semantics

If rejection is authorized, the disposition must mean:

- rejected from the current Finding Explanation Assistant candidate program;

- rejected for systematic failure of the authorized response schema;

- not selected;

- not eligible for weighted scoring;

- no further execution authorized;

- not production ready.

It must not mean:

- the model is generally defective;

- the model is unsuitable for all use cases;

- the publisher made false claims;

- the license is invalid;

- the model cannot run on the approved hardware;

- the evaluation architecture failed;

- the runtime failed.

### No automatic deprecation of evidence

Rejecting the candidate must preserve:

- provenance records;

- legal and license records;

- immutable artifact identities;

- local digests;

- memory measurements;

- storage findings;

- execution attestations;

- diagnostic records;

- raw-output identities;

- reviews and closeouts.

Historical positive findings remain true even when the candidate is rejected.

### External artifact retention alternatives

Track 11 must evaluate:

#### Alternative A: Retain verified runtime and candidate temporarily

Use when:

- independent verification may be required;

- a cleanup Session has not been specified;

- future forensic review remains possible;

- retention complies with license and policy;

- storage capacity is acceptable.

#### Alternative B: Retain runtime, clean candidate payload

Use when:

- the runtime remains useful for future candidates;

- candidate-specific payload no longer has operational value;

- candidate evidence is durably represented;

- cleanup can preserve required metadata and digests.

#### Alternative C: Clean both runtime and candidate payloads

Use only when:

- no future local verification is required;

- cleanup preserves durable evidence;

- runtime reacquisition is proportionate;

- license and policy permit deletion;

- an explicit later cleanup Session is authorized.

#### Alternative D: Archive verified candidate offline

Use only when:

- an approved offline archive class exists;

- artifact identity and access controls remain verifiable;

- no Git or repository path is involved;

- the archive does not create ungoverned duplication.

Track 11 must select or withhold a retention recommendation. It must not delete files.

### Default retention boundary

Unless committed policy requires earlier cleanup, the expected safe decision is:

- retain the verified runtime;

- retain the verified candidate temporarily;

- prohibit all further execution;

- mark both roots read-only and disposition-frozen;

- authorize a later explicit cleanup Session in principle;

- require cleanup after the Track 11 PR merges and evidence-retention requirements are confirmed.

This is a recommendation, not a predetermined outcome.

### Reusable program infrastructure

Track 11 must classify each component as:

- reusable unchanged;

- reusable with candidate-specific reset;

- reusable after defect correction;

- candidate-specific evidence only;

- obsolete.

Expected reusable components include:

- candidate discovery records and schemas;

- artifact-budget model;

- external cache state machine;

- digest verification;

- verification seals;

- atomic no-replace promotion;

- runtime staging;

- hardened execution;

- dependency closure;

- cgroup telemetry;

- monotonic post-exit sampling;

- raw-output retention;

- extraction and parsing diagnostics;

- failure attribution;

- deterministic case selection;

- immutable result storage;

- Repository Contracts;

- protected CI.

### Future-candidate roadmap

Track 11 must decide whether future candidate discovery is justified.

Permitted roadmap outcomes:

- `future-candidate-discovery-justified`;

- `evaluation-program-paused`;

- `evaluation-program-closed-no-selection`;

- `blocked-by-unresolved-authority`.

A future search must not automatically reopen previously rejected candidates.

A future candidate must begin with current mandatory criteria, including schema-compatibility suitability.

### Candidate lifecycle closure

A rejected candidate lifecycle must include:

- final disposition identity;

- rejection reason;

- mandatory criterion failed;

- evidence references;

- positive findings preserved;

- negative findings preserved;

- weighted score null;

- qualifying status false;

- selection outcome no-selection;

- further execution false;

- cleanup status;

- retention status;

- future reconsideration conditions;

- `productionReady: false`.

### Reconsideration boundary

The rejected candidate may be reconsidered only through a future explicit Session and only if a material change exists, such as:

- a new official model revision;

- a new official ONNX revision;

- a materially changed publisher template;

- an officially documented structured-output capability;

- a changed authorized use case;

- a revised mandatory response contract approved for product reasons independent of this candidate.

Do not reconsider the same immutable candidate merely by changing prompts repeatedly to obtain a passing result.

### Frozen authority

Regardless of Track 11 disposition:

- calibration remains `not-approved`;

- comparison winner remains null;

- `productionReady` remains false;

- no PatchPilot integration is authorized;

- no shadow mode is authorized;

- no release or deployment is authorized.

If rejected:

- `selectionOutcome` remains `no-selection`;

- `weightedScore` remains `null`;

- `qualifyingCandidateCount` remains `0`;

- `furtherExecutionAuthorized` becomes `false`.

## Assumed Repository State

Before editing, Cursor must prove:

- repository root is `patchpilot-intelligence-evals`;

- local `main` equals `origin/main`;

- Track 10A is merged;

- specification-only commit parent equals `origin/main`;

- working tree is clean after the specification commit;

- protected checks pass on synchronized `main`;

- Track 10A plan identity validates;

- Track 10A summary, closeout, readiness, and implementation review validate;

- Track 10A review digest is:

  `da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749`;

- completed sealed runs equal six;

- qualifying candidate-output failures equal six;

- affected categories equal six;

- schema-valid responses equal zero;

- unresolved responses equal zero;

- infrastructure failures equal zero;

- threshold remains met;

- diagnostic conclusion remains systematic-schema-failure-established;

- observed real-model execution remains true;

- Track 11 remains advisory and not yet authorized to reject;

- all historical plans remain consumed;

- no replacement plan exists;

- external evidence remains unchanged;

- no project runtime dependency exists;

- no runtime or model artifact exists in Git;

- candidate selection remains no-selection;

- calibration remains not approved;

- comparison winner remains null;

- `productionReady` remains false;

- no sibling repository is nested in the Git tree.

If any material assumption is false, stop.

## Allowed Change Surface

Permitted:

- `docs/specs/intelligence-track-11.md`;

- candidate-rejection architecture;

- mandatory-criterion analysis;

- final candidate-disposition records;

- candidate lifecycle closure;

- external-artifact retention recommendation;

- reusable-infrastructure inventory;

- future-candidate roadmap;

- closed schemas;

- deterministic validators;

- synthetic decision tests;

- CLI validation commands;

- Repository Contracts updates;

- README, SECURITY, AGENTS, CONTRIBUTING, architecture, provenance, operations, and governance documentation.

Not permitted:

- candidate execution;

- new candidate discovery;

- new measurement or diagnostic plan;

- plan digest;

- operator approval;

- result root;

- artifact deletion or mutation;

- historical-evidence mutation;

- project runtime installation;

- template, prompt, response-schema, corpus, decoding, metric, gate, threshold, or limit changes;

- conversion or quantization;

- candidate selection;

- PatchPilot integration;

- shadow mode;

- GitHub settings changes;

- publication;

- release;

- deployment.

## Required Repository Additions

The repository must include the conceptual equivalent of:

```text

docs/

├── architecture/

│   ├── [candidate-rejection-authority.md](http://candidate-rejection-authority.md)

│   ├── [candidate-lifecycle-closure.md](http://candidate-lifecycle-closure.md)

│   ├── [evaluation-infrastructure-reuse.md](http://evaluation-infrastructure-reuse.md)

│   └── [future-candidate-roadmap.md](http://future-candidate-roadmap.md)

├── operations/

│   ├── [rejected-candidate-retention.md](http://rejected-candidate-retention.md)

│   └── [future-artifact-cleanup-prerequisites.md](http://future-artifact-cleanup-prerequisites.md)

├── provenance/

│   └── [track11-candidate-disposition.md](http://track11-candidate-disposition.md)

└── specs/

	└── [intelligence-track-11.md](http://intelligence-track-11.md)

schemas/

├── mandatory-suitability-failure.schema.json

├── candidate-rejection-disposition.schema.json

├── candidate-lifecycle-closeout.schema.json

├── rejected-artifact-retention.schema.json

├── evaluation-infrastructure-reuse.schema.json

└── future-candidate-roadmap.schema.json

candidates/

└── authorization/

	├── mandatory-suitability-failure.json

	├── candidate-rejection-disposition.json

	├── candidate-lifecycle-closeout.json

	├── rejected-artifact-retention.json

	├── evaluation-infrastructure-reuse.json

	└── future-candidate-roadmap.json

src/patchpilot_intelligence_evals/

├── mandatory_suitability_[failure.py](http://failure.py)

├── candidate_rejection_[disposition.py](http://disposition.py)

├── candidate_lifecycle_[closeout.py](http://closeout.py)

├── rejected_artifact_[retention.py](http://retention.py)

├── evaluation_infrastructure_[reuse.py](http://reuse.py)

└── future_candidate_[roadmap.py](http://roadmap.py)

tests/

├── test_mandatory_suitability_[failure.py](http://failure.py)

├── test_candidate_rejection_[disposition.py](http://disposition.py)

├── test_candidate_lifecycle_[closeout.py](http://closeout.py)

├── test_rejected_artifact_[retention.py](http://retention.py)

├── test_evaluation_infrastructure_[reuse.py](http://reuse.py)

└── test_future_candidate_[roadmap.py](http://roadmap.py)

```

Exact filenames may differ only to follow established repository conventions.

Do not create empty placeholders.

## Required Structured Records

Create closed, versioned schemas and records for:

1. mandatory suitability failure;

2. candidate rejection disposition;

3. candidate lifecycle closeout;

4. rejected-artifact retention;

5. evaluation-infrastructure reuse;

6. future-candidate roadmap.

Every schema must:

- have a stable ID and explicit version;

- use `additionalProperties: false`;

- identify the exact candidate and immutable revisions;

- reference the Track 10A plan, threshold, summary, closeout, readiness, and review identities;

- identify the exact mandatory criterion;

- preserve positive and negative findings;

- distinguish rejection from selection;

- distinguish artifact retention from execution authority;

- distinguish program reuse from candidate reuse;

- prohibit execution instructions;

- prohibit a new plan digest;

- prohibit operator approval;

- prohibit a result root;

- prohibit artifact deletion claims unless deletion is separately observed;

- prohibit absolute external paths;

- prohibit secrets and host identity;

- preserve `calibrationStatus: not-approved`;

- preserve `comparisonWinner: null`;

- preserve `productionReady: false`;

- support every permitted Track 11 disposition.

## Evidence Decision Rules

### Mandatory suitability failure

The mandatory-failure record must validate:

- exact candidate identity;

- exact authorized use case;

- exact response-schema requirement;

- exact Track 10A threshold;

- exact observed counts;

- exact category coverage;

- candidate-output authority;

- absence of competing infrastructure or security explanation;

- systematic conclusion;

- applicability to candidate eligibility.

### Candidate rejection

The candidate may be rejected only when:

```text

mandatoryCriterion == true

AND criterionApplicable == true

AND thresholdPrecommitted == true

AND thresholdMet == true

AND completedRuns == 6

AND qualifyingCandidateOutputFailures == 6

AND affectedCategories == 6

AND schemaValidResponses == 0

AND unresolvedResponses == 0

AND infrastructureFailures == 0

AND authorityConflict == false

```

### Candidate lifecycle

If rejected, record:

```text

candidateDisposition:

  rejected

rejectionReason:

  systematic-response-schema-failure

qualifyingCandidate:

  false

weightedScore:

  null

qualifyingCandidateCount:

  0

selectionOutcome:

  no-selection

furtherExecutionAuthorized:

  false

productionReady:

  false

```

### Artifact retention

A retention recommendation must record:

- runtime retention status;

- candidate retention status;

- raw-output retention status;

- external evidence retention status;

- execution eligibility;

- cleanup eligibility;

- cleanup authorization status;

- license constraints;

- storage cost;

- minimum retention purpose;

- future verification need.

Track 11 must not claim external deletion occurred.

### Infrastructure reuse

The reuse record must identify:

- candidate-agnostic components;

- candidate-specific components;

- reset requirements;

- required schema or template changes for future candidates;

- regression-test requirements;

- prohibited carryover state;

- historical-evidence preservation.

### Future candidate roadmap

If future discovery is justified, the roadmap must require:

1. a new Candidate Discovery Session;

2. no automatic reopening of rejected immutable candidates;

3. current mandatory provenance, license, tokenizer, artifact, storage, hardware, runtime, and suitability criteria;

4. schema compatibility as an explicit pre-acquisition evidence requirement where possible;

5. controlled acquisition only after Principal Architect review;

6. reuse of the validated infrastructure;

7. no production integration until a candidate passes complete evaluation and a later disposition review.

## Multi-Agent Execution Model

Cursor Plan is the parent Track 11 disposition orchestrator.

Use Grok 4.7 Extra High for:

- evidence authority;

- mandatory-criterion interpretation;

- rejection authority;

- candidate lifecycle closure;

- artifact retention;

- infrastructure reuse;

- future-candidate roadmap;

- conflict resolution;

- independent verification.

Delegate read-only analysis and controlled implementation to:

### Agent 1: Mandatory-failure specialist

Owns explanation-suitability authority, response-schema requirement, Track 10A threshold, candidate attribution, and rejection eligibility.

### Agent 2: Candidate-disposition specialist

Owns rejection semantics, null weighted score, qualifying status, selection outcome, further-execution authority, and lifecycle closeout.

### Agent 3: Evidence-preservation specialist

Owns positive and negative evidence preservation, immutable identities, historical authority, and external-result retention requirements.

### Agent 4: Artifact-retention specialist

Owns runtime and candidate retention alternatives, licensing implications, storage burden, cleanup prerequisites, and future verification needs.

### Agent 5: Infrastructure-reuse specialist

Owns reusable components, candidate-specific reset requirements, regression tests, and prohibited state carryover.

### Agent 6: Future-roadmap specialist

Owns future discovery justification, program pause or closure, next-Session boundaries, and long-term evaluation authority.

### Agent 7: Independent verifier

Runs after implementation.

Must not own mandatory-failure analysis, disposition, evidence preservation, retention, infrastructure reuse, or roadmap.

### Coordination Rules

The parent must:

- perform no candidate execution;

- use committed evidence only;

- require exact identities;

- distinguish rejection from general model criticism;

- preserve positive evidence;

- avoid deleting external artifacts;

- assign exclusive file ownership;

- integrate centrally;

- commission a fresh independent verifier.

Every specialist must return:

- finding;

- exact supporting authority;

- evidence class;

- supported conclusion;

- unsupported conclusion;

- residual uncertainty;

- recommendation;

- owned files;

- tests required.

## Ordered Execution Plan

### Task 1: Verify the Post-Track-10A Baseline

#### Allowed files or subsystem

Read-only Git state, Track 7 through Track 10A records, external-evidence identities, workflows, tests, architecture, provenance, and authorization.

#### Required behavior

Confirm every assumed-state item.

Record:

- synchronized `main`;

- Track 10A plan and review identities;

- threshold and observed counts;

- exact positive and negative evidence;

- artifact retention state;

- file ownership for Tasks 2 through 8.

#### Tests

Run existing validators and digest checks only.

#### Done condition

The baseline is proven and no execution or external mutation occurred.

### Task 2: Establish the Mandatory Suitability Failure

#### Allowed files or subsystem

Mandatory-failure schema and record, authority analysis, validator, documentation, and tests.

#### Required behavior

Identify the exact mandatory explanation-suitability criterion.

Map the Track 10A evidence to that criterion.

Determine whether the criterion is failed.

Do not rely only on an uncalibrated percentage gate.

#### Tests

Cover:

- valid mandatory failure;

- threshold not met;

- unresolved attribution;

- infrastructure explanation;

- incomplete category coverage;

- nonmandatory criterion;

- authority conflict.

#### Done condition

The mandatory-failure decision is explicit and reproducible.

### Task 3: Record the Candidate Rejection Disposition

#### Allowed files or subsystem

Disposition schema and record, decision module, CLI validator, documentation, and tests.

#### Required behavior

If supported, record formal rejection.

Preserve:

- `weightedScore: null`;

- `qualifyingCandidate: false`;

- `qualifyingCandidateCount: 0`;

- `selectionOutcome: no-selection`;

- `furtherExecutionAuthorized: false`;

- `calibrationStatus: not-approved`;

- `comparisonWinner: null`;

- `productionReady: false`.

#### Tests

Validate rejection, withholding, unresolved-authority, and contradictory-state cases.

#### Done condition

The candidate disposition is durable.

### Task 4: Close the Candidate Lifecycle

#### Allowed files or subsystem

Lifecycle-closeout schema and record, provenance, documentation, validation module, and tests.

#### Required behavior

Record:

- candidate identity;

- lifecycle phases completed;

- positive findings;

- negative findings;

- final disposition;

- execution status;

- selection status;

- score status;

- reconsideration rules;

- retention status;

- cleanup status;

- remaining authority.

#### Tests

Validate completeness, immutable evidence references, and reconsideration boundaries.

#### Done condition

The candidate lifecycle is closed without losing evidence.

### Task 5: Decide Artifact Retention and Cleanup Authority

#### Allowed files or subsystem

Retention schema and record, storage analysis, licensing constraints, cleanup prerequisites, documentation, and tests.

#### Required behavior

Evaluate all retention alternatives.

Select or withhold a recommendation.

Do not delete or mutate external files.

If cleanup is recommended, require a later explicit cleanup Session with:

- root validation;

- identity verification;

- retention-period confirmation;

- referenced-evidence protection;

- rejection-metadata preservation;

- reclaimed-byte accounting;

- operator approval.

#### Tests

Validate retention, cleanup-in-principle, cleanup withholding, license constraints, and no-deletion claims.

#### Done condition

External-artifact disposition is explicit without performing deletion.

### Task 6: Inventory Reusable Evaluation Infrastructure

#### Allowed files or subsystem

Infrastructure-reuse schema and record, architecture documentation, validators, and tests.

#### Required behavior

Classify every major component.

Identify:

- reusable unchanged;

- reusable after candidate reset;

- candidate-specific;

- evidence-only;

- obsolete.

Define reset requirements before another candidate.

#### Tests

Validate completeness, prohibited carryover, and candidate separation.

#### Done condition

The program’s reusable foundation is explicit.

### Task 7: Decide the Future-Candidate Roadmap

#### Allowed files or subsystem

Future-roadmap schema and record, proportionality analysis, documentation, and tests.

#### Required behavior

Choose exactly one:

- future-candidate-discovery-justified;

- evaluation-program-paused;

- evaluation-program-closed-no-selection;

- blocked-by-unresolved-authority.

If future discovery is justified, define the next Session only in principle.

Do not create a discovery plan or name a new candidate.

#### Tests

Validate every roadmap outcome and contradictory authority.

#### Done condition

The post-rejection roadmap is durable.

### Task 8: Documentation, Repository Contracts, and Independent Verification

#### Allowed files or subsystem

README, SECURITY, AGENTS, CONTRIBUTING, architecture, provenance, operations, workflows, tests, and complete diff.

#### Required behavior

Document:

- mandatory failure;

- rejection;

- lifecycle closure;

- positive evidence;

- artifact retention;

- infrastructure reuse;

- future roadmap;

- frozen authority.

Update Repository Contracts.

CI remains artifact-free and inference-free.

A fresh independent verifier must confirm:

- exact Track 10A counts;

- candidate-output authority;

- mandatory-criterion applicability;

- rejection logic;

- positive-evidence preservation;

- no automatic deletion;

- no operational future plan;

- no authority broadening;

- no project file changed during verification.

#### Tests

Run every command in Verification.

#### Done condition

Track 11 is ready for Principal Architect review.

## Out of Scope

Track 11 must not:

- execute the candidate;

- create an execution, diagnostic, or discovery plan;

- create a plan digest;

- create operator approval;

- create a result root;

- acquire, move, archive, or delete artifacts;

- modify historical evidence;

- modify prompt, schema, corpus, decoding, metrics, gates, thresholds, or limits;

- install dependencies;

- convert or quantize;

- select a candidate;

- name a new candidate;

- integrate with PatchPilot;

- authorize shadow mode;

- change GitHub settings;

- publish, release, or deploy.

## Stop Conditions

Stop and report if:

1. Specification parent differs from `origin/main`.

2. Working tree contains unrelated changes.

3. Track 10A is not merged.

4. Track 10A threshold or observed counts differ.

5. Any qualifying failure loses candidate-output authority.

6. A category is missing unexpectedly.

7. Track 10A external evidence changed.

8. Rejection requires a new criterion.

9. Rejection depends only on an uncalibrated percentage gate.

10. Positive memory or execution evidence would be discarded.

11. Artifact disposition requires immediate deletion.

12. Future roadmap requires naming or acquiring a candidate.

13. Analysis requires candidate execution.

14. A sibling repository must be inspected.

15. Work cannot fit in one pull-request-sized branch.

## Verification

Pass requires:

- `uv sync --frozen`;

- `uv run ruff format --check .`;

- `uv run ruff check .`;

- `uv run mypy src tests`;

- `uv run pytest`;

- corpus validation;

- baseline evaluation;

- every merged Track validator;

- fixture, comparison, and calibration validation;

- workflow-policy validation;

- dependency-architecture-policy validation;

- every Track 11 schema validation;

- every Track 11 record validation;

- mandatory-criterion tests;

- threshold and count tests;

- candidate-attribution tests;

- rejection-authority tests;

- weighted-score-null tests;

- qualifying-count tests;

- lifecycle-closeout tests;

- positive-evidence-preservation tests;

- reconsideration-boundary tests;

- artifact-retention tests;

- cleanup-authorization tests;

- no-deletion-claim tests;

- infrastructure-reuse completeness tests;

- prohibited-carryover tests;

- future-roadmap tests;

- contradictory-authority tests;

- no-execution tests;

- no-operational-plan tests;

- documentation and relative-link checks;

- prohibited-artifact scan;

- dependency and lockfile check;

- `git diff --check`;

- `git status --short --branch`.

Also confirm:

- no candidate execution occurred;

- no plan or plan digest was created;

- no operator approval was created;

- no result root was created;

- no artifact was acquired, moved, archived, deleted, or changed;

- no project runtime dependency was added;

- no conversion or quantization occurred;

- no new candidate was named;

- no PatchPilot integration occurred;

- calibration remains `not-approved`;

- comparison winner remains null;

- `productionReady` remains false;

- no publication, release, or deployment occurred.

## Handoff Requirements

Return:

1. Outcome

2. Base commit, branch, and working-tree state

3. Multi-agent execution summary

4. Post-Track-10A baseline

5. Exact Track 10A threshold

6. Exact observed counts

7. Candidate-output attribution

8. Mandatory suitability criterion

9. Criterion applicability

10. Mandatory-failure decision

11. Candidate disposition

12. Rejection reason

13. Weighted-score outcome

14. Qualifying-candidate outcome

15. Selection outcome

16. Further-execution authority

17. Positive evidence preserved

18. Negative evidence preserved

19. Candidate lifecycle closeout

20. Reconsideration boundary

21. Retention alternatives

22. Selected retention recommendation

23. Cleanup authority or withholding

24. Reusable infrastructure

25. Candidate-specific reset requirements

26. Future-candidate roadmap

27. Files changed

28. Dependency and lockfile impact

29. Every verification command and result

30. CI changes

31. Independent verification

32. Scope compliance

33. Residual risks

34. Exact next recommendation

35. Proposed Conventional Commit

36. Proposed PR title and summary

37. Required post-merge steps

Final verdict must be exactly one of:

- `CANDIDATE REJECTED`

- `CANDIDATE REJECTION WITHHELD`

- `FURTHER EVIDENCE REQUIRED`

- `EVALUATION PROGRAM CLOSED WITH NO SELECTION`

- `BLOCKED BY UNRESOLVED AUTHORITY`

Explicitly confirm:

- no candidate execution occurred;

- no new plan or plan digest was created;

- no operator approval or result root was created;

- no artifact was acquired, moved, archived, deleted, or changed;

- no project runtime installation occurred;

- no conversion or quantization occurred;

- no candidate selection occurred;

- no new candidate was named;

- no PatchPilot integration occurred;

- no automatic Git action occurred;

- no GitHub setting changed;

- no package was published;

- no release or deployment occurred;

- calibration remains `not-approved`;

- comparison winner remains null;

- `productionReady` remains false.

End with exactly one:

`INTELLIGENCE TRACK 11 READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 11 BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`