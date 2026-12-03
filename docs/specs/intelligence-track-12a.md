Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.
# Intelligence Track 12A: SmolLM3 q4 Acquisition Review
## Identity
- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12A
- **Mission:** Determine whether the exact pinned `HuggingFaceTB/SmolLM3-3B-ONNX` q4 identity has sufficient official manifest, license, tokenizer, template, graph, runtime, network-delivery, storage, and resource evidence to justify preparation of a later operator-controlled acquisition plan, without downloading model payloads, installing a runtime, loading the graph, or executing inference.
- **Base commit:** The parent of the specification-only commit introducing this file. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.
- **Expected repository state:** Track 12 merged; one q4 ONNX finalist recommended for acquisition review; exact revision pinned; acquisition unauthorized; empirical schema screen not passed; runtime-version compatibility unverified; historical candidate closed and execution-ineligible; selection `no-selection`; calibration `not-approved`; comparison winner null; `productionReady` false.
- **Branch:** `docs/intelligence-track-12a-acquisition-review`
- **Change type:** Review-only pinned-revision manifest analysis, license and provenance verification, tokenizer/template review, zero-payload ONNX metadata analysis, runtime-compatibility assessment, transfer-boundary design, storage and memory-risk analysis, acquisition proportionality, closed schemas, deterministic validators, tests, documentation, and Repository Contracts integration. No payload transfer, installation, conversion, loading, execution, cache mutation, selection, integration, release, or deployment.
- **Commit policy:** One Conventional Commit after Principal Architect review.
- **Recommended commit:** `docs(evals): review SmolLM3 q4 acquisition readiness`
- **Automatic Git actions:** Cursor must not commit, push, create a pull request, merge, alter Git history, change GitHub settings, download model or runtime payloads, clone model repositories, accept gated terms, create a quarantine attempt, create an acquisition or execution plan, create a plan digest, create operator approval, create an external result root, publish, release, or deploy.
## Architectural Outcome
Track 12A must answer:
> Is the exact pinned q4 ONNX candidate-artifact identity sufficiently bounded and evidenced to justify a later controlled acquisition-plan Session?
Track 12A must determine:
1. The exact required file inventory at the approved immutable revision.
2. Which files are model payloads and which are bounded metadata or text files.
3. The exact published byte size for every required file.
4. Which files have authoritative upstream SHA-256 identities.
5. Where upstream digests are absent and local SHA-256 verification will be mandatory.
6. Whether the q4 artifact is publisher-maintained at the pinned revision.
7. Whether the Apache 2.0 license and any notice obligations apply consistently to the graph, external data, tokenizer, template, and configuration.
8. Whether tokenizer and template files are co-revisioned with the selected graph.
9. Whether `trust_remote_code`, repository Python modules, custom kernels, custom operators, or provider plugins appear necessary.
10. The authoritative ONNX graph’s opset, external-data references, inputs, outputs, tensor types, quantization operators, KV-cache behavior, and execution-provider requirements to the extent discoverable without payload transfer.
11. Whether compatibility with the existing verified ONNX Runtime `v1.31.1` is supported, plausible but requiring load proof, or unsupported.
12. The exact logical artifact budget.
13. The transfer, quarantine, verification, promotion, evidence, and free-space budgets.
14. The refined resident-memory risk at 4,096 and 8,192 tokens.
15. The authoritative initial hosts and expected delivery/redirect hosts.
16. Whether zero-payload redirect discovery can safely bound a later transfer.
17. Whether a future controlled acquisition remains proportionate.
18. Whether a later immutable acquisition-plan Session should be authorized in principle.
Track 12A must end with exactly one disposition:
- `controlled-acquisition-planning-authorized-in-principle`;
- `further-official-evidence-required`;
- `new-runtime-review-required`;
- `candidate-artifact-ineligible`;
- `blocked-by-unresolved-authority`.
Track 12A must not create the acquisition plan or authorize transfer.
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
- every current architecture, governance, discovery, provenance, operations, authorization, defect, closeout, readiness, disposition, and implementation-review document;
- every current JSON Schema;
- artifact-cache, quarantine, verification, rejection, promotion, recovery, cleanup, and retention authority;
- immutable result-storage authority;
- network, redirect, transfer, no-overwrite, and expected-inventory authority;
- hardened execution and external-runtime authority;
- Track 7 through Track 12 records and specifications;
- Track 12 source register, landscape, exclusions, shortlist, finalist recommendation, acquisition prerequisites, and implementation review;
- `response-contract-governance-1.0.0`;
- current CLI commands and tests;
- synchronized protected-CI evidence from `main`.
Do not inspect or modify `patchpilot` or `neural-from-scratch`.
Track 12A may inspect public official metadata and bounded official text files. Queries must not contain tenant data, private repository information, secrets, unpublished product details, local paths, or historical raw candidate outputs.
## Authorized Candidate-Artifact Identity
Track 12A must remain bound to exactly:
- **Publisher:** `HuggingFaceTB`
- **Repository:** `HuggingFaceTB/SmolLM3-3B-ONNX`
- **Immutable revision:** `583cadea149c60c0a737786f61ace5775e165d99`
- **Precision:** `q4`
- **Format:** `onnx`
- **Graph:** `onnx/model_q4.onnx`
- **External data:** `onnx/model_q4.onnx_data`
- **Discovery score:** `94`
- **Pre-acquisition response-contract outcome:** `requires-empirical-screening`
- **Acquisition authorized:** false
- **Empirical screen passed:** false
- **Selected:** false
- **Weighted score:** null
- **Selection outcome:** `no-selection`
- **Production ready:** false
The q4 artifact identity is distinct from fp16, fp32, q4f16, int8, uint8, bnb4, and source-weight identities.
No evidence may be substituted across those identities.
## Historical Authority Baseline
Track 12A must preserve:
### Track 12 discovery
- Discovery disposition:
  `one-finalist-recommended-for-acquisition-review`
- Recommended finalists: one
- Recommended artifact: q4 ONNX
- Runtime compatibility:
  unverified against the pinned runtime
- Plan digest:
  `not-issued`
- Operator approval:
  `not-issued`
- Acquisition attempt:
  `not-created`
- External cache mutation:
  false
- Candidate execution:
  false
### Track 11A governance
- Governance version:
  `response-contract-governance-1.0.0`
- Future candidates must pass the mandatory empirical schema screen.
- Official structured-output evidence does not establish an empirical pass.
- Six of six responses must be schema-valid.
- One fully attributed candidate-output schema failure is mandatory failure.
### Previous candidate
The previous immutable candidate remains:
- `candidate-rejection-withheld`;
- nonqualifying;
- unscored;
- unselected;
- execution-ineligible;
- retained temporarily;
- disposition-frozen.
Track 12A must not alter or access its payload.
## Invariants
### Review-only Session
Track 12A must not:
- download `onnx/model_q4.onnx`;
- download `onnx/model_q4.onnx_data`;
- download another ONNX graph, external-data file, weight file, archive, or runtime;
- clone the model repository;
- use `git lfs pull`;
- use `huggingface_hub` payload download functions;
- accept gated terms;
- create a transport attempt;
- create a quarantine or verified-candidate root;
- install a runtime or dependency;
- load the ONNX graph;
- create an ONNX Runtime session;
- call `Run`;
- submit prompts to hosted inference;
- convert or quantize;
- create an acquisition, execution, measurement, or cleanup plan;
- create a plan digest, operator approval, or result root.
### Permitted metadata operations
Track 12A may:
- retrieve repository metadata through public official HTTP APIs or HTML;
- inspect immutable-revision directory listings;
- inspect HTTP headers;
- issue `HEAD` requests where supported;
- perform bounded `GET` requests only for approved metadata or text files;
- inspect Git LFS or Xet pointer metadata;
- inspect official license, model card, JSON configuration, tokenizer configuration, special-token configuration, generation configuration, and template text;
- inspect official commit and discussion history;
- perform zero-payload redirect discovery;
- calculate deterministic budgets and estimates.
A metadata request must not save model payload bytes.
### Bounded metadata-file policy
The permitted bounded text/metadata file classes are:
- `README.md`;
- `LICENSE`;
- `NOTICE` or equivalent;
- `.gitattributes`;
- `config.json`;
- `generation_config.json`;
- `tokenizer_config.json`;
- `special_tokens_map.json`;
- `chat_template.jinja`;
- Git LFS/Xet pointer metadata;
- official repository API metadata.
`tokenizer.json` must not be downloaded in Track 12A if its published size exceeds the committed metadata ceiling.
The default per-file metadata ceiling is:
```text
1,048,576 bytes
```
A higher ceiling requires explicit committed justification before retrieval.
The total Track 12A metadata-download ceiling is:
```text
8,388,608 bytes
```
Downloaded metadata must remain outside Git unless its bounded contents are represented through approved evidence records or short necessary excerpts.
### Pinned revision only
All authoritative evidence must reference:
`583cadea149c60c0a737786f61ace5775e165d99`
Mutable `main` may be inspected only for drift awareness.
`main` must not supply authoritative acquisition identity, file content, license state, tokenizer state, template state, graph state, or digest identity.
Later changes to templates or response parsing must be recorded as drift and must not be silently applied to the pinned candidate.
### Exact required inventory
Track 12A must determine the minimal required inventory for offline q4 inference.
The review must evaluate at least:
- `onnx/model_q4.onnx`;
- `onnx/model_q4.onnx_data`;
- `config.json`;
- `generation_config.json`;
- `tokenizer.json`;
- `tokenizer_config.json`;
- `special_tokens_map.json`;
- `chat_template.jinja`;
- `README.md`;
- `LICENSE`;
- `NOTICE`, if present;
- `.gitattributes`, where needed to interpret delivery metadata.
Every proposed file must be classified:
- `required-runtime-payload`;
- `required-tokenizer-payload`;
- `required-configuration`;
- `required-template`;
- `required-license-or-notice`;
- `optional-documentation`;
- `not-required`;
- `unresolved`.
No unlisted file may be transferred in a later acquisition attempt without a new reviewed plan identity.
### Published file identity
For every required file, record:
- repository-relative path;
- pinned revision;
- published byte size;
- delivery mechanism;
- authoritative digest type and value, if published;
- Git LFS object identity, if present;
- Xet identity, if present;
- expected content type;
- expected initial host;
- expected redirect/delivery host class;
- local SHA-256 required;
- overwrite policy;
- uncertainty.
An upstream Git LFS SHA-256 may serve as an expected payload identity only when official evidence proves that it represents the delivered file bytes.
Where no authoritative SHA-256 exists:
- expected size remains binding;
- local streaming SHA-256 after transfer is mandatory;
- the absence of an upstream digest is an explicit residual;
- promotion must remain blocked until local verification, inventory closure, and sealing succeed.
### License and notice authority
Track 12A must verify at the pinned revision:
- repository license metadata;
- license-file identity and text;
- whether Apache 2.0 applies to the q4 artifact;
- whether tokenizer or template components introduce different terms;
- whether quantization introduces additional notice or attribution requirements;
- redistribution and derivative-work requirements;
- notice preservation requirements;
- whether the repository is gated;
- whether an acceptable-use policy applies.
Permitted outcomes:
- `compatible`;
- `conditionally-compatible`;
- `incompatible`;
- `unresolved`.
Only `compatible` supports controlled-acquisition planning.
### Publisher maintenance
The q4 artifact must be classified as:
- `publisher-maintained`;
- `officially-maintained-third-party-export`;
- `community-conversion`;
- `unresolved`.
The classification must be based on official repository ownership, commit authorship, model-card statements, and exact artifact provenance.
### Tokenizer and template co-revision
Track 12A must establish:
- tokenizer file inventory;
- tokenizer type;
- special-token IDs;
- EOS token ID;
- BOS behavior;
- padding behavior;
- tokenizer configuration identity;
- chat-template location;
- chat-template digest or future local-digest requirement;
- whether `tokenizer_config.json` embeds the same template;
- whether embedded and standalone templates agree;
- whether the template requires unsupported Jinja functions;
- whether the template requires current date or nondeterministic state;
- whether `/think` and `/no_think` modes affect protocol identity;
- whether tool-call or response-template behavior exists at the pinned revision;
- whether `trust_remote_code` is required;
- whether publisher Python modules are required;
- whether bounded synthetic rendering can occur without model loading.
Any template conflict, mutable dependency, remote-code requirement, or unsupported rendering construct blocks acquisition planning until resolved.
### Mutable-template drift
Track 12A must record any known difference between the pinned revision and current `main`, including:
- chat-template changes;
- tokenizer configuration changes;
- response-template additions;
- response-parsing changes;
- tool-call formatting changes.
Mutable drift must not alter the pinned protocol identity.
A later acquisition plan must bind exact pinned template bytes and reject the mutable version.
### ONNX graph evidence
Track 12A must attempt to determine, without downloading the graph payload:
- ONNX opset;
- graph input names;
- graph output names;
- input tensor types;
- output tensor types;
- external-data filenames;
- external-data path behavior;
- external-data count;
- relative-path confinement;
- quantization representation;
- quantization operators;
- attention and position inputs;
- KV-cache input/output names;
- KV-cache rank and dtype;
- logits output;
- dynamic axes;
- custom domains;
- custom operators;
- required execution providers;
- model metadata;
- whether a single graph is sufficient.
Every unavailable fact must remain `unresolved`.
Track 12A must not infer exact graph metadata merely from a code example or another precision variant.
### Metadata sufficiency boundary
If graph-level facts cannot be established without downloading `model_q4.onnx`, Track 12A must classify them as unresolved.
Track 12A may still recommend controlled acquisition planning when:
- the graph is an approved payload in the future plan;
- the acquisition plan requires no-Run quarantine graph inspection before promotion;
- runtime compatibility remains unverified;
- every unresolved graph property becomes an explicit pre-promotion stop condition.
Track 12A must not falsely mark runtime compatibility verified.
### Runtime compatibility decision
Classify compatibility with the existing verified:
```text
ONNX Runtime v1.31.1
CPUExecutionProvider
```
as exactly one of:
- `supported`;
- `plausible-requires-load-proof`;
- `new-runtime-required`;
- `custom-operator-required`;
- `conflicting`;
- `insufficient-evidence`.
Definitions:
#### `supported`
Use only when official evidence binds the exact pinned q4 graph to the exact runtime version, CPU provider, required operators, and tensor interface.
#### `plausible-requires-load-proof`
Use when:
- official materials demonstrate ordinary ONNX Runtime loading;
- no custom provider or operator is identified;
- the expected graph falls within known ONNX Runtime capabilities;
- exact pinned-version compatibility remains unobserved;
- a later controlled no-Run load proof is required.
#### `new-runtime-required`
Use when official evidence requires a runtime outside the currently verified runtime authority.
#### `custom-operator-required`
Use when graph loading depends on custom operators, plugins, or provider libraries outside existing authority.
#### `conflicting`
Use when official sources materially disagree.
#### `insufficient-evidence`
Use when required facts cannot be bounded safely.
Only `supported` or `plausible-requires-load-proof` may support later controlled acquisition planning.
### Existing runtime reuse
Retaining the existing verified runtime is preferred only when:
- compatibility is `supported` or `plausible-requires-load-proof`;
- no new provider library is indicated;
- no custom operator is indicated;
- dependency closure remains independently verifiable;
- a later Track authorizes a no-Run load proof.
Track 12A must not mutate, replace, or delete the existing verified runtime.
### Zero-payload redirect discovery
Track 12A may inspect delivery routing only when:
- the initial URL is canonical and pinned to the immutable revision;
- the method is `HEAD`, or a bounded request guaranteed not to persist body bytes;
- redirect following is disabled initially;
- every redirect hop is recorded;
- credentials and temporary query parameters are redacted from committed records;
- no response body is stored;
- total redirect count is bounded;
- only HTTPS is permitted;
- no authentication token is used;
- no cookie is persisted.
Record:
- initial host;
- HTTP status;
- redirect host class;
- redirect count;
- content-length, when reliable;
- content type;
- range support;
- ETag or digest header, where present;
- URL-expiry behavior;
- unresolved delivery risks.
### Future network allowlist
A later acquisition plan must use an artifact-specific, session-scoped allowlist containing only:
- the official repository host;
- verified delivery hosts observed during preflight;
- any required certificate or DNS infrastructure already allowed by the hardened acquisition profile.
Do not commit temporary signed URLs.
Unexpected hosts, redirect loops, HTTP downgrade, missing content length, identity mismatch, or unbounded redirects must stop the later transfer.
### Exact storage budget
Track 12A must calculate at least:
```text
requiredLogicalBytes =
sum(required file published sizes)
quarantinePeakBytes =
requiredLogicalBytes
+ metadataAndSealBytes
+ transferTemporaryBytes
verifiedSteadyStateBytes =
requiredLogicalBytes
+ verifiedMetadataBytes
+ sealBytes
transitionPeakBytes =
quarantinePeakBytes
+ retainedVerifiedCandidateBytes
+ retainedRuntimeBytes
+ safetyMarginBytes
```
Because atomic same-filesystem promotion may rename rather than duplicate the candidate payload, Track 12A must distinguish rename-based peak from copy-based peak.
Copy fallback remains prohibited.
The candidate inventory must remain below:
```text
8,589,934,592 bytes
```
The later transfer must also satisfy the repository’s committed free-space and reserve policy.
### Storage pressure from the historical candidate
Track 12A must include the retained historical candidate and runtime in free-space analysis, but must not delete either.
If available capacity cannot support one unique quarantine attempt plus existing retained payloads and evidence reserves, the disposition must be:
- `further-official-evidence-required`; or
- a recommendation for a separate cleanup Session before acquisition planning.
Track 12A must not silently assume cleanup.
### Memory-risk estimate
Track 12A must refine:
```text
estimatedResidentPeak =
q4WeightResidency
+ graphAndRuntimeOverhead
+ kvCacheAtTargetContext
+ executionBuffers
+ tokenizerAndPromptState
+ allocatorMargin
```
For 4,096 and 8,192 tokens, record:
- formula;
- architecture assumptions;
- head count;
- KV head count;
- head dimension;
- layer count;
- cache dtype;
- batch size;
- sequence length;
- weight-residency estimate;
- graph/runtime estimate;
- execution-buffer estimate;
- allocator margin;
- lower and upper bound;
- confidence;
- evidence gaps.
Do not assume q4 file size equals resident weight size.
Do not assume KV-cache dtype from weight precision.
Classify each context:
- `plausibly-within-ceiling`;
- `borderline`;
- `likely-exceeds-ceiling`;
- `insufficient-evidence`.
The ceiling remains:
```text
12,884,901,888 bytes
```
A later load and memory proof remains mandatory.
### Acquisition proportionality
Track 12A must assess:
- official artifact readiness;
- legal clarity;
- manifest completeness;
- digest availability;
- tokenizer/template determinism;
- graph uncertainty;
- runtime risk;
- storage risk;
- memory risk;
- network-delivery risk;
- empirical-screen value;
- expected engineering cost;
- opportunity cost;
- retained historical storage pressure.
Use closed categorical values.
### Acquisition-readiness decision
#### `controlled-acquisition-planning-authorized-in-principle`
Use only when:
- candidate identity is exact and immutable;
- license outcome is compatible;
- required inventory is bounded;
- graph and external-data delivery paths are official;
- tokenizer and template are available at the same revision;
- no remote code is required;
- no material source conflict remains;
- logical artifact size is within ceiling;
- transition storage is feasible or has an explicit cleanup prerequisite;
- memory is plausibly within the ceiling or explicitly measurement-risk bounded;
- runtime compatibility is `supported` or `plausible-requires-load-proof`;
- future transfer and verification stop conditions can be specified.
This authorizes only a later acquisition-plan Session.
#### `further-official-evidence-required`
Use when a consequential official fact remains unavailable but might be resolved without changing runtime authority.
#### `new-runtime-review-required`
Use when the artifact appears to require a runtime outside current authority.
#### `candidate-artifact-ineligible`
Use when license, artifact size, remote code, custom operators, provenance, or resource limits fail.
#### `blocked-by-unresolved-authority`
Use when the governing authority conflicts or cannot be reconciled.
### Future acquisition boundary
If planning is authorized in principle, a later Session must separately define:
- exact expected inventory;
- exact published sizes;
- expected upstream digests where available;
- local SHA-256 requirements;
- transfer hosts and redirects;
- timeout and retry rules;
- unique quarantine root;
- expected logical bytes;
- free-space floor;
- overwrite refusal;
- streaming transfer;
- per-file transfer limits;
- no-extract handling where applicable;
- graph external-data confinement;
- verification seal;
- rejection behavior;
- same-filesystem atomic no-replace promotion;
- crash recovery;
- cleanup;
- operator checkpoint before payload transfer;
- no-Run graph inspection;
- no-Run runtime load proof;
- later mandatory empirical schema screen.
Track 12A must not generate that plan.
### Frozen authority
Track 12A must preserve:
- acquisition authorized false;
- candidate selected false;
- empirical screen passed false;
- weighted score null;
- selection outcome `no-selection`;
- calibration `not-approved`;
- comparison winner null;
- `productionReady` false;
- historical cleanup authorization `not-authorized`.
## Assumed Repository State
Before research or editing, Cursor must prove:
- repository root is `patchpilot-intelligence-evals`;
- local `main` equals `origin/main`;
- Track 12 is merged;
- specification-only commit parent equals `origin/main`;
- working tree is clean after the specification commit;
- protected checks pass on synchronized `main`;
- Track 12 implementation-review digest validates;
- discovery disposition remains one finalist recommended;
- exact q4 identity remains unchanged;
- acquisition remains unauthorized;
- empirical screen remains not passed;
- runtime compatibility remains unverified;
- Track 11A governance remains active and unchanged;
- historical candidate remains closed and execution-ineligible;
- retained external artifacts remain unchanged;
- no candidate or runtime payload exists in Git;
- no project runtime dependency exists;
- no acquisition plan, approval, quarantine attempt, cache mutation, or result root exists;
- calibration remains not approved;
- comparison winner remains null;
- `productionReady` remains false;
- no sibling repository is nested in the Git tree.
If any material assumption is false, stop.
## Allowed Change Surface
Permitted:
- `docs/specs/intelligence-track-12a.md`;
- acquisition-readiness architecture;
- pinned-revision inventory records;
- bounded metadata evidence;
- license and notice analysis;
- tokenizer and template review;
- graph-metadata availability analysis;
- runtime-compatibility assessment;
- zero-payload network-delivery evidence;
- storage and memory-risk estimates;
- acquisition proportionality;
- acquisition-planning authorization or withholding;
- closed schemas;
- deterministic validators;
- synthetic decision tests;
- CLI validation commands;
- Repository Contracts updates;
- README, SECURITY, AGENTS, CONTRIBUTING, architecture, governance, discovery, provenance, operations, and review documentation.
Not permitted:
- graph, external-data, tokenizer-payload, model, or runtime download;
- repository clone;
- gated-access acceptance;
- hosted inference;
- conversion or quantization;
- runtime or dependency installation;
- graph loading;
- inference;
- cache, quarantine, verified-root, or result-root creation;
- acquisition, execution, measurement, or cleanup plan;
- plan digest;
- operator approval;
- historical-artifact mutation;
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
│   ├── pinned-artifact-acquisition-readiness.md
│   ├── zero-payload-delivery-discovery.md
│   └── acquisition-resource-risk.md
├── discovery/
│   ├── track12a-pinned-inventory.md
│   ├── track12a-license-review.md
│   ├── track12a-runtime-compatibility.md
│   └── track12a-resource-analysis.md
├── operations/
│   └── future-smollm3-acquisition-prerequisites.md
├── provenance/
│   └── track12a-acquisition-review.md
└── specs/
	└── intelligence-track-12a.md
schemas/
├── pinned-artifact-inventory.schema.json
├── pinned-license-review.schema.json
├── tokenizer-template-review.schema.json
├── graph-metadata-review.schema.json
├── runtime-compatibility-review.schema.json
├── zero-payload-delivery-review.schema.json
├── acquisition-resource-budget.schema.json
├── acquisition-proportionality.schema.json
└── acquisition-planning-readiness.schema.json
candidates/
├── discovery/
│   ├── pinned-artifact-inventory.json
│   ├── pinned-license-review.json
│   ├── tokenizer-template-review.json
│   ├── graph-metadata-review.json
│   ├── runtime-compatibility-review.json
│   ├── zero-payload-delivery-review.json
│   ├── acquisition-resource-budget.json
│   └── acquisition-proportionality.json
└── authorization/
	└── acquisition-planning-readiness.json
src/patchpilot_intelligence_evals/
├── pinned_artifact_inventory.py
├── pinned_license_review.py
├── tokenizer_template_review.py
├── graph_metadata_review.py
├── runtime_compatibility_review.py
├── zero_payload_delivery_review.py
├── acquisition_resource_budget.py
├── acquisition_proportionality.py
└── acquisition_planning_readiness.py
tests/
├── test_pinned_artifact_inventory.py
├── test_pinned_license_review.py
├── test_tokenizer_template_review.py
├── test_graph_metadata_review.py
├── test_runtime_compatibility_review.py
├── test_zero_payload_delivery_review.py
├── test_acquisition_resource_budget.py
├── test_acquisition_proportionality.py
└── test_acquisition_planning_readiness.py
```
Exact filenames may differ only to follow established repository conventions.
Do not create empty placeholders.
## Required Structured Records
Create closed, versioned schemas and records for:
1. pinned artifact inventory;
2. pinned license review;
3. tokenizer and template review;
4. graph metadata review;
5. runtime compatibility review;
6. zero-payload delivery review;
7. acquisition resource budget;
8. acquisition proportionality;
9. acquisition-planning readiness.
Every schema must:
- have a stable ID and explicit version;
- use `additionalProperties: false`;
- identify the exact publisher, repository, revision, precision, and format;
- distinguish required payloads from permitted metadata;
- identify published sizes and digest authority;
- distinguish observed metadata from estimates;
- represent license outcome;
- represent tokenizer/template co-revision;
- represent graph metadata availability and unresolved fields;
- represent runtime compatibility classification;
- represent redirect hosts without temporary credentials;
- represent storage formulas and free-space requirements;
- represent memory estimates and uncertainty;
- represent readiness and stop conditions;
- prohibit payload contents;
- prohibit temporary signed URLs;
- prohibit local absolute paths;
- prohibit secrets and host identity;
- prohibit acquisition instructions;
- prohibit plan digests and operator approvals;
- prohibit claiming runtime verification without evidence;
- preserve `acquisitionAuthorized: false`;
- preserve `empiricalScreenPassed: false`;
- preserve `selectionOutcome: no-selection`;
- preserve `calibrationStatus: not-approved`;
- preserve `comparisonWinner: null`;
- preserve `productionReady: false`.
## Research Method
### Official source hierarchy
Use:
1. the exact pinned official repository revision;
2. official repository API metadata;
3. official Git LFS or Xet metadata;
4. official license and model card;
5. official ONNX Runtime documentation;
6. official <Organization>Hugging Face</Organization> delivery documentation;
7. standards or primary technical documentation.
Do not use mirrors or community repositories as authority.
### Claim capture
For every consequential claim, record:
- canonical source;
- pinned revision;
- retrieval date;
- source owner;
- title;
- supported claim;
- source class;
- observed or estimated status;
- mutable drift status;
- conflict status;
- evidence limitation.
### Zero-payload proof
For every large payload, prove that Track 12A retained:
```text
payload bytes saved:
  0
quarantine attempt created:
  false
cache root created:
  false
graph loaded:
  false
model session created:
  false
Run invoked:
  false
```
### Calculation reproducibility
Every size and memory calculation must be reproducible through committed deterministic functions and tests.
No synthetic or guessed value may be represented as observed.
## Multi-Agent Execution Model
Cursor Plan is the parent Track 12A acquisition-review orchestrator.
Use Grok 4.7 Extra High for:
- source authority;
- immutable inventory;
- license interpretation;
- tokenizer/template identity;
- graph metadata;
- runtime compatibility;
- network-delivery boundaries;
- storage and memory risk;
- acquisition proportionality;
- readiness;
- conflict resolution;
- independent verification.
Delegate read-only work to:
### Agent 1: Pinned inventory specialist
Owns exact file inventory, published sizes, LFS/Xet identities, required-file classification, and manifest closure.
### Agent 2: License and provenance specialist
Owns repository ownership, pinned license, notices, component terms, quantization provenance, and compatibility.
### Agent 3: Tokenizer and template specialist
Owns tokenizer inventory, special tokens, template identity, template drift, deterministic rendering, remote-code review, and co-revision.
### Agent 4: Graph and runtime specialist
Owns available graph metadata, external-data behavior, operators, providers, tensor interface, runtime compatibility, and no-Run load-proof prerequisites.
### Agent 5: Delivery and resource specialist
Owns zero-payload redirects, host classes, size headers, storage arithmetic, retained-artifact pressure, memory estimates, and uncertainty.
### Agent 6: Proportionality and readiness specialist
Owns residuals, decision logic, acquisition-planning readiness, stop conditions, and exact next recommendation.
### Agent 7: Independent verifier
Runs after implementation.
Must not own inventory, licensing, template review, graph/runtime review, delivery/resource analysis, or readiness.
### Coordination Rules
The parent must:
- download no payload;
- assign exclusive file ownership;
- require exact pinned-revision evidence;
- separate facts from estimates;
- keep mutable drift nonauthoritative;
- stop on material license or identity conflict;
- integrate centrally;
- commission a fresh independent verifier.
## Ordered Execution Plan
### Task 1: Verify Track 12 Authority
Confirm synchronized Git state, Track 12 review identity, exact finalist identity, frozen authority, historical candidate state, and absence of acquisition artifacts.
Done when the baseline is proven without payload retrieval.
### Task 2: Build the Pinned Inventory and License Review
Inspect official pinned metadata and bounded approved text files.
Produce exact required-file classification, published sizes, available identities, license outcome, notices, provenance, and unresolved fields.
Done when the proposed inventory is closed or explicitly unresolved.
### Task 3: Review Tokenizer and Template Co-Revision
Inspect tokenizer/configuration metadata and exact template evidence.
Classify template drift, remote-code need, deterministic rendering, special-token behavior, and co-revision status.
Done when template and tokenizer readiness are decision-grade or blocked.
### Task 4: Review Graph Metadata and Runtime Compatibility
Capture every graph property available without payload transfer.
Classify unresolved graph facts and compatibility with ONNX Runtime `v1.31.1` CPU provider.
Do not load the graph.
Done when compatibility is classified using the closed vocabulary.
### Task 5: Review Zero-Payload Delivery and Storage Budget
Inspect bounded HTTP metadata and routing without retaining payload bodies.
Calculate required logical bytes, transition peak, quarantine budget, retained-artifact pressure, and reserve requirements.
Done when a future transfer boundary is reproducible.
### Task 6: Refine Memory Risk
Use official architecture/configuration metadata to estimate q4 residency and KV-cache behavior at 4,096 and 8,192 tokens.
Record ranges and uncertainty.
Done when each context receives a bounded classification.
### Task 7: Decide Acquisition Proportionality and Readiness
Apply the committed decision rules.
Produce one disposition and acquisition-planning prerequisites.
Do not create an acquisition plan.
Done when readiness is durable and authority remains frozen.
### Task 8: Documentation, Repository Contracts, and Independent Verification
Update documentation, CLI validators, deterministic tests, and Repository Contracts.
CI must remain network-free, artifact-free, and inference-free.
A fresh verifier must confirm official-source support, zero payload retrieval, reproducible arithmetic, correct runtime classification, no operational authority, unchanged historical evidence, and unchanged worktree during verification.
Done when Track 12A is ready for Principal Architect review.
## Out of Scope
Track 12A must not:
- download a model, tokenizer payload, graph, external data, or runtime;
- clone the model repository;
- accept gated terms;
- install dependencies beyond frozen sync;
- load an ONNX graph;
- create a model session;
- execute inference;
- convert or quantize;
- create an acquisition attempt, quarantine root, verified root, cache, or result root;
- create a plan digest or operator approval;
- mutate or delete historical artifacts;
- select the candidate;
- integrate with PatchPilot;
- authorize shadow mode;
- modify GitHub settings;
- publish, release, or deploy.
## Stop Conditions
Stop if:
1. The specification parent differs from `origin/main`.
2. The working tree contains unrelated changes.
3. Track 12 is not merged.
4. The finalist identity differs.
5. Mutable `main` would be required as authority.
6. License compatibility is unresolved or conflicting.
7. Required inventory cannot be bounded.
8. A required file lacks official provenance.
9. Tokenizer/template co-revision cannot be established.
10. Remote code appears required.
11. Custom operators or providers appear required without review authority.
12. Runtime classification is conflicting.
13. Logical artifact size exceeds the ceiling.
14. Storage transition peak cannot be supported.
15. Safe redirect hosts cannot be bounded.
16. Review requires downloading a prohibited payload.
17. Historical artifacts would need mutation.
18. A sibling repository must be inspected.
19. Work cannot fit in one pull-request-sized branch.
## Verification
Pass requires:
- frozen dependency synchronization;
- Ruff format and lint;
- strict mypy;
- complete pytest;
- every merged Track validator;
- every Track 12A schema and record validator;
- Track 12 implementation-review validation;
- pinned-identity tests;
- inventory completeness tests;
- required-file classification tests;
- published-size tests;
- digest-authority tests;
- license and notice tests;
- tokenizer/template co-revision tests;
- template-drift tests;
- remote-code tests;
- graph-metadata availability tests;
- external-data confinement tests;
- runtime-classification tests;
- custom-operator/provider tests;
- zero-payload tests;
- redirect-host tests;
- temporary-URL redaction tests;
- storage-budget tests;
- transition-peak tests;
- retained-artifact-pressure tests;
- memory-formula tests;
- 4,096-token classification tests;
- 8,192-token classification tests;
- proportionality tests;
- readiness tests;
- no-acquisition-authority tests;
- no-download tests;
- no-execution tests;
- documentation checks;
- prohibited-artifact scan;
- dependency and lockfile check;
- workflow-policy validation;
- dependency-architecture-policy validation;
- `git diff --check`;
- `git status --short --branch`.
Also confirm:
- zero model/runtime payload bytes were saved;
- no repository was cloned;
- no gated terms were accepted;
- no graph was loaded;
- no model session was created;
- no `Run` was invoked;
- no conversion or quantization occurred;
- no cache, quarantine, verified, or result root was created;
- no acquisition or execution plan was created;
- no plan digest or approval was issued;
- no historical artifact changed;
- `acquisitionAuthorized` remains false;
- `empiricalScreenPassed` remains false;
- `selectionOutcome` remains `no-selection`;
- `calibrationStatus` remains `not-approved`;
- `comparisonWinner` remains null;
- `productionReady` remains false.
## Handoff Requirements
Return:
1. Outcome
2. Base commit, branch, and working-tree state
3. Multi-agent execution summary
4. Track 12 authority baseline
5. Exact finalist identity
6. Pinned-revision source register
7. Required inventory
8. Published file sizes
9. Upstream digest availability
10. LFS/Xet identities
11. Local digest requirements
12. License and notice outcome
13. Publisher-maintenance classification
14. Tokenizer inventory
15. Special-token and EOS behavior
16. Template identity and drift
17. Remote-code assessment
18. Graph metadata available
19. Graph metadata unresolved
20. External-data assessment
21. Operators and providers
22. Runtime compatibility classification
23. Initial and delivery hosts
24. Redirect and header evidence
25. Zero-payload proof
26. Exact logical artifact budget
27. Transition storage peak
28. Retained-artifact pressure
29. 4,096-token memory estimate
30. 8,192-token memory estimate
31. Resource uncertainty
32. Acquisition proportionality
33. Readiness disposition
34. Future acquisition-plan prerequisites
35. Files changed
36. Dependency and lockfile impact
37. Every verification command and result
38. CI changes
39. Independent verification
40. Scope compliance
41. Residual risks
42. Exact next recommendation
43. Proposed Conventional Commit
44. Proposed PR title and summary
45. Required post-merge steps
Final verdict must be exactly one of:
- `CONTROLLED ACQUISITION PLANNING AUTHORIZED IN PRINCIPLE`
- `FURTHER OFFICIAL EVIDENCE REQUIRED`
- `NEW RUNTIME REVIEW REQUIRED`
- `CANDIDATE ARTIFACT INELIGIBLE`
- `BLOCKED BY UNRESOLVED AUTHORITY`
Explicitly confirm:
- no payload was downloaded;
- no repository was cloned;
- no gated terms were accepted;
- no graph was loaded;
- no candidate execution occurred;
- no conversion or quantization occurred;
- no acquisition or execution plan was created;
- no plan digest, approval, cache, quarantine root, verified root, or result root was created;
- no historical artifact changed;
- no candidate selection occurred;
- no PatchPilot integration occurred;
- no automatic Git action occurred;
- no GitHub setting changed;
- no publication, release, or deployment occurred;
- calibration remains `not-approved`;
- comparison winner remains null;
- `productionReady` remains false.
End with exactly one:
`INTELLIGENCE TRACK 12A READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`
or:
`INTELLIGENCE TRACK 12A BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
