Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.

# Intelligence Track 11A: Prospective Candidate Governance Clarification

## Identity

- **Repository:** `patchpilot-intelligence-evals`

- **Session ID:** Intelligence Track 11A

- **Mission:** Prospectively define reliable compatibility with the authorized Finding Explanation Assistant response contract as a mandatory suitability criterion for future candidates, establish pre-acquisition and post-execution evidence requirements, preserve historical non-retroactivity, and define the governance prerequisites for future candidate discovery.

- **Base commit:** The parent of the specification-only commit introducing this file. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.

- **Expected repository state:** Track 11 merged; current candidate lifecycle closed; candidate rejection withheld; candidate nonqualifying, unscored, unselected, and closed to further execution; systematic schema failure preserved; future candidate discovery justified in principle; verified runtime and candidate retained temporarily with no execution eligibility; cleanup not authorized; calibration `not-approved`; comparison winner null; `productionReady` false.

- **Branch:** `docs/intelligence-track-11a-governance-clarification`

- **Change type:** Review-only prospective governance clarification, mandatory suitability criterion, evidence authority, six-category screening contract, non-retroactivity controls, future-discovery prerequisites, closed schemas, deterministic validators, tests, documentation, and Repository Contracts integration. No execution, acquisition, cleanup, candidate discovery, artifact mutation, selection, integration, release, or deployment.

- **Commit policy:** One Conventional Commit after Principal Architect review.

- **Recommended commit:** `docs(evals): require future response-contract compatibility`

- **Automatic Git actions:** Cursor must not commit, push, create a pull request, merge, alter Git history, change GitHub settings, name or acquire a candidate, create an execution or discovery plan, create a plan digest, create operator approval, create a result root, delete or move artifacts, publish, release, or deploy.

## Architectural Outcome

Track 11A must answer:

> What prospective response-contract compatibility requirements must every future candidate satisfy before becoming eligible for weighted scoring, candidate selection, or further evaluation?

Track 11A must determine:

1. Whether response-contract compatibility becomes a mandatory suitability criterion for future candidates.

2. The exact criterion language.

3. Whether the criterion applies before acquisition, after execution, or both.

4. What official evidence is sufficient before acquisition.

5. What empirical evidence is required after execution.

6. The minimum empirical screening size.

7. The deterministic case-selection rule.

8. The repetition requirement.

9. The pass, fail, unresolved, and infrastructure-blocked outcomes.

10. Whether one candidate-output schema failure is disqualifying.

11. How adapter, protocol, evaluator, truncation, output-limit, infrastructure, and security failures differ from candidate failures.

12. Whether prompt or schema changes constitute a changed evaluation protocol.

13. Whether a future candidate may be repaired and reevaluated.

14. How the criterion affects weighted scoring and candidate selection.

15. Whether historical candidates are grandfathered.

16. What governance must be satisfied before future Candidate Discovery begins.

Track 11A must end with exactly one governance disposition:

- `response-contract-compatibility-adopted-as-mandatory`;

- `response-contract-compatibility-remains-nonmandatory`;

- `further-governance-evidence-required`;

- `evaluation-program-paused`;

- `blocked-by-unresolved-authority`.

The expected disposition is prospective adoption, but the decision must follow committed authority and internally consistent rules.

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

- Track 4 eligibility, mandatory criteria, scoring, and selection authority;

- Track 5 artifact-cache and verification authority;

- Track 6A hardened execution profile;

- Track 6B corrected ONNX adapter;

- Track 7 through Track 10A candidate evidence;

- Track 11 authority analysis, lifecycle closeout, retention decision, infrastructure reuse, future roadmap, and implementation review;

- Intelligence Track 2 through Track 11 specifications;

- current CLI commands and tests;

- synchronized protected-CI evidence from `main`.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

Do not perform candidate, model, or runtime research.

## Historical Authority Baseline

Track 11A must preserve these historical facts.

### Current candidate

- Candidate: `LiquidAI/LFM2.5-1.2B-Instruct`

- Candidate disposition: `candidate-rejection-withheld`

- Candidate rejected: false

- Qualifying candidate: false

- Weighted score: null

- Qualifying candidate count: zero

- Selection outcome: `no-selection`

- Further execution authorized: false

- Calibration: `not-approved`

- Comparison winner: null

- Production readiness: false

### Systematic negative evidence

- Six completed and sealed diagnostic runs

- Six qualifying candidate-output schema failures

- Six affected corpus categories

- Zero schema-valid responses

- Zero unresolved responses

- Zero infrastructure failures

- Systematic schema failure established

### Track 11 authority result

- Criterion applicable: true

- Mandatory criterion: false

- Mandatory failure: false

- Candidate rejection supported: false

- Rejection withheld because schema compatibility was absent from the committed mandatory list

- Evaluation episode closed

- Future candidate discovery justified in principle

### Artifact state

- Runtime and candidate retained temporarily

- Verified roots read-only and disposition-frozen

- Execution eligibility false

- Cleanup authorization not authorized

- Deletion not performed

- Archive operation not performed

Track 11A must not alter any of these historical facts.

## Invariants

### Prospective-only governance

Any new response-contract criterion applies only to candidates whose discovery or reconsideration Session begins after Track 11A is merged.

The criterion must not:

- retroactively reject the current candidate;

- change Track 11’s withheld-rejection disposition;

- alter historical scores, eligibility, or selection records;

- reinterpret historical candidate evidence;

- reopen the current candidate;

- authorize further execution of the current candidate.

### Candidate-neutral rulemaking

The new rule must be written independently of:

- the current candidate’s name;

- the current candidate’s malformed fields;

- the current candidate’s six-run outcome;

- a desired rejection result;

- a preferred future model.

Track 11A may use historical evidence to justify the need for governance clarification, but the rule itself must apply uniformly to every future candidate.

### Deterministic PatchPilot authority

Candidate output remains non-authoritative assistance.

No future candidate output may become authoritative over:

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

### Mandatory criterion language

If adopted, the criterion must be equivalent to:

> A future Finding Explanation Assistant candidate must reliably produce the exact authorized, bounded, schema-compatible response contract under the approved prompt, publisher template, adapter, runtime, artifact, isolation, and resource boundary. A candidate-attributed failure to produce that contract during the mandatory empirical screen is a mandatory suitability failure.

The criterion must distinguish machine-contract validity from semantic quality.

### Pre-acquisition evidence

Before candidate acquisition, one of these must be recorded:

- official evidence supports structured output or schema-constrained instruction following;

- official evidence supports the required output mechanism in principle;

- no official evidence exists, and the limitation is explicitly deferred to the mandatory empirical screen;

- official limitations make the requirement unsupported.

Absence of official evidence may remain `requires-empirical-screening`. It must not be represented as a pass.

Official evidence alone must not establish observed schema compatibility.

### Pre-acquisition outcomes

Permitted outcomes:

- `supported-in-principle`;

- `requires-empirical-screening`;

- `unsupported`;

- `blocked-by-conflicting-authority`.

A candidate classified `unsupported` for the required mechanism is acquisition-ineligible unless a Principal Architect review explicitly approves a narrower evidence-only exception.

### Mandatory empirical screen

Every future acquired candidate must complete a screen before:

- weighted scoring;

- complete corpus evaluation;

- comparison;

- calibration;

- selection;

- shadow-mode consideration;

- product integration.

The minimum screen must use:

- all six committed corpus categories;

- one deterministic case from each category;

- `minimum-case-id-within-committed-category`;

- one repetition per selected case;

- six serial runs;

- zero retries;

- unchanged verified artifacts within the screen;

- approved prompt and response schema;

- approved publisher template;

- approved adapter and runtime;

- approved hardened execution;

- bounded immutable raw-output retention;

- extraction, parsing, schema, truncation, output-limit, evidence-ID, and failure-authority diagnostics.

### Mandatory pass rule

A future candidate passes only when:

```text

completedSealedRuns == 6

AND schemaValidResponses == 6

AND candidateOutputSchemaFailures == 0

AND unresolvedAttributionResponses == 0

AND blockingInfrastructureFailures == 0

AND securityBoundaryFailures == 0

AND every run:

	rawOutputRetained == true

	AND extractionAuthorityEstablished == true

	AND jsonParseAuthorityEstablished == true

	AND intendedResponseSchemaApplied == true

	AND adapterInnerFieldMutation == false

	AND truncated == false

	AND outputLimitExceeded == false

```

The pass threshold is six of six.

### Mandatory failure rule

A future candidate fails the criterion when:

- at least one completed run has a schema-invalid response;

- response failure authority is `candidate-output`;

- raw output and complete attribution evidence are retained;

- the intended response schema was applied;

- no adapter, protocol, evaluator, truncation, output-limit, infrastructure, or security explanation applies.

One qualifying candidate-output schema failure is disqualifying.

### Unresolved and infrastructure outcomes

A future candidate must not pass or fail the criterion when:

- attribution is unresolved;

- raw output is unavailable;

- extraction authority is unresolved;

- intended schema identity is uncertain;

- adapter mutation is possible;

- telemetry is incomplete;

- a blocking infrastructure failure occurs;

- security isolation fails;

- a launch cannot be sealed.

Use:

- `screen-unresolved`;

- `screen-incomplete`;

- `screen-blocked-by-infrastructure`;

- `screen-blocked-by-security`.

These outcomes require review before rerun or termination.

### Failure-authority separation

Each failure must be exactly one of:

- `candidate-output`;

- `adapter`;

- `protocol`;

- `evaluator`;

- `measurement-infrastructure`;

- `security-boundary`;

- `unresolved`.

Only `candidate-output` may establish mandatory candidate failure.

### Prompt and protocol changes

The governance record must distinguish:

- editorial clarification that preserves protocol identity;

- material prompt change;

- response-schema change;

- publisher-template change;

- adapter behavior change;

- decoding change;

- execution-boundary change;

- intended-use change.

A material change creates a new evaluation protocol identity.

Results from different protocol identities must not be combined into one screening result.

### Candidate repair and reconsideration

A failed future candidate may be reconsidered only through a new Session and only after a material change, such as:

- new official model revision;

- new official ONNX revision;

- officially changed publisher template;

- officially documented structured-output capability;

- candidate-specific adapter correction proven not to alter semantic authority;

- product-approved protocol change independent of the candidate’s failure.

Prompt-only retry against the same immutable candidate is prohibited when the retry is designed merely to obtain a passing result.

### Scoring and selection effects

Before empirical-screen pass:

- `mandatoryCriteriaPassed` is false or unresolved;

- `weightedScore` is null;

- candidate is excluded from ranking;

- candidate is nonqualifying;

- candidate cannot be selected.

After a candidate-attributed mandatory failure:

- `weightedScore` remains null;

- candidate remains nonqualifying;

- candidate is excluded from ranking;

- selection remains `no-selection` unless another candidate later qualifies;

- further execution is unauthorized except for explicit reconsideration authority.

### Corpus and calibration separation

The six-run screen is not:

- a complete 24-case evaluation;

- a percentage-gate evaluation;

- calibration;

- comparison;

- selection.

A candidate that passes the screen may proceed only to later separately authorized evaluation.

### Historical grandfathering

All candidate work that began before Track 11A merge remains governed by the criteria committed at that time.

Historical candidate dispositions must remain unchanged.

The current candidate is not retroactively rejected.

### Governance versioning

The future mandatory criterion must:

- have an explicit governance version;

- have a stable schema ID;

- record effective date or effective repository commit;

- identify prospective applicability;

- identify superseded authority where applicable;

- prevent evaluation under mixed governance versions.

### Discovery prerequisite

Future Candidate Discovery must not begin until:

- Track 11A governance records validate;

- the new criterion is referenced by candidate eligibility, screening, scoring, and selection contracts;

- discovery templates include the pre-acquisition evidence classification;

- empirical-screen schemas and decision rules exist;

- historical non-retroactivity is explicit;

- Repository Contracts enforce the new records;

- CI remains artifact-free and inference-free.

### Frozen authority

Track 11A must preserve:

- current candidate disposition `candidate-rejection-withheld`;

- current candidate rejected false;

- qualifying candidate false;

- weighted score null;

- qualifying candidate count zero;

- selection outcome `no-selection`;

- further execution authorized false;

- calibration `not-approved`;

- comparison winner null;

- production readiness false;

- cleanup authorization not authorized.

## Assumed Repository State

Before editing, Cursor must prove:

- repository root is `patchpilot-intelligence-evals`;

- local `main` equals `origin/main`;

- Track 11 is merged;

- specification-only commit parent equals `origin/main`;

- working tree is clean after the specification commit;

- protected checks pass on synchronized `main`;

- Track 11 review digest validates;

- current candidate disposition remains `candidate-rejection-withheld`;

- systematic schema failure remains established;

- current candidate remains nonqualifying and unselected;

- weighted score remains null;

- further execution remains unauthorized;

- external artifacts remain retained and unchanged;

- cleanup remains unauthorized;

- future candidate discovery remains justified in principle;

- no successor candidate is named;

- no discovery plan exists;

- no runtime or model artifact exists in Git;

- no project runtime dependency exists;

- calibration remains not approved;

- comparison winner remains null;

- `productionReady` remains false;

- no sibling repository is nested in the Git tree.

If any material assumption is false, stop.

## Allowed Change Surface

Permitted:

- `docs/specs/intelligence-track-11a.md`;

- prospective suitability governance;

- mandatory response-contract criterion;

- pre-acquisition evidence classification;

- empirical-screen contract;

- protocol-change classification;

- historical non-retroactivity records;

- future-discovery prerequisites;

- candidate eligibility, screening, scoring, and selection governance references;

- closed schemas;

- deterministic validators;

- synthetic decision tests;

- CLI validation commands;

- Repository Contracts updates;

- README, SECURITY, AGENTS, CONTRIBUTING, architecture, provenance, operations, and governance documentation.

Not permitted:

- historical disposition changes;

- retroactive rejection;

- candidate execution;

- future candidate naming or discovery;

- acquisition;

- execution or discovery plan creation;

- plan digest;

- operator approval;

- result root;

- artifact cleanup, movement, or mutation;

- project runtime installation;

- conversion or quantization;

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

│   ├── [mandatory-response-contract-compatibility.md](http://mandatory-response-contract-compatibility.md)

│   ├── [prospective-candidate-governance.md](http://prospective-candidate-governance.md)

│   └── [protocol-change-identity.md](http://protocol-change-identity.md)

├── governance/

│   ├── [future-candidate-eligibility.md](http://future-candidate-eligibility.md)

│   └── [historical-non-retroactivity.md](http://historical-non-retroactivity.md)

├── operations/

│   └── [future-schema-screen-prerequisites.md](http://future-schema-screen-prerequisites.md)

├── provenance/

│   └── [track11a-governance-clarification.md](http://track11a-governance-clarification.md)

└── specs/

	└── [intelligence-track-11a.md](http://intelligence-track-11a.md)

schemas/

├── response-contract-governance.schema.json

├── pre-acquisition-structured-output-evidence.schema.json

├── mandatory-schema-screen.schema.json

├── protocol-change-classification.schema.json

├── historical-governance-applicability.schema.json

└── future-discovery-prerequisites.schema.json

candidates/

└── authorization/

	├── response-contract-governance.json

	├── pre-acquisition-structured-output-evidence.json

	├── mandatory-schema-screen.json

	├── protocol-change-classification.json

	├── historical-governance-applicability.json

	└── future-discovery-prerequisites.json

src/patchpilot_intelligence_evals/

├── response_contract_[governance.py](http://governance.py)

├── pre_acquisition_structured_[output.py](http://output.py)

├── mandatory_schema_[screen.py](http://screen.py)

├── protocol_change_[classification.py](http://classification.py)

├── historical_governance_[applicability.py](http://applicability.py)

└── future_discovery_[prerequisites.py](http://prerequisites.py)

tests/

├── test_response_contract_[governance.py](http://governance.py)

├── test_pre_acquisition_structured_[output.py](http://output.py)

├── test_mandatory_schema_[screen.py](http://screen.py)

├── test_protocol_change_[classification.py](http://classification.py)

├── test_historical_governance_[applicability.py](http://applicability.py)

└── test_future_discovery_[prerequisites.py](http://prerequisites.py)

```

Exact filenames may differ only to follow established repository conventions.

Do not create empty placeholders.

## Required Structured Records

Create closed, versioned schemas and records for:

1. response-contract governance;

2. pre-acquisition structured-output evidence;

3. mandatory empirical schema screen;

4. protocol-change classification;

5. historical governance applicability;

6. future-discovery prerequisites.

Every schema must:

- have a stable ID and explicit version;

- use `additionalProperties: false`;

- identify the governance version;

- identify prospective applicability;

- identify the effective repository commit or effective-state placeholder;

- identify the authorized use case;

- distinguish official evidence from empirical evidence;

- distinguish candidate failure from infrastructure failure;

- represent the six-run screen;

- represent six-of-six pass;

- represent one-failure disqualification;

- represent unresolved and blocked outcomes;

- represent protocol identity;

- prohibit mixed governance versions;

- prohibit retroactive application;

- prohibit execution instructions;

- prohibit a plan digest;

- prohibit operator approval;

- prohibit a result root;

- prohibit absolute external paths;

- prohibit secrets and host identity;

- preserve historical Track 11 authority;

- preserve `calibrationStatus: not-approved`;

- preserve `comparisonWinner: null`;

- preserve `productionReady: false`.

## Evidence Decision Rules

### Governance adoption

Adoption requires:

- criterion language is candidate-neutral;

- applicability is prospective;

- historical dispositions are frozen;

- pre-acquisition evidence outcomes are explicit;

- empirical screen is complete;

- pass and fail thresholds are closed;

- failure authority is required;

- protocol change behavior is defined;

- scoring and selection effects are explicit;

- discovery prerequisites are enforceable.

### Pre-acquisition screening

A future candidate may progress toward acquisition when:

- official evidence is `supported-in-principle`; or

- official evidence is absent but status is `requires-empirical-screening`;

- no official limitation makes the mechanism unsupported;

- every other mandatory criterion passes.

A candidate with `unsupported` status must not progress unless a separate Principal Architect exception is committed before acquisition.

### Empirical pass

```text

screenOutcome == pass

IF AND ONLY IF

completedSealedRuns == 6

AND schemaValidResponses == 6

AND candidateOutputSchemaFailures == 0

AND unresolvedAttributionResponses == 0

AND blockingInfrastructureFailures == 0

AND securityBoundaryFailures == 0

```

### Empirical mandatory failure

```text

screenOutcome == mandatory-failure

IF

candidateOutputSchemaFailures >= 1

AND attributionCompleteForEveryCountedFailure == true

AND intendedResponseSchemaApplied == true

AND protocolIdentityConsistent == true

```

### Unresolved screen

Use unresolved or blocked outcomes when evidence cannot support pass or candidate failure.

Do not count infrastructure or security failures as candidate failures.

### Weighted scoring

Only screen-passing candidates may receive a non-null weighted score.

### Historical applicability

The new governance must explicitly record:

- current candidate not retroactively rejected;

- Track 11 disposition unchanged;

- historical evidence unchanged;

- current candidate further execution remains false;

- no grandfathered candidate gains new eligibility.

## Multi-Agent Execution Model

Cursor Plan is the parent Track 11A governance orchestrator.

Use Grok 4.7 Extra High for:

- governance authority;

- criterion language;

- candidate neutrality;

- pre-acquisition evidence;

- empirical-screen rules;

- protocol identity;

- non-retroactivity;

- scoring and selection effects;

- discovery prerequisites;

- conflict resolution;

- independent verification.

Delegate read-only analysis and controlled implementation to:

### Agent 1: Eligibility-governance specialist

Owns mandatory criterion language, use-case applicability, candidate neutrality, and eligibility effects.

### Agent 2: Pre-acquisition-evidence specialist

Owns official-evidence classifications, acquisition eligibility, limitations, and exception boundaries.

### Agent 3: Empirical-screen specialist

Owns six-category selection, six-of-six pass, one-failure disqualification, attribution, unresolved outcomes, and screen authority.

### Agent 4: Protocol-identity specialist

Owns material versus editorial changes, mixed-result prohibition, reconsideration, and protocol versioning.

### Agent 5: Historical-authority specialist

Owns non-retroactivity, Track 11 preservation, historical applicability, and migration boundaries.

### Agent 6: Discovery-readiness specialist

Owns future Candidate Discovery prerequisites, governance references, templates, CI enforcement, and next-Session readiness.

### Agent 7: Independent verifier

Runs after implementation.

Must not own criterion language, pre-acquisition evidence, empirical screening, protocol identity, historical applicability, or discovery readiness.

### Coordination Rules

The parent must:

- perform no candidate execution;

- name no future candidate;

- use committed authority only;

- keep the rule candidate-neutral;

- prevent retroactive application;

- assign exclusive file ownership;

- integrate centrally;

- commission a fresh independent verifier.

Every specialist must return:

- finding;

- exact supporting authority;

- governance implication;

- conflict;

- residual risk;

- recommendation;

- owned files;

- tests required.

## Ordered Execution Plan

### Task 1: Verify the Post-Track-11 Baseline

#### Allowed files or subsystem

Read-only Git state, Track 4 through Track 11 records, schemas, workflows, tests, architecture, provenance, and authorization.

#### Required behavior

Confirm every assumed-state item.

Record:

- synchronized `main`;

- Track 11 review identity;

- current candidate frozen disposition;

- retention state;

- roadmap state;

- existing mandatory criteria;

- exact file ownership for Tasks 2 through 8.

#### Tests

Run existing validators and digest checks only.

#### Done condition

The baseline is proven and no execution, discovery, cleanup, or artifact mutation occurred.

### Task 2: Define Prospective Response-Contract Governance

#### Allowed files or subsystem

Governance architecture, schema and record, criterion validator, documentation, and tests.

#### Required behavior

Define the candidate-neutral mandatory criterion.

Record:

- governance version;

- prospective applicability;

- authorized use case;

- eligibility effect;

- scoring effect;

- selection effect;

- historical exclusion.

#### Tests

Validate adoption, nonmandatory, incomplete, contradictory, candidate-specific, and retroactive-rule cases.

#### Done condition

One precise prospective criterion exists.

### Task 3: Define Pre-Acquisition Evidence Authority

#### Allowed files or subsystem

Pre-acquisition schema and record, evidence classifier, documentation, and tests.

#### Required behavior

Define official-evidence outcomes and acquisition eligibility.

Do not treat official documentation as empirical proof.

#### Tests

Cover supported, empirical-screen required, unsupported, conflicting, missing, and exception cases.

#### Done condition

Future acquisition decisions have a fail-closed evidence boundary.

### Task 4: Define the Mandatory Empirical Screen

#### Allowed files or subsystem

Screen architecture, schema and record, decision logic, documentation, and tests.

#### Required behavior

Define:

- six categories;

- deterministic selection;

- one repetition;

- zero retries;

- raw-output retention;

- six-of-six pass;

- one qualifying candidate-output failure as mandatory failure;

- unresolved and blocked outcomes;

- failure-authority requirements;

- scoring and selection effects.

#### Tests

Cover zero through six candidate failures, unresolved attribution, incomplete runs, infrastructure failure, security failure, protocol mismatch, and mixed authority.

#### Done condition

The future screen is closed and deterministic.

### Task 5: Define Protocol Identity and Reconsideration

#### Allowed files or subsystem

Protocol-change schema and record, classifier, documentation, and tests.

#### Required behavior

Classify editorial and material changes.

Define when results cannot be combined and when reevaluation requires a new Session.

#### Tests

Cover prompt, schema, template, adapter, decoding, runtime, intended-use, and artifact changes.

#### Done condition

Protocol identity cannot drift to rescue a candidate.

### Task 6: Preserve Historical Non-Retroactivity

#### Allowed files or subsystem

Historical applicability schema and record, migration rules, documentation, and tests.

#### Required behavior

Freeze Track 11 and all historical candidate dispositions.

Record the effective governance boundary.

Do not rewrite historical records.

#### Tests

Validate current-candidate preservation, future-candidate applicability, mixed-version prohibition, and retroactive-rejection rejection.

#### Done condition

Historical authority remains unchanged.

### Task 7: Define Future Discovery Prerequisites

#### Allowed files or subsystem

Discovery-prerequisite schema and record, validators, templates, documentation, and tests.

#### Required behavior

Require future discovery to reference the prospective criterion and evidence contracts.

Do not name or research a candidate.

#### Tests

Validate ready and not-ready paths.

#### Done condition

Future Candidate Discovery is governance-ready or explicitly blocked.

### Task 8: Documentation, Repository Contracts, and Independent Verification

#### Allowed files or subsystem

README, SECURITY, AGENTS, CONTRIBUTING, architecture, governance, provenance, operations, workflows, tests, and complete diff.

#### Required behavior

Document:

- prospective criterion;

- pre-acquisition evidence;

- mandatory screen;

- protocol identity;

- non-retroactivity;

- discovery prerequisites;

- frozen current-candidate authority.

Update Repository Contracts.

CI remains artifact-free and inference-free.

A fresh verifier must confirm:

- rule is candidate-neutral;

- rule is prospective;

- Track 11 remains unchanged;

- tests match the stated pass and fail rules;

- no candidate was named;

- no execution or artifact operation occurred;

- no project file changed during verification.

#### Tests

Run every command in Verification.

#### Done condition

Track 11A is ready for Principal Architect review.

## Out of Scope

Track 11A must not:

- execute a candidate;

- name or research a future candidate;

- create a discovery, acquisition, execution, diagnostic, measurement, or cleanup plan;

- create a plan digest;

- create operator approval;

- create a result root;

- acquire, move, archive, delete, or mutate artifacts;

- alter historical candidate records;

- retroactively reject the current candidate;

- install dependencies;

- convert or quantize;

- integrate with PatchPilot;

- authorize shadow mode;

- change GitHub settings;

- publish, release, or deploy.

## Stop Conditions

Stop and report if:

1. Specification parent differs from `origin/main`.

2. Working tree contains unrelated changes.

3. Track 11 is not merged.

4. Track 11 disposition differs.

5. Current candidate authority would change.

6. The proposed rule is candidate-specific.

7. The rule would apply retroactively.

8. Pass or failure authority remains ambiguous.

9. Infrastructure failures would count as candidate failures.

10. Mixed protocol identities would be combinable.

11. Discovery requires naming or researching a candidate.

12. An artifact operation is required.

13. A sibling repository must be inspected.

14. Work cannot fit in one pull-request-sized branch.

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

- every Track 11A schema validation;

- every Track 11A record validation;

- governance-adoption tests;

- candidate-neutrality tests;

- prospective-applicability tests;

- historical-non-retroactivity tests;

- pre-acquisition-evidence tests;

- acquisition-eligibility tests;

- six-category screen tests;

- six-of-six pass tests;

- one-failure disqualification tests;

- unresolved-attribution tests;

- infrastructure-blocked tests;

- security-blocked tests;

- failure-authority tests;

- weighted-score-null tests;

- protocol-change classification tests;

- mixed-version prohibition tests;

- reconsideration-boundary tests;

- discovery-readiness tests;

- contradictory-authority tests;

- no-retroactive-rejection tests;

- no-execution tests;

- no-candidate-naming tests;

- no-operational-plan tests;

- documentation and relative-link checks;

- prohibited-artifact scan;

- dependency and lockfile check;

- `git diff --check`;

- `git status --short --branch`.

Also confirm:

- no candidate execution occurred;

- no candidate was named or researched;

- no plan or plan digest was created;

- no operator approval or result root was created;

- no artifact was acquired, moved, archived, deleted, or changed;

- no historical record changed;

- current candidate disposition remains `candidate-rejection-withheld`;

- current candidate remains nonqualifying, unscored, unselected, and closed to execution;

- cleanup remains unauthorized;

- calibration remains `not-approved`;

- comparison winner remains null;

- `productionReady` remains false;

- no publication, release, or deployment occurred.

## Handoff Requirements

Return:

1. Outcome

2. Base commit, branch, and working-tree state

3. Multi-agent execution summary

4. Post-Track-11 baseline

5. Governance version

6. Mandatory criterion language

7. Candidate-neutrality analysis

8. Prospective applicability

9. Historical non-retroactivity

10. Pre-acquisition evidence outcomes

11. Acquisition eligibility rules

12. Mandatory empirical-screen design

13. Deterministic case-selection rule

14. Pass rule

15. Mandatory-failure rule

16. Unresolved and blocked outcomes

17. Failure-authority boundary

18. Protocol-change classification

19. Reconsideration boundary

20. Scoring effect

21. Selection effect

22. Historical candidate effect

23. Current-candidate frozen state

24. Future-discovery prerequisites

25. Files changed

26. Dependency and lockfile impact

27. Every verification command and result

28. CI changes

29. Independent verification

30. Scope compliance

31. Residual risks

32. Exact next recommendation

33. Proposed Conventional Commit

34. Proposed PR title and summary

35. Required post-merge steps

Final verdict must be exactly one of:

- `PROSPECTIVE RESPONSE-CONTRACT CRITERION ADOPTED`

- `RESPONSE-CONTRACT CRITERION REMAINS NONMANDATORY`

- `FURTHER GOVERNANCE EVIDENCE REQUIRED`

- `EVALUATION PROGRAM PAUSED`

- `BLOCKED BY UNRESOLVED AUTHORITY`

Explicitly confirm:

- no candidate execution occurred;

- no future candidate was named or researched;

- no plan or plan digest was created;

- no operator approval or result root was created;

- no artifact was acquired, moved, archived, deleted, or changed;

- no historical candidate authority changed;

- no retroactive rejection occurred;

- no project runtime installation occurred;

- no conversion or quantization occurred;

- no PatchPilot integration occurred;

- no automatic Git action occurred;

- no GitHub setting changed;

- no package was published;

- no release or deployment occurred;

- calibration remains `not-approved`;

- comparison winner remains null;

- `productionReady` remains false.

End with exactly one:

`INTELLIGENCE TRACK 11A READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 11A BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`