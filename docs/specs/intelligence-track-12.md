Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.
# Intelligence Track 12: Candidate Discovery Under Response-Contract Governance
## Identity
- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12
- **Mission:** Conduct current, official-source discovery of compact offline Finding Explanation Assistant candidates under `response-contract-governance-1.0.0`, produce a decision-grade candidate landscape, and recommend at most one bounded finalist for a later acquisition review without acquiring, converting, installing, or executing any candidate.
- **Base commit:** The parent of the specification-only commit introducing this file. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.
- **Expected repository state:** Track 11A merged; prospective response-contract compatibility mandatory for future candidates; historical candidate remains `candidate-rejection-withheld`, nonqualifying, unscored, unselected, execution-ineligible, and retained temporarily; future Candidate Discovery governance-ready but not begun; no successor candidate named; no discovery, acquisition, or execution plan exists; calibration `not-approved`; comparison winner null; `productionReady` false.
- **Branch:** `docs/intelligence-track-12-candidate-discovery`
- **Change type:** Current official-source candidate research, immutable evidence capture, candidate landscape, eligibility screening, structured-output evidence classification, artifact and runtime feasibility analysis, shortlist and finalist recommendation or no-finalist decision, closed schemas, deterministic validators, tests, documentation, and Repository Contracts integration. No acquisition, conversion, installation, execution, cleanup, candidate selection, integration, release, or deployment.
- **Commit policy:** One Conventional Commit after Principal Architect review.
- **Recommended commit:** `docs(evals): discover governed candidate landscape`
- **Automatic Git actions:** Cursor must not commit, push, create a pull request, merge, alter Git history, change GitHub settings, download model payloads, accept gated licenses, create accounts, install dependencies, create acquisition or execution plans, create plan digests, create operator approvals, create external result roots, publish, release, or deploy.
## Architectural Outcome
Track 12 must answer:
> Which currently available compact, legally usable, offline-capable candidate, if any, merits a later controlled acquisition review under `response-contract-governance-1.0.0`?
Track 12 must determine:
1. Which current first-party candidates plausibly fit the authorized Finding Explanation Assistant use case.
2. Which candidates satisfy current license, provenance, immutable-revision, tokenizer, template, context, artifact, hardware, runtime, and no-remote-code criteria.
3. Which candidates have official structured-output, JSON, function-calling, tool-calling, extraction, or instruction-following evidence.
4. Whether that evidence is model-native, runtime-constrained, provider-enforced, or merely prompt-based.
5. The pre-acquisition response-contract evidence outcome for each candidate:
   - `supported-in-principle`;
   - `requires-empirical-screening`;
   - `unsupported`;
   - `blocked-by-conflicting-authority`.
6. Whether a first-party or officially maintained offline artifact exists.
7. Whether a suitable immutable artifact can fit the 8 GiB logical artifact ceiling.
8. Whether estimated single-process operation can plausibly fit the 12 GiB resident-memory ceiling.
9. Whether the existing verified ONNX Runtime can potentially be reused.
10. Whether acquisition would require conversion, quantization, remote code, unapproved execution providers, gated acceptance, or a new runtime.
11. Which candidates are eligible for ranking.
12. Whether exactly one finalist should be recommended.
13. Whether no finalist is the correct outcome.
14. What evidence must be verified before any acquisition authority is considered.
15. Whether retained historical artifacts should remain untouched during discovery.
Track 12 must end with exactly one discovery disposition:
- `one-finalist-recommended-for-acquisition-review`;
- `no-finalist-recommended`;
- `further-official-evidence-required`;
- `candidate-discovery-paused`;
- `blocked-by-unresolved-authority`.
A finalist recommendation is not candidate selection, acquisition authority, or approval to download artifacts.
## Governing Authority
Before research or editing, Cursor must reread:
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
- every current architecture, governance, provenance, operations, authorization, defect, closeout, readiness, disposition, and implementation-review document;
- every current JSON Schema;
- Candidate Discovery, eligibility, scoring, comparison, and selection authority;
- artifact-cache, storage-budget, verification, promotion, and cleanup authority;
- hardened execution and no-network authority;
- response-schema, prompt, tokenizer, and publisher-template authority;
- Track 7 through Track 11A discovery, acquisition, execution, disposition, and governance records;
- `response-contract-governance-1.0.0`;
- all six Track 11A evidence-contract schemas and records;
- historical non-retroactivity authority;
- future Candidate Discovery prerequisites;
- current CLI commands and tests;
- Intelligence Track 2 through Track 11A specifications;
- synchronized protected-CI evidence from `main`.
Do not inspect or modify `patchpilot` or `neural-from-scratch`.
Track 12 may research public official sources. Queries must not contain tenant data, private repository data, secrets, unpublished product details, local paths, or historical raw candidate outputs.
## Historical Authority Baseline
Track 12 must preserve:
### Previous candidate
- Disposition: `candidate-rejection-withheld`
- Candidate rejected: false
- Qualifying candidate: false
- Weighted score: null
- Selection outcome: `no-selection`
- Further execution authorized: false
- Cleanup authorization: `not-authorized`
- Retention: temporary, read-only, disposition-frozen
- Calibration: `not-approved`
- Comparison winner: null
- Production readiness: false
The previous immutable candidate must not enter the new candidate landscape as an eligible candidate unless an official material revision exists and a later Principal Architect review authorizes reconsideration.
### Prospective governance
- Governance version: `response-contract-governance-1.0.0`
- Applicability: prospective after Track 11A merge
- Passing the future empirical screen requires six of six schema-valid responses.
- One fully attributed candidate-output schema failure is a mandatory failure.
- Blocked, unresolved, infrastructure, security, adapter, protocol, evaluator, truncation, and output-limit outcomes are not candidate failures.
- Mixed protocol identities cannot be combined.
- Prompt-only retry of an immutable failed candidate is prohibited.
### Existing resource bounds
- Logical artifact ceiling: `8,589,934,592` bytes
- Resident process-memory ceiling: `12,884,901,888` bytes
- Batch size: 1
- One candidate process at a time
- No concurrent candidate execution
- Existing validated context targets: 4,096 and 8,192 tokens
- No production-capacity claim
- No increased context or output authority
### Existing verified runtime
- Runtime: ONNX Runtime `v1.31.1`
- Runtime reuse is evidence to investigate, not an assumption.
- Any finalist requiring a materially different runtime must identify that as a new authority and dependency boundary.
- Track 12 must not install or acquire a new runtime.
## Invariants
### Discovery-only Session
Track 12 must not:
- download model weights, ONNX graphs, external data, tokenizer payloads, archives, or generated artifacts;
- clone candidate repositories;
- accept gated terms or click access agreements;
- create external caches or result roots;
- run conversion or quantization;
- install a runtime or project dependency;
- load a model;
- execute inference;
- call an inference provider;
- submit prompts to a hosted model;
- create acquisition, measurement, execution, or cleanup plans;
- create operator approval;
- select or promote a candidate.
Metadata-only official source inspection is permitted.
### Official-source hierarchy
Use evidence in this order:
1. model publisher’s official repository or model card;
2. publisher’s official technical documentation;
3. publisher’s official license or terms;
4. publisher’s official release notes or technical report;
5. official runtime or exporter documentation;
6. officially maintained artifact repository;
7. standards or primary technical references;
8. secondary evidence only to locate primary sources.
Community conversions, mirrors, blogs, social posts, and benchmark aggregators may be recorded as leads, but cannot independently establish eligibility, license, artifact identity, runtime support, or structured-output capability.
### Current evidence requirement
Each material claim must include:
- source URL;
- publisher or maintainer;
- retrieval date;
- page or repository title;
- source class;
- exact claim supported;
- immutable revision, tag, or commit when available;
- archival or identity limitation;
- conflict status.
Do not rely only on mutable `main` branches when an immutable revision is available.
### Candidate landscape size
The discovery landscape should contain:
- at least three eligible or plausibly eligible candidates when official evidence permits;
- no more than eight fully analyzed candidates;
- exclusion records for serious leads that fail mandatory criteria;
- at most three shortlisted candidates;
- at most one recommended finalist.
Do not pad the landscape with weak or ineligible models to meet a count.
### Candidate size boundary
Prioritize instruction-tuned candidates in the approximate 1B–3B parameter class.
A candidate outside this range may be considered only when official evidence supports fitting both:
- the 8 GiB logical artifact ceiling;
- the 12 GiB resident-memory ceiling.
Size alone does not establish feasibility.
### Artifact-format boundary
Preferred evidence order:
1. first-party or officially maintained ONNX suitable for offline CPU use;
2. official directly supported offline format usable by an approved runtime;
3. immutable official source weights with an officially documented deterministic export path;
4. community conversion only as a nonauthoritative lead.
Track 12 must classify artifact support as:
- `official-ready`;
- `official-runtime-specific`;
- `official-export-required`;
- `community-only`;
- `not-found`;
- `conflicting`.
`community-only` and `not-found` candidates cannot become finalists under this Session unless Principal Architect review explicitly authorizes a later evidence-resolution Session.
### No conversion assumption
A candidate that requires conversion is not automatically eligible.
Record:
- conversion tool;
- official support status;
- source and output formats;
- expected precision;
- deterministic reproducibility;
- external-data behavior;
- license implications;
- conversion risk;
- whether conversion would exceed current Session authority.
Track 12 does not authorize conversion.
### Precision boundary
Evaluate the publisher’s official full, half, or quantized artifacts separately.
Do not assume:
- full-precision quality equals quantized quality;
- a community quantization preserves behavior;
- a QAT checkpoint is directly executable;
- an unquantized QAT checkpoint fits current constraints;
- an ONNX conversion is source-faithful.
Any later acquisition must bind one exact precision and artifact identity.
### License and terms
Every candidate must have:
- identifiable license or terms;
- official source;
- commercial-use analysis;
- redistribution implications;
- derivative/conversion implications;
- attribution and notice requirements;
- access restrictions;
- revocation or acceptable-use constraints where applicable.
Permitted discovery outcomes:
- `compatible`;
- `conditionally-compatible`;
- `incompatible`;
- `unresolved`.
Only `compatible` candidates may be finalists unless Principal Architect review explicitly accepts a documented condition before acquisition.
### Provenance and revision
Every finalist candidate must have:
- official publisher identity;
- official repository;
- immutable model revision;
- immutable tokenizer revision or proven co-revision;
- model-card identity;
- configuration identity;
- license identity;
- artifact manifest obtainable before acquisition;
- no unexplained mirror or repackaging.
Mutable-only or conflicting provenance blocks finalist status.
### Tokenizer and template
Every candidate must classify:
- tokenizer availability;
- tokenizer license;
- chat-template availability;
- publisher-template identity;
- remote-code requirement;
- special-token documentation;
- EOS handling;
- maximum context;
- template compatibility with bounded offline rendering.
A finalist cannot require unreviewed remote code.
### Structured-output evidence
Track 12 must distinguish:
- `model-native-official-evidence`;
- `official-prompted-json-evidence`;
- `official-function-or-tool-calling-evidence`;
- `runtime-constrained-schema-evidence`;
- `provider-enforced-schema-evidence`;
- `no-official-evidence`;
- `conflicting-evidence`.
Provider or runtime constrained decoding is not equivalent to model-native compliance.
The pre-acquisition outcome must be one of:
- `supported-in-principle`;
- `requires-empirical-screening`;
- `unsupported`;
- `blocked-by-conflicting-authority`.
No candidate receives an empirical pass during Track 12.
### Mandatory future screen
Every later acquired finalist must still pass the Track 11A six-run schema screen before weighted scoring, full-corpus evaluation, comparison, calibration, or selection.
Official JSON or tool-calling claims do not waive this screen.
### Remote-code boundary
Classify whether the candidate requires:
- `trust_remote_code`;
- publisher Python modules;
- custom kernels;
- custom operators;
- dynamic plugins;
- network access at load time;
- runtime downloads;
- unsupported execution providers.
Any unreviewed remote-code or network-at-load requirement blocks finalist status.
### Offline feasibility
A candidate must be capable in principle of:
- fully offline loading;
- local tokenizer use;
- no telemetry;
- no remote API;
- no runtime model download;
- no home-directory credential access;
- read-only artifact mounting;
- process isolation;
- bounded output;
- process-tree cleanup.
Hosted-only structured-output support is insufficient.
### Artifact-size feasibility
For each candidate, estimate:
- parameter count;
- source precision;
- nominal weight bytes;
- tokenizer and configuration bytes;
- ONNX graph and external-data overhead;
- expected logical artifact size;
- uncertainty range;
- artifact-ceiling status.
Use explicit calculations. For example:
```text
nominal weight bytes =
parameter count × bytes per parameter
```
Do not represent nominal weight size as an observed artifact size.
### Resident-memory feasibility
Estimate:
- weights;
- runtime and graph overhead;
- KV cache at 4,096 tokens;
- KV cache at 8,192 tokens;
- tokenizer and prompt state;
- execution buffers;
- allocator and cgroup margin;
- uncertainty range.
Classify:
- `plausibly-within-ceiling`;
- `borderline`;
- `likely-exceeds-ceiling`;
- `insufficient-evidence`.
A finalist must be `plausibly-within-ceiling` under the exact proposed precision, or require a separately reviewed measurement-risk exception.
### Context and output
A finalist must officially support:
- at least 8,192 input tokens, or the exact current maximum evaluation input if lower;
- bounded generation of at least 256 new tokens;
- instruction-tuned conversational use;
- an official tokenizer and template mechanism.
Do not infer effective context from architecture names alone.
### Candidate exclusion
Exclude a candidate from ranking when any mandatory criterion is:
- failed;
- incompatible;
- unsupported;
- blocked;
- materially conflicting;
- dependent on unreviewed remote code;
- hosted-only;
- community-artifact-only;
- clearly above resource limits.
Retain a structured exclusion record and reason.
### Scoring
Only candidates passing all discovery-stage mandatory criteria may receive a discovery score.
Use the current repository scoring authority unless Track 12 finds an explicit conflict.
The score must include at least:
- response-contract evidence;
- artifact readiness;
- offline runtime support;
- license clarity;
- provenance quality;
- tokenizer and template readiness;
- context adequacy;
- artifact-size feasibility;
- memory feasibility;
- security-boundary compatibility;
- instruction-following evidence;
- enterprise explanation suitability;
- acquisition complexity;
- evidence completeness.
A score cannot override a mandatory failure.
### Finalist recommendation
Recommend at most one finalist only when:
- every mandatory discovery criterion passes;
- license outcome is compatible;
- immutable revisions are available;
- artifact path is official and bounded;
- structured-output outcome is `supported-in-principle` or `requires-empirical-screening`;
- offline feasibility is supported;
- no unreviewed remote code is required;
- artifact and memory status are plausible;
- evidence conflicts are closed;
- acquisition scope can be precisely bounded.
A finalist remains:
- not acquired;
- not executed;
- not empirically screen-passed;
- not scored for final selection;
- not selected;
- not production ready.
### Prior candidate exclusion
The historical candidate must be recorded as:
- `historical-closed-candidate`;
- ineligible for reconsideration under the same immutable revisions;
- excluded from the landscape ranking;
- not an active finalist;
- not executable.
A materially new official revision may be treated only as a distinct future candidate identity after Principal Architect review.
### Research stop rule
Stop and return `further-official-evidence-required` when:
- the leading candidate’s license is unresolved;
- immutable revisions cannot be established;
- artifact inventory cannot be bounded;
- runtime feasibility depends on undocumented behavior;
- source conflicts remain material;
- official structured-output evidence is ambiguous;
- eligibility would depend primarily on community conversions;
- a safe finalist recommendation requires downloading artifacts.
### Frozen authority
Track 12 must preserve:
- historical disposition unchanged;
- no active selection;
- no acquisition authority;
- no execution authority;
- `selectionOutcome: no-selection`;
- `calibrationStatus: not-approved`;
- `comparisonWinner: null`;
- `productionReady: false`;
- cleanup authorization `not-authorized`.
## Assumed Repository State
Before research or editing, Cursor must prove:
- repository root is `patchpilot-intelligence-evals`;
- local `main` equals `origin/main`;
- Track 11A is merged;
- specification-only commit parent equals `origin/main`;
- working tree is clean after the specification commit;
- protected checks pass on synchronized `main`;
- Track 11A review digest validates;
- governance version is `response-contract-governance-1.0.0`;
- prospective applicability is effective after merge;
- future discovery prerequisites validate;
- discovery had not begun before Track 12;
- no successor candidate was previously named;
- no discovery or acquisition plan exists;
- historical candidate remains unchanged;
- external retained artifacts remain unchanged and execution-ineligible;
- cleanup remains unauthorized;
- no runtime or model artifact exists in Git;
- no project runtime dependency exists;
- calibration remains not approved;
- comparison winner remains null;
- `productionReady` remains false;
- no sibling repository is nested in the Git tree.
If any material assumption is false, stop.
## Allowed Change Surface
Permitted:
- `docs/specs/intelligence-track-12.md`;
- candidate-discovery architecture;
- official-source evidence records;
- candidate landscape and exclusions;
- license and provenance analysis;
- artifact and runtime feasibility analysis;
- structured-output evidence classifications;
- resource estimates;
- eligibility and ranking records;
- shortlist and finalist recommendation or no-finalist decision;
- acquisition-review prerequisites;
- closed schemas;
- deterministic validators;
- synthetic decision tests;
- CLI validation commands;
- Repository Contracts updates;
- README, SECURITY, AGENTS, CONTRIBUTING, architecture, governance, provenance, operations, and discovery documentation.
Not permitted:
- model or runtime downloads;
- repository clones;
- gated-access acceptance;
- candidate execution;
- hosted inference;
- conversion;
- quantization;
- new dependency installation;
- external cache creation;
- acquisition, execution, measurement, or cleanup plans;
- plan digests;
- operator approvals;
- result roots;
- historical-artifact mutation;
- prior-candidate reconsideration;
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
│   ├── governed-candidate-discovery.md
│   ├── structured-output-evidence-authority.md
│   └── candidate-resource-estimation.md
├── discovery/
│   ├── track12-source-register.md
│   ├── track12-candidate-landscape.md
│   ├── track12-exclusions.md
│   └── track12-finalist-recommendation.md
├── operations/
│   └── future-acquisition-review-prerequisites.md
├── provenance/
│   └── track12-candidate-discovery.md
└── specs/
	└── intelligence-track-12.md
schemas/
├── official-source-evidence.schema.json
├── discovery-candidate.schema.json
├── structured-output-evidence.schema.json
├── candidate-resource-estimate.schema.json
├── candidate-exclusion.schema.json
├── discovery-shortlist.schema.json
├── finalist-recommendation.schema.json
└── acquisition-review-prerequisites.schema.json
candidates/
├── discovery/
│   ├── source-register.json
│   ├── landscape.json
│   ├── exclusions.json
│   ├── shortlist.json
│   └── finalist-recommendation.json
└── authorization/
	└── acquisition-review-prerequisites.json
src/patchpilot_intelligence_evals/
├── official_source_evidence.py
├── governed_candidate_discovery.py
├── structured_output_evidence.py
├── candidate_resource_estimate.py
├── candidate_exclusion.py
├── discovery_ranking.py
├── finalist_recommendation.py
└── acquisition_review_prerequisites.py
tests/
├── test_official_source_evidence.py
├── test_governed_candidate_discovery.py
├── test_structured_output_evidence.py
├── test_candidate_resource_estimate.py
├── test_candidate_exclusion.py
├── test_discovery_ranking.py
├── test_finalist_recommendation.py
└── test_acquisition_review_prerequisites.py
```
Exact filenames may differ only to follow established repository conventions.
Do not create empty placeholders.
## Required Structured Records
Create closed, versioned schemas and records for:
1. official-source evidence;
2. discovery candidate;
3. structured-output evidence;
4. candidate resource estimate;
5. candidate exclusion;
6. discovery shortlist;
7. finalist recommendation;
8. acquisition-review prerequisites.
Every schema must:
- have a stable ID and explicit version;
- use `additionalProperties: false`;
- reference governance version `response-contract-governance-1.0.0`;
- identify the authorized use case;
- identify official sources and retrieval dates;
- identify publisher, repository, revision, license, tokenizer, template, artifact, runtime, and context evidence;
- distinguish observed fact from estimate;
- distinguish model-native, runtime-constrained, provider-enforced, and prompted-JSON evidence;
- represent pre-acquisition response-contract outcomes;
- represent mandatory-criterion outcomes;
- represent uncertainty and conflicts;
- represent exclusion and ranking eligibility;
- prohibit acquisition instructions;
- prohibit transfer URLs with temporary credentials;
- prohibit plan digests and operator approvals;
- prohibit local paths, secrets, and host identity;
- prohibit claiming empirical screen pass;
- preserve `selectionOutcome: no-selection`;
- preserve `calibrationStatus: not-approved`;
- preserve `comparisonWinner: null`;
- preserve `productionReady: false`.
## Research Method
### Query planning
Before research, define official-source queries for:
- compact instruction-tuned models;
- official model cards;
- official licenses;
- structured output or JSON;
- function or tool calling;
- official ONNX or offline artifacts;
- tokenizer and chat templates;
- context length;
- parameter count;
- runtime support;
- immutable revisions;
- usage limitations.
Do not include candidate names in committed governance logic.
### Evidence capture
For each source, record:
- exact canonical URL;
- retrieval date;
- official owner;
- title;
- source class;
- mutable or immutable state;
- revision if available;
- supported claim;
- direct excerpt limited to what is needed;
- conflict status;
- evidence limitations.
Do not substantially reproduce copyrighted documentation.
### Candidate normalization
Normalize identities as:
```text
publisher / repository / immutable revision / precision / artifact format
```
Different revisions, formats, and precisions are distinct candidate-artifact identities.
### Conflict resolution
When official sources conflict:
- record both;
- identify dates and revisions;
- prefer the source governing the exact artifact;
- do not silently select favorable evidence;
- block the criterion when the conflict affects eligibility.
### Resource estimation
Document formulas and assumptions.
At minimum:
```text
nominalWeightBytes =
parameterCount × bytesPerParameter
estimatedArtifactBytes =
nominalWeightBytes
+ graphAndExternalDataOverhead
+ tokenizerAndConfiguration
+ safetyMargin
estimatedResidentPeak =
weightResidency
+ runtimeAndGraphOverhead
+ kvCache
+ executionBuffers
+ allocatorMargin
```
Mark every nonobserved value as estimated.
### Ranking discipline
Ranking must be deterministic and schema-validated.
A candidate with any mandatory failure is excluded before scoring.
The shortlist must explain:
- why each candidate remains;
- why higher-ranked exclusions were excluded;
- why at most one finalist is recommended;
- what uncertainty remains.
## Multi-Agent Execution Model
Cursor Plan is the parent Track 12 discovery orchestrator.
Use Grok 4.7 Extra High for:
- source authority;
- candidate identity;
- license and provenance;
- response-contract evidence;
- artifact and runtime feasibility;
- resource estimates;
- eligibility;
- ranking;
- finalist recommendation;
- conflict resolution;
- independent verification.
Delegate read-only research and controlled implementation to:
### Agent 1: Governance and eligibility specialist
Owns Track 11A authority, mandatory criteria, historical exclusion, candidate normalization, and eligibility decisions.
### Agent 2: Official-source and license specialist
Owns source register, publisher identity, immutable revisions, licenses, terms, notices, provenance, and conflict analysis.
### Agent 3: Structured-output specialist
Owns JSON, structured output, function/tool calling, provider-versus-model evidence, pre-acquisition classifications, tokenizer, and template evidence.
### Agent 4: Artifact and runtime specialist
Owns official ONNX and offline artifacts, runtime compatibility, remote-code requirements, conversion boundaries, and artifact inventories.
### Agent 5: Resource-estimation specialist
Owns parameter, artifact, context, KV-cache, resident-memory, and uncertainty estimates against the 8 GiB and 12 GiB ceilings.
### Agent 6: Ranking and recommendation specialist
Owns exclusions, deterministic scoring, shortlist, finalist or no-finalist decision, and acquisition-review prerequisites.
### Agent 7: Independent verifier
Runs after implementation.
Must not own source capture, licensing, response-contract classification, artifact feasibility, resource estimates, ranking, or recommendation.
### Coordination Rules
The parent must:
- conduct no acquisition or execution;
- use current official sources;
- assign exclusive candidate and file ownership;
- require independent evidence for consequential claims;
- keep facts separate from estimates;
- integrate centrally;
- stop on unresolved mandatory conflicts;
- commission a fresh independent verifier.
Every specialist must return:
- findings;
- source identities;
- evidence class;
- mandatory outcomes;
- estimates and formulas;
- conflicts;
- exclusions;
- residual uncertainty;
- recommendation;
- owned files;
- tests required.
## Ordered Execution Plan
### Task 1: Verify Governance and Open Discovery
#### Allowed files or subsystem
Read-only Git state, Track 11A records, historical candidate records, governance, workflows, and current validators.
#### Required behavior
Confirm all assumed state.
Create a discovery-session record stating:
- research begun;
- no candidate previously named;
- no acquisition authority;
- no execution authority;
- historical candidate excluded;
- governance version active.
Do not name a candidate until official-source evidence is collected.
#### Tests
Run existing validators and digest checks only.
#### Done condition
Discovery is open under the correct governance version.
### Task 2: Build the Official Source Register
#### Allowed files or subsystem
Public official sources, source-register schema and records, citations, documentation, and tests.
#### Required behavior
Gather current official evidence for plausible compact candidates.
Capture publisher, license, revision, model card, tokenizer, template, context, structured-output claims, artifact/runtime support, and limitations.
#### Tests
Validate URLs, retrieval dates, source classes, revision handling, and claim linkage.
#### Done condition
Every material claim has traceable official evidence.
### Task 3: Build the Candidate Landscape
#### Allowed files or subsystem
Landscape schema and record, normalized candidate identities, mandatory criteria, documentation, and tests.
#### Required behavior
Create a bounded landscape of no more than eight fully analyzed candidates.
Record serious exclusions separately.
Apply current candidate-neutral governance.
#### Tests
Validate identity uniqueness, mandatory criteria, historical exclusion, and landscape limits.
#### Done condition
A complete normalized landscape exists.
### Task 4: Classify Response-Contract Evidence
#### Allowed files or subsystem
Structured-output records, tokenizer and template evidence, governance classifier, documentation, and tests.
#### Required behavior
For each landscape candidate:
- classify official structured-output evidence;
- distinguish provider/runtime constraints from model behavior;
- assign the pre-acquisition outcome;
- identify empirical-screen requirements.
#### Tests
Cover supported, empirical-screen required, unsupported, conflicting, provider-only, runtime-only, and no-evidence cases.
#### Done condition
Every candidate has a fail-closed response-contract evidence outcome.
### Task 5: Analyze Artifact, Runtime, and Resource Feasibility
#### Allowed files or subsystem
Official artifact evidence, runtime support, resource estimates, formulas, documentation, and tests.
#### Required behavior
Estimate artifact and resident-memory feasibility for exact candidate-artifact identities.
Classify runtime reuse, new-runtime need, conversion requirement, remote-code risk, and resource uncertainty.
#### Tests
Validate formulas, ceilings, precision handling, observed-versus-estimated distinction, and blocking states.
#### Done condition
Every candidate has a bounded feasibility record.
### Task 6: Apply Eligibility, Exclusions, and Ranking
#### Allowed files or subsystem
Eligibility logic, exclusion records, scoring, shortlist, documentation, and tests.
#### Required behavior
Exclude mandatory failures before scoring.
Rank only eligible candidates.
Produce at most three shortlisted candidates.
Do not award a score to blocked or incomplete candidates.
#### Tests
Validate exclusions, deterministic ranking, ties, null scores, and mandatory overrides.
#### Done condition
One defensible shortlist or no-shortlist result exists.
### Task 7: Recommend One Finalist or No Finalist
#### Allowed files or subsystem
Finalist record, acquisition-review prerequisites, narrative recommendation, validators, and tests.
#### Required behavior
Recommend at most one finalist for later acquisition review, or explicitly recommend none.
Record exact identity, evidence, uncertainty, proposed precision and artifact class, runtime implications, resource risk, and unresolved prerequisites.
Do not create transfer URLs, acquisition commands, a plan digest, or approval.
#### Tests
Validate one-finalist maximum, no-finalist path, authority boundaries, and frozen selection state.
#### Done condition
Track 12 has a durable recommendation.
### Task 8: Documentation, Repository Contracts, and Independent Verification
#### Allowed files or subsystem
README, SECURITY, AGENTS, CONTRIBUTING, architecture, governance, discovery, provenance, operations, workflows, tests, and complete diff.
#### Required behavior
Document:
- discovery method;
- source authority;
- landscape;
- exclusions;
- response-contract evidence;
- resource estimates;
- shortlist;
- recommendation;
- acquisition-review boundary;
- frozen historical authority.
Update Repository Contracts.
CI remains artifact-free, network-free, and inference-free. CI validates committed records only.
A fresh verifier must confirm:
- sources support claims;
- revisions and licenses are accurate;
- estimates reproduce;
- mandatory exclusions precede scoring;
- ranking is deterministic;
- at most one finalist is recommended;
- no acquisition or execution authority exists;
- historical candidate remains unchanged;
- no project file changed during verification.
#### Tests
Run every command in Verification.
#### Done condition
Track 12 is ready for Principal Architect review.
## Out of Scope
Track 12 must not:
- download candidate or runtime payloads;
- clone model repositories;
- accept gated access;
- call hosted inference;
- execute a candidate;
- convert or quantize;
- install a dependency;
- create external caches;
- create acquisition, execution, measurement, or cleanup plans;
- create plan digests, approvals, or result roots;
- mutate or delete historical artifacts;
- reconsider the historical candidate;
- select a production candidate;
- integrate with PatchPilot;
- authorize shadow mode;
- change GitHub settings;
- publish, release, or deploy.
## Stop Conditions
Stop and report if:
1. Specification parent differs from `origin/main`.
2. Working tree contains unrelated changes.
3. Track 11A is not merged.
4. Governance version or applicability differs.
5. Future-discovery prerequisites fail.
6. Historical candidate authority would change.
7. Research requires private or gated data acceptance.
8. A high-ranked candidate lacks compatible license evidence.
9. Immutable identity cannot be established.
10. Structured-output classification depends only on hosted provider enforcement.
11. Finalist eligibility depends primarily on a community conversion.
12. Resource feasibility cannot be bounded.
13. Remote-code or network-at-load requirements remain unresolved.
14. A safe recommendation requires downloading artifacts.
15. A sibling repository must be inspected.
16. Work cannot fit in one pull-request-sized branch.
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
- every Track 12 schema validation;
- every Track 12 record validation;
- source-register completeness tests;
- official-source classification tests;
- immutable-revision tests;
- license-outcome tests;
- candidate-identity normalization tests;
- landscape-bound tests;
- historical-exclusion tests;
- structured-output classification tests;
- provider-versus-model evidence tests;
- pre-acquisition outcome tests;
- tokenizer and template tests;
- remote-code tests;
- artifact-format tests;
- runtime-reuse tests;
- conversion-boundary tests;
- artifact-size calculation tests;
- memory-estimate tests;
- context and output tests;
- mandatory-exclusion tests;
- null-score tests;
- deterministic-ranking tests;
- shortlist-bound tests;
- one-finalist tests;
- no-finalist tests;
- acquisition-authority prohibition tests;
- no-download tests;
- no-execution tests;
- no-candidate-selection tests;
- documentation and relative-link checks;
- prohibited-artifact scan;
- dependency and lockfile check;
- `git diff --check`;
- `git status --short --branch`.
Also confirm:
- no model or runtime payload was downloaded;
- no repository was cloned;
- no gated terms were accepted;
- no hosted inference was called;
- no conversion or quantization occurred;
- no dependency was installed outside frozen sync;
- no external cache or result root was created;
- no plan, digest, or approval was created;
- no historical artifact changed;
- historical candidate remained closed and execution-ineligible;
- `selectionOutcome` remains `no-selection`;
- `calibrationStatus` remains `not-approved`;
- `comparisonWinner` remains null;
- `productionReady` remains false;
- no publication, release, or deployment occurred.
## Handoff Requirements
Return:
1. Outcome
2. Base commit, branch, and working-tree state
3. Multi-agent execution summary
4. Governance baseline
5. Discovery-session authority
6. Research date and method
7. Official source register
8. Candidate landscape
9. Historical candidate exclusion
10. Candidate identities and immutable revisions
11. License outcomes
12. Provenance outcomes
13. Tokenizer and template outcomes
14. Structured-output evidence classifications
15. Pre-acquisition response-contract outcomes
16. Official artifact availability
17. Runtime compatibility
18. Remote-code and network requirements
19. Conversion and quantization requirements
20. Parameter and context evidence
21. Artifact-size estimates
22. Resident-memory estimates
23. Mandatory eligibility outcomes
24. Exclusions
25. Discovery scores
26. Shortlist
27. Finalist recommendation or no-finalist decision
28. Acquisition-review prerequisites
29. Files changed
30. Dependency and lockfile impact
31. Every verification command and result
32. CI changes
33. Independent verification
34. Scope compliance
35. Residual risks
36. Exact next recommendation
37. Proposed Conventional Commit
38. Proposed PR title and summary
39. Required post-merge steps
Final verdict must be exactly one of:
- `ONE FINALIST RECOMMENDED FOR ACQUISITION REVIEW`
- `NO FINALIST RECOMMENDED`
- `FURTHER OFFICIAL EVIDENCE REQUIRED`
- `CANDIDATE DISCOVERY PAUSED`
- `BLOCKED BY UNRESOLVED AUTHORITY`
Explicitly confirm:
- no model or runtime payload was downloaded;
- no repository was cloned;
- no gated terms were accepted;
- no hosted inference occurred;
- no candidate execution occurred;
- no conversion or quantization occurred;
- no acquisition, execution, or cleanup plan was created;
- no plan digest, approval, cache, or result root was created;
- no historical artifact or candidate authority changed;
- no candidate selection occurred;
- no PatchPilot integration occurred;
- no automatic Git action occurred;
- no GitHub setting changed;
- no package was published;
- no release or deployment occurred;
- calibration remains `not-approved`;
- comparison winner remains null;
- `productionReady` remains false.
End with exactly one:
`INTELLIGENCE TRACK 12 READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`
or:
`INTELLIGENCE TRACK 12 BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
