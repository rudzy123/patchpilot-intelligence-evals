Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.
# Intelligence Track 12B: SmolLM3 Template Authority Resolution
## Identity
- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12B
- **Mission:** Resolve the authoritative publisher-template identity, deterministic rendering behavior, time-function policy, and pad-token conflict for the exact pinned `HuggingFaceTB/SmolLM3-3B-ONNX` q4 candidate without downloading model payloads, creating transfer authority, loading the graph, or executing inference.
- **Base commit:** The parent of the specification-only commit introducing this file. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.
- **Expected repository state:** Track 12A merged; acquisition readiness remains `further-official-evidence-required`; the deciding gate remains `template-conflict-and-unsupported-render`; exact q4 inventory, license, delivery, and storage evidence are bounded; runtime compatibility remains `plausible-requires-load-proof`; memory remains `insufficient-evidence`; acquisition, transfer, loading, and execution remain unauthorized.
- **Branch:** `docs/intelligence-track-12b-template-authority`
- **Change type:** Review-only, zero-payload template-authority resolution; pinned-byte comparison; publisher-precedence analysis; deterministic Jinja rendering; frozen-clock policy; special-token and pad-token authority; synthetic rendering fixtures; rendered-output identities; protocol-identity decision; acquisition-planning readiness update; schemas; validators; tests; documentation; and Repository Contracts integration.
- **Commit policy:** One Conventional Commit after Principal Architect review.
- **Recommended commit:** `docs(evals): resolve SmolLM3 template authority`
- **Automatic Git actions:** Cursor must not commit, push, create a pull request, merge, alter Git history, change GitHub settings, download model payloads, clone the model repository, accept gated terms, create a transfer or acquisition plan, create a plan digest, create operator approval, create a cache, quarantine root, verified root, or result root, load an ONNX graph, create a model session, call `Run`, publish, release, or deploy.
## Architectural Outcome
Track 12B must answer:
> Can one exact, publisher-grounded, deterministic prompt-rendering protocol be established for the pinned SmolLM3 q4 artifact without modifying publisher template semantics or creating acquisition authority?
Track 12B must determine:
1. Whether the embedded tokenizer template or standalone `chat_template.jinja` is authoritative at the pinned revision.
2. Whether official publisher evidence establishes precedence.
3. The exact byte-level difference between both representations.
4. Whether both representations render identical outputs for every committed synthetic fixture.
5. Whether the two-byte difference is identity-significant, rendering-significant, both, or neither.
6. Whether whitespace normalization is permitted.
7. Whether `strftime_now` is reached by the proposed authorized rendering path.
8. Whether a publisher-supported input path avoids `strftime_now`.
9. Whether deterministic frozen-clock injection is compatible with publisher semantics.
10. The exact clock value, timezone, locale, and formatting behavior if frozen-clock injection is adopted.
11. Whether frozen-clock injection creates a new PatchPilot-controlled protocol identity.
12. Whether `/think`, `/no_think`, and `/system_override` produce distinct protocol modes.
13. Which reasoning mode is authorized for the Finding Explanation Assistant.
14. Whether embedded and standalone templates use only the supported Jinja subset.
15. Whether tool-definition, tool-call, and tool-response paths are relevant to the authorized use case.
16. Whether the response-template support present on mutable `main` existed at the pinned revision.
17. Whether response parsing is part of the pinned protocol identity.
18. The authoritative EOS, BOS, and padding identities.
19. Whether the pad-token ID and token-string disagreement can be resolved.
20. Whether tokenizer and template evidence is sufficiently closed for later acquisition planning.
21. Whether acquisition planning may proceed in principle.
22. Whether a separately governed PatchPilot rendering override is required.
23. Whether the candidate artifact becomes ineligible because no deterministic protocol identity can be established.
Track 12B must end with exactly one disposition:
- `template-authority-resolved`;
- `publisher-evidence-required`;
- `protocol-override-review-required`;
- `candidate-artifact-ineligible`;
- `blocked-by-unresolved-authority`.
Even `template-authority-resolved` authorizes only later acquisition planning in principle. It does not authorize payload transfer.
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
- every current architecture, governance, discovery, provenance, operations, authorization, closeout, readiness, disposition, defect, and implementation-review document;
- every current JSON Schema;
- response-contract governance and protocol-identity authority;
- prompt-template and publisher-template authority;
- tokenizer, template-compatibility, response-parsing, and candidate-protocol contracts;
- artifact-cache, acquisition, verification, promotion, and hardened-execution authority;
- Track 9A raw-output and failure-attribution architecture;
- Track 11A prospective response-contract governance;
- Track 12 discovery records and review;
- Track 12A pinned inventory, license, tokenizer/template, graph, runtime, delivery, resource, proportionality, readiness, and implementation-review records;
- current CLI commands and tests;
- Intelligence Track 2 through Track 12A specifications;
- synchronized protected-CI evidence from `main`.
Do not inspect or modify `patchpilot` or `neural-from-scratch`.
Track 12B may inspect public official metadata and bounded official text files. Queries must not include tenant data, private repository information, secrets, unpublished product details, local paths, or historical raw candidate output.
## Authorized Candidate-Artifact Identity
Track 12B remains bound to:
- **Publisher:** `HuggingFaceTB`
- **Repository:** `HuggingFaceTB/SmolLM3-3B-ONNX`
- **Immutable revision:** `583cadea149c60c0a737786f61ace5775e165d99`
- **Precision:** `q4`
- **Format:** `onnx`
- **Graph:** `onnx/model_q4.onnx`
- **External data:** `onnx/model_q4.onnx_data`
- **Acquisition authorized:** false
- **Empirical screen passed:** false
- **Selected:** false
- **Weighted score:** null
- **Selection outcome:** `no-selection`
- **Calibration status:** `not-approved`
- **Comparison winner:** null
- **Production ready:** false
Mutable `main`, another revision, another precision, source weights, or another repository must not replace this identity.
## Track 12A Authority Baseline
Track 12B must preserve:
### Readiness
- Readiness disposition:
  `further-official-evidence-required`
- Deciding gate:
  `template-conflict-and-unsupported-render`
- Acquisition authorized:
  false
- Acquisition plan created:
  false
- Payload transfer authorized:
  false
- Plan digest:
  `not-issued`
- Operator approval:
  `not-issued`
### Template identities
Embedded tokenizer template:
```text
bytes:
  5,573
SHA-256:
  253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184
```
Standalone `chat_template.jinja`:
```text
bytes:
  5,575
SHA-256:
  6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec
```
Track 12A established:
```text
templatesAgree:
  false
observedDifference:
  two space bytes
semanticDifferenceDeclared:
  false
protocolIdentityConflict:
  true
canonicalTemplateByteStringSelected:
  false
templateBlocksPlanning:
  true
```
### Time behavior
- `strftime_now` is reachable on the default rendering path.
- Deterministic publisher-grounded rendering is not established.
- No frozen-clock policy is authorized.
- No host-clock fallback is authorized.
- No canonical rendered-output digest exists.
### Token identities
Track 12A recorded:
```text
tokenizerClass:
  PreTrainedTokenizerFast
modelMaxLength:
  131072
configMaxPositionEmbeddings:
  65536
eosTokenId:
  128012
eosToken:
  <|im_end|>
bosTokenId:
  128000
tokenizerBosToken:
  unset
padTokenId:
  128004
tokenId128004:
  <|finetune_right_pad_id|>
tokenizerPadTokenString:
  <|im_end|>
```
The pad-token disagreement remains unresolved.
### Mutable drift
Mutable repository history contains later changes to:
- standalone chat-template formatting;
- embedded `tokenizer_config.json` template bytes;
- Jinja compatibility;
- tool formatting;
- response-template support;
- response parsing.
These later changes are drift evidence only and cannot govern the pinned revision.
### Payload boundary
Track 12B must preserve:
```text
payload bytes saved:
  0
tokenizer.json downloaded:
  false
graph loaded:
  false
model session created:
  false
Run invoked:
  false
cache root created:
  false
quarantine attempt created:
  false
```
## Invariants
### Review-only and zero-payload
Track 12B must not:
- download `onnx/model_q4.onnx`;
- download `onnx/model_q4.onnx_data`;
- download `tokenizer.json`;
- download another graph, weight, external-data file, tokenizer payload, or runtime;
- clone the repository;
- invoke `git lfs pull`;
- accept gated terms;
- create a transport attempt;
- create a quarantine or verified-candidate root;
- install a runtime or project dependency;
- load the ONNX graph;
- create an ONNX Runtime session;
- call `Run`;
- submit prompts to hosted inference;
- convert or quantize;
- create an acquisition, execution, measurement, or cleanup plan;
- create a plan digest, operator approval, cache, or result root.
### Permitted evidence operations
Track 12B may:
- use the bounded template and configuration evidence already retained or committed by Track 12A;
- retrieve the exact pinned `tokenizer_config.json` and `chat_template.jinja` only when retrieval remains within Track 12A’s approved metadata ceilings;
- inspect official pinned commit metadata and repository history;
- inspect official documentation for tokenizer chat-template precedence;
- inspect mutable `main` only as drift evidence;
- execute local deterministic Jinja rendering against bounded synthetic fixtures;
- execute local byte-level comparisons;
- calculate hashes and rendered-output identities;
- run tests and validators that do not load model artifacts.
No metadata operation may save prohibited payload bytes.
### Pinned revision only
Authoritative template bytes must come from:
`583cadea149c60c0a737786f61ace5775e165d99`
Mutable `main` may not supply:
- canonical template bytes;
- response-template authority;
- tokenizer behavior;
- pad-token authority;
- rendered-output identity;
- protocol identity.
### No silent normalization
Track 12B must not:
- strip leading or trailing spaces;
- collapse internal whitespace;
- normalize line endings;
- convert tabs and spaces;
- normalize Unicode;
- deserialize and reserialize Jinja before identity calculation;
- select one representation merely because it renders successfully;
- treat two inputs as byte-identical because their outputs match.
Byte identity and rendered semantic behavior must be recorded separately.
### Byte-level difference record
Track 12B must determine:
- exact differing offsets;
- byte values at each difference;
- line and column;
- surrounding Jinja token or whitespace context;
- whether line endings agree;
- whether Unicode normalization agrees;
- whether final newline behavior agrees;
- whether JSON string escaping accounts for any apparent difference;
- whether the embedded template becomes byte-identical after JSON decoding;
- whether the two-byte difference survives correct JSON unescaping.
The comparison must operate on:
1. raw standalone Jinja bytes;
2. decoded embedded template bytes;
3. no normalized intermediate representation.
### Authority hierarchy
Track 12B must investigate these possible authority rules:
1. explicit pinned publisher documentation;
2. explicit pinned model-card instruction;
3. official tokenizer behavior for a co-located standalone template;
4. embedded tokenizer configuration;
5. standalone `chat_template.jinja`;
6. mutable repository history as nonauthoritative drift evidence.
Track 12B must not assume a winner based only on this list.
A canonical template may be selected only when:
- official evidence establishes precedence; or
- both representations are proven rendering-equivalent over the committed fixture set and an existing standards-based library rule establishes which representation would actually be loaded; or
- a separate PatchPilot protocol override is explicitly required.
### Library precedence is versioned evidence
If <Organization>Hugging Face Transformers</Organization> or <Organization>Transformers.js</Organization> defines template-loading precedence, Track 12B must record:
- exact library;
- exact library version;
- exact documented or source-established precedence;
- whether that library is part of the proposed runtime path;
- whether the behavior applies at the pinned repository revision;
- whether relying on that precedence creates a new runtime or dependency boundary.
Library behavior does not automatically become publisher intent.
### Publisher-template versus PatchPilot protocol
A publisher-template identity must remain distinct from a PatchPilot-controlled rendering protocol.
If Track 12B must:
- inject a frozen clock;
- force `/no_think`;
- use `/system_override`;
- disable tool branches;
- override pad behavior;
- choose a template contrary to default library precedence;
- add custom Jinja globals;
- rewrite template bytes;
then the result may require:
```text
protocol-override-review-required
```
Do not describe a locally altered protocol as the unmodified publisher template.
### Deterministic clock policy
Track 12B must enumerate every path that reaches `strftime_now`.
For each fixture and mode, record:
- whether `strftime_now` is invoked;
- requested format string;
- expected timezone;
- expected locale;
- source of date value;
- deterministic status;
- whether template rendering fails when the function is absent.
The host clock is prohibited.
The system locale is prohibited.
The system timezone is prohibited.
### Frozen-clock candidate
Track 12B may evaluate, but not silently adopt, this frozen-clock policy:
```text
clockSource:
  committed-fixed-instant
timezone:
  UTC
locale:
  C
fixedInstant:
  2026-01-01T00:00:00Z
strftimeNow("%d %B %Y"):
  01 January 2026
```
The exact value may differ only when committed authority provides a stronger protocol-grounded value.
If adopted later, the clock identity must include:
- policy version;
- fixed instant;
- timezone;
- locale;
- accepted format strings;
- rejection behavior for unapproved formats;
- rendered-output impact;
- protocol-identity digest.
Track 12B must determine whether frozen-clock injection:
- preserves publisher template semantics;
- creates a PatchPilot-specific rendering environment;
- requires a protocol override;
- or remains unsupported.
### Publisher-grounded no-clock paths
Track 12B must test whether a pinned publisher-supported path avoids `strftime_now`, including:
- `/system_override`;
- explicit system message behavior;
- `/think`;
- `/no_think`;
- no-system-message behavior;
- tools absent;
- tools present.
A path is eligible only when it remains appropriate for the Finding Explanation Assistant use case and does not suppress required instructions or evidence.
Do not choose `/system_override` merely to bypass the date function.
### Reasoning-mode authority
Track 12B must classify:
- `/think`;
- `/no_think`;
- implicit default;
- `/system_override`.
For each, record:
- publisher support;
- rendered metadata;
- expected output style;
- risk of exposing chain-of-thought-like material;
- schema-response suitability;
- resource implications;
- protocol-identity implications.
The likely product-safe preference is `/no_think`, but Track 12B must establish authority rather than assume it.
A mode decision must not authorize candidate execution.
### Jinja subset
Track 12B must inventory all used constructs, including:
- variable assignment;
- conditionals;
- loops;
- namespaces;
- slicing;
- string concatenation;
- `replace`;
- `rstrip`;
- `tojson`;
- mapping and sequence checks;
- `raise_exception`;
- `strftime_now`;
- dictionary access;
- tool definitions;
- tool calls;
- tool responses;
- generation prompts.
Each construct must be classified:
- `supported`;
- `supported-with-bounded-implementation`;
- `unsupported`;
- `not-reached-by-authorized-path`;
- `unresolved`.
The renderer must fail closed on unsupported reached constructs.
### Renderer implementation boundary
Track 12B may:
- reuse an already-approved deterministic renderer in the repository;
- add a bounded, template-specific semantic validator;
- implement deterministic fixture rendering only when it does not add a new runtime dependency;
- use repository-standard Jinja support already locked in `uv.lock`.
Track 12B must not:
- install a new template engine;
- execute publisher Python;
- use remote code;
- evaluate arbitrary Jinja;
- expose filesystem, environment, clock, network, subprocess, import, or reflection access;
- fallback to host behavior.
### Synthetic fixture set
Track 12B must use a closed fixture set containing at least:
1. **User only**
   - one user message;
   - no tools;
   - generation prompt enabled.
2. **System and user**
   - explicit bounded system instruction;
   - one user message.
3. **Explicit `/think`**
   - system message requests publisher-supported thinking mode.
4. **Explicit `/no_think`**
   - system message requests publisher-supported non-thinking mode.
5. **System override**
   - publisher-supported `/system_override`;
   - explicit bounded instructions.
6. **Tool definition**
   - one bounded JSON-schema tool definition;
   - no tool call result.
7. **Tool call transcript**
   - one assistant tool call.
8. **Tool response transcript**
   - tool result followed by a user continuation or generation prompt.
9. **PatchPilot response-contract instruction**
   - synthetic organization and finding identifiers;
   - no real tenant data;
   - compact response-schema instruction.
10. **Missing system message**
	- determine default behavior.
11. **Empty tools**
	- explicit empty tool collection.
12. **Date-sensitive default**
	- confirms deterministic clock handling or failure.
Every fixture must use synthetic data.
### Fixture identity
Each fixture must have:
- stable ID;
- schema version;
- exact message JSON bytes;
- tools JSON bytes where applicable;
- reasoning mode;
- generation-prompt flag;
- fixed-clock policy or no-clock status;
- expected reached branches;
- expected control tokens;
- expected failure when applicable;
- fixture SHA-256.
### Dual-template rendering
Render every fixture independently with:
1. decoded embedded template bytes;
2. standalone template bytes.
Record:
- render status;
- exact output byte length;
- SHA-256;
- first differing output offset;
- textual difference category;
- control-token sequence;
- date string;
- reasoning-mode line;
- whether outputs are byte-identical;
- whether outputs are semantically equivalent under a closed comparison rule.
No result may be omitted because one template fails.
### Semantic-equivalence rule
Track 12B may define a narrow diagnostic comparison that classifies output differences as:
- `byte-identical`;
- `whitespace-only-outside-control-tokens`;
- `whitespace-affects-tokenizable-prompt`;
- `control-token-difference`;
- `message-content-difference`;
- `tool-format-difference`;
- `date-behavior-difference`;
- `render-failure-difference`;
- `unresolved`.
Because whitespace affects tokenization, `whitespace-only` must not automatically mean protocol-equivalent.
No normalization may be used for canonical output identity.
### Tokenizer limitation
Because `tokenizer.json` remains prohibited in Track 12B, Track 12B must not claim:
- token-level equivalence;
- identical token IDs;
- identical attention masks;
- identical tokenizer behavior.
It may record only:
- byte-level rendering;
- textual/control-token structure;
- token-level verification required later.
If token-level evidence is required to select the canonical template, the correct disposition is not `template-authority-resolved`.
### Tool and response-template authority
Track 12B must distinguish:
- pinned chat-template behavior;
- mutable-main response-template additions;
- output parsing;
- model-generated tool-call syntax;
- PatchPilot response-schema compliance.
A mutable response-template addition cannot be imported into the pinned protocol.
The absence of a pinned response template does not by itself invalidate the candidate, because PatchPilot retains raw output and applies its own response-schema diagnostics.
### Pad-token conflict
Track 12B must investigate:
- `pad_token_id` from `config.json`;
- `pad_token` from `tokenizer_config.json`;
- `eos_token_id`;
- `eos_token`;
- `bos_token_id`;
- tokenizer BOS setting;
- added-token mappings available in bounded metadata;
- publisher code examples;
- template control tokens;
- generation configuration.
Classify the conflict as:
- `resolved-config-authoritative`;
- `resolved-tokenizer-authoritative`;
- `resolved-context-specific`;
- `protocol-override-review-required`;
- `publisher-evidence-required`;
- `candidate-artifact-ineligible`;
- `unresolved`.
Track 12B must not invent a token string for ID `128004`.
### Padding behavior
Track 12B must determine, to the extent possible without `tokenizer.json`:
- whether batch size 1 requires padding;
- whether left or right padding is configured;
- whether the ONNX graph or sample code assumes a pad ID;
- whether attention masks make padding token semantics irrelevant to single-example execution;
- whether generation termination could be confused with padding;
- whether using EOS as pad is publisher-supported;
- whether future graph inspection is necessary.
Where exact mapping is unavailable, record it as unresolved rather than selecting a value.
### Template authority decision
#### `template-authority-resolved`
Use only when:
- one exact pinned template byte string is selected through publisher-grounded or versioned runtime precedence;
- every relevant fixture renders deterministically;
- no unsupported reached construct exists;
- clock behavior is deterministic;
- reasoning mode is fixed;
- template identity and rendered-output fixtures are sealed;
- pad-token handling is sufficiently resolved for planned batch-size-1 screening;
- no material source conflict remains;
- no hidden normalization occurred.
#### `publisher-evidence-required`
Use when:
- precedence cannot be established;
- pad-token authority requires publisher clarification;
- date behavior lacks official semantics;
- official pinned sources materially omit the needed authority.
#### `protocol-override-review-required`
Use when deterministic operation is possible only by:
- selecting one publisher representation without publisher precedence;
- adding a frozen clock;
- forcing a mode;
- overriding pad behavior;
- constraining Jinja globals;
- or otherwise defining a PatchPilot-controlled rendering protocol.
#### `candidate-artifact-ineligible`
Use when:
- no deterministic safe rendering is possible;
- required constructs cannot be bounded;
- template behavior conflicts with the use case;
- remote code is required;
- token authority is irreconcilable.
#### `blocked-by-unresolved-authority`
Use when governing repository authority conflicts.
### Acquisition-planning readiness
If template authority is resolved, Track 12B may update readiness to:
```text
controlled-acquisition-planning-authorized-in-principle
```
only when all remaining Track 12A planning gates permit it.
If a protocol override is required, acquisition planning remains unauthorized until that review is complete.
Track 12B must not create the acquisition plan.
### Historical preservation
Track 12B must not rewrite:
- Track 12 discovery records;
- Track 12A records or review;
- historical candidate evidence;
- existing verified runtime or candidate roots.
New records may provide later authoritative interpretation while preserving immutable history.
### Frozen authority
Track 12B must preserve:
- acquisition authorized false;
- payload transfer authorized false;
- candidate selected false;
- empirical screen passed false;
- weighted score null;
- selection outcome `no-selection`;
- calibration status `not-approved`;
- comparison winner null;
- `productionReady` false;
- historical cleanup authorization `not-authorized`.
## Assumed Repository State
Before research or editing, Cursor must prove:
- repository root is `patchpilot-intelligence-evals`;
- local `main` equals `origin/main`;
- Track 12A is merged;
- specification-only commit parent equals `origin/main`;
- working tree is clean after the specification commit;
- protected checks pass on synchronized `main`;
- Track 12A implementation-review digest validates;
- readiness remains `further-official-evidence-required`;
- deciding gate remains `template-conflict-and-unsupported-render`;
- exact embedded and standalone identities match;
- no canonical template is selected;
- semantic difference remains undeclared;
- runtime remains `plausible-requires-load-proof`;
- memory remains `insufficient-evidence`;
- acquisition and payload transfer remain unauthorized;
- no plan, digest, approval, cache, quarantine root, verified root, or result root exists;
- zero payload bytes were saved;
- no candidate or runtime payload exists in Git;
- no project runtime dependency was added;
- historical candidate remains unchanged;
- calibration remains not approved;
- comparison winner remains null;
- `productionReady` remains false;
- no sibling repository is nested in the Git tree.
If any material assumption is false, stop.
## Allowed Change Surface
Permitted:
- `docs/specs/intelligence-track-12b.md`;
- template-authority architecture;
- pinned template evidence;
- byte-difference records;
- publisher-precedence analysis;
- deterministic-clock review;
- reasoning-mode review;
- Jinja-subset review;
- synthetic fixture definitions;
- dual-template rendered-output evidence;
- semantic-difference classification;
- pad-token authority review;
- protocol-identity decision;
- acquisition-readiness update;
- closed schemas;
- deterministic validators;
- synthetic tests;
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
- model-session creation;
- inference;
- cache, quarantine, verified-root, or result-root creation;
- acquisition or execution plan;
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
│   ├── pinned-template-authority.md
│   ├── deterministic-template-rendering.md
│   ├── template-clock-policy.md
│   └── tokenizer-special-token-authority.md
├── discovery/
│   ├── track12b-template-comparison.md
│   ├── track12b-rendering-fixtures.md
│   ├── track12b-pad-token-review.md
│   └── track12b-readiness-decision.md
├── operations/
│   └── future-template-bound-acquisition-prerequisites.md
├── provenance/
│   └── track12b-template-authority-resolution.md
└── specs/
	└── intelligence-track-12b.md
schemas/
├── pinned-template-evidence.schema.json
├── template-byte-difference.schema.json
├── template-authority-decision.schema.json
├── deterministic-clock-policy.schema.json
├── template-rendering-fixture.schema.json
├── dual-template-render-result.schema.json
├── jinja-subset-review.schema.json
├── special-token-authority.schema.json
├── protocol-rendering-identity.schema.json
└── template-readiness-decision.schema.json
candidates/
├── discovery/
│   ├── pinned-template-evidence.json
│   ├── template-byte-difference.json
│   ├── template-authority-decision.json
│   ├── deterministic-clock-policy.json
│   ├── template-rendering-fixtures.json
│   ├── dual-template-render-results.json
│   ├── jinja-subset-review.json
│   ├── special-token-authority.json
│   └── protocol-rendering-identity.json
└── authorization/
	└── template-readiness-decision.json
src/patchpilot_intelligence_evals/
├── pinned_template_evidence.py
├── template_byte_difference.py
├── template_authority_decision.py
├── deterministic_clock_policy.py
├── template_rendering_fixtures.py
├── dual_template_rendering.py
├── jinja_subset_review.py
├── special_token_authority.py
├── protocol_rendering_identity.py
└── template_readiness_decision.py
tests/
├── test_pinned_template_evidence.py
├── test_template_byte_difference.py
├── test_template_authority_decision.py
├── test_deterministic_clock_policy.py
├── test_template_rendering_fixtures.py
├── test_dual_template_rendering.py
├── test_jinja_subset_review.py
├── test_special_token_authority.py
├── test_protocol_rendering_identity.py
└── test_template_readiness_decision.py
```
Exact filenames may differ only to follow established repository conventions.
Do not create empty placeholders.
## Required Structured Records
Create closed, versioned schemas and records for:
1. pinned template evidence;
2. template byte differences;
3. template authority decision;
4. deterministic clock policy;
5. rendering fixture set;
6. dual-template rendering results;
7. Jinja subset review;
8. special-token authority;
9. protocol rendering identity;
10. template readiness decision.
Every schema must:
- have a stable ID and explicit version;
- use `additionalProperties: false`;
- identify the exact publisher, repository, revision, precision, and format;
- identify both exact template digests;
- distinguish raw bytes, decoded embedded bytes, and rendered outputs;
- prohibit normalization;
- represent publisher and runtime precedence separately;
- represent clock source, timezone, locale, instant, and approved format strings;
- represent reasoning mode;
- represent fixture identity;
- represent render failures;
- represent byte and semantic differences separately;
- represent Jinja construct reachability;
- represent token evidence and unresolved mappings;
- represent protocol-override need;
- prohibit payload contents;
- prohibit model execution;
- prohibit acquisition instructions;
- prohibit plan digests and operator approvals;
- prohibit local absolute paths, secrets, signed URLs, and host identity;
- preserve `acquisitionAuthorized: false`;
- preserve `empiricalScreenPassed: false`;
- preserve `selectionOutcome: no-selection`;
- preserve `calibrationStatus: not-approved`;
- preserve `comparisonWinner: null`;
- preserve `productionReady: false`.
## Research and Rendering Method
### Official source hierarchy
Use:
1. exact pinned official repository revision;
2. pinned model card and tokenizer configuration;
3. pinned standalone template;
4. official versioned <Organization>Hugging Face</Organization> tokenizer/template documentation;
5. official versioned library source behavior;
6. official pinned commit history;
7. mutable `main` only as drift evidence.
Community posts, issue comments, and mirrors cannot establish authority independently.
### Evidence capture
For each claim, record:
- canonical source;
- pinned revision or exact documentation version;
- retrieval date;
- source owner;
- title;
- supported claim;
- publisher intent or runtime behavior classification;
- immutable or mutable status;
- limitation;
- conflict status.
### Byte comparison
Calculate digests from exact bytes.
For embedded template:
1. retrieve bounded pinned `tokenizer_config.json`;
2. parse JSON once;
3. extract the `chat_template` string;
4. encode decoded string as UTF-8;
5. hash those bytes.
Do not hash JSON escape sequences as though they were Jinja bytes.
For standalone template:
1. retrieve the exact pinned file bytes;
2. do not normalize;
3. hash the raw bytes.
### Rendering execution
Rendering is local metadata transformation, not candidate execution.
The renderer must:
- receive only synthetic fixture data;
- expose only approved variables and functions;
- have no filesystem, environment, network, import, subprocess, or host-clock access;
- use an explicitly defined `raise_exception`;
- use an explicitly defined `strftime_now` only when the approved clock policy permits;
- fail on undefined variables;
- record every reached custom function;
- produce UTF-8 bytes;
- save no candidate payload.
### Reproducibility
Every fixture must render at least twice in separate processes or isolated renderer instances.
Determinism requires:
```text
same template identity
AND same fixture identity
AND same clock identity
AND same renderer version
AND same runtime inputs
→ identical rendered bytes and SHA-256
```
### No semantic overclaim
Track 12B may prove:
- byte identity;
- rendered byte identity;
- deterministic metadata behavior;
- reached branches;
- control-token structure.
Track 12B must not claim:
- identical token IDs;
- equivalent model behavior;
- schema compliance;
- output quality;
- candidate suitability;
- runtime compatibility.
## Multi-Agent Execution Model
Cursor Plan is the parent Track 12B template-authority orchestrator.
Use Grok 4.7 Extra High for:
- source authority;
- byte identity;
- publisher precedence;
- deterministic rendering;
- clock policy;
- protocol identity;
- special-token authority;
- readiness;
- conflict resolution;
- independent verification.
Delegate bounded read-only work to:
### Agent 1: Template-evidence specialist
Owns pinned byte retrieval, embedded extraction, standalone identity, exact differences, and mutable drift.
### Agent 2: Publisher-authority specialist
Owns model-card, repository, tokenizer, library precedence, publisher intent, and authority hierarchy.
### Agent 3: Rendering and clock specialist
Owns Jinja subset, frozen-clock evaluation, deterministic renderer, branch reachability, and reproducibility.
### Agent 4: Fixture and equivalence specialist
Owns synthetic fixtures, dual-template rendering, byte comparisons, semantic-difference categories, and output identities.
### Agent 5: Special-token specialist
Owns EOS, BOS, pad-token evidence, configuration precedence, batch-size-1 implications, and unresolved token mappings.
### Agent 6: Protocol and readiness specialist
Owns reasoning mode, protocol identity, override need, final disposition, acquisition-readiness implications, and prerequisites.
### Agent 7: Independent verifier
Runs after implementation.
Must not own template evidence, publisher authority, renderer, fixtures, token review, protocol identity, or readiness.
### Coordination Rules
The parent must:
- retrieve no prohibited payload;
- assign exclusive file ownership;
- require exact pinned evidence;
- separate publisher intent from library behavior;
- prohibit hidden normalization;
- separate rendered bytes from token-level claims;
- stop on unresolved material authority;
- integrate centrally;
- commission a fresh independent verifier.
## Ordered Execution Plan
### Task 1: Verify Track 12A Baseline
Confirm synchronized Git state, Track 12A review identity, exact template identities, unresolved gate, frozen acquisition authority, zero-payload evidence, and file ownership.
Done when the baseline is proven without artifact mutation.
### Task 2: Reconstruct and Compare Exact Template Bytes
Obtain or reuse bounded pinned metadata.
Extract the embedded template correctly, retain standalone raw bytes, compute exact differences, and reproduce both existing digests.
Done when the two-byte difference is fully located and classified.
### Task 3: Establish Publisher and Runtime Precedence
Review pinned publisher evidence and exact versioned library behavior.
Determine whether precedence is publisher-grounded, runtime-specific, absent, or conflicting.
Done when canonical authority is resolved or the need for an override is explicit.
### Task 4: Define and Test Deterministic Rendering
Inventory the reached Jinja subset.
Evaluate date-sensitive and no-date paths.
Implement or reuse a bounded renderer and evaluate frozen-clock behavior without adopting an override silently.
Done when deterministic rendering is proven, blocked, or requires override authority.
### Task 5: Execute Dual-Template Synthetic Fixtures
Render the closed fixture set with both exact templates.
Record all rendered-output identities, failures, branches, clock use, and differences.
Done when every fixture has two complete outcomes.
### Task 6: Resolve Special-Token and Pad Authority
Review exact bounded metadata and publisher examples.
Classify EOS, BOS, padding, and attention-mask implications.
Do not invent missing token mappings.
Done when token authority is sufficient for batch-size-1 planning or remains an explicit blocker.
### Task 7: Decide Protocol Identity and Readiness
Apply decision rules.
Produce one allowed disposition, canonical identity or override requirement, and later acquisition prerequisites.
Do not create an acquisition plan.
Done when authority remains fail-closed and explicit.
### Task 8: Documentation, Repository Contracts, and Independent Verification
Update documentation, CLI validators, deterministic tests, and Repository Contracts.
CI must remain network-free, artifact-free, and inference-free. CI validates only committed fixtures and records.
A fresh verifier must reproduce template hashes, byte differences, rendering outputs, clock behavior, token conclusions, protocol decision, and frozen authority without changing project files.
Done when Track 12B is ready for Principal Architect review.
## Out of Scope
Track 12B must not:
- download graph, external data, tokenizer payload, model weights, or runtime;
- clone the model repository;
- accept gated terms;
- load an ONNX graph;
- create a model session;
- execute inference;
- convert or quantize;
- install dependencies beyond frozen sync;
- create a cache, quarantine root, verified root, or result root;
- create an acquisition or execution plan;
- issue a plan digest or operator approval;
- select the candidate;
- integrate with PatchPilot;
- authorize shadow mode;
- modify GitHub settings;
- publish, release, or deploy.
## Stop Conditions
Stop if:
1. Specification parent differs from `origin/main`.
2. Working tree contains unrelated changes.
3. Track 12A is not merged.
4. Template identities differ from Track 12A.
5. Evidence requires mutable `main` as authority.
6. Embedded extraction cannot reproduce its approved digest.
7. Standalone bytes cannot reproduce their approved digest.
8. Retrieval would exceed metadata limits.
9. Rendering requires a new dependency.
10. Rendering requires remote code.
11. Renderer cannot prohibit filesystem, clock, environment, or network fallback.
12. Publisher precedence remains materially conflicting.
13. A canonical identity would require silent normalization.
14. Frozen-clock use would be adopted without protocol authority.
15. Pad-token authority would require an invented mapping.
16. Acquisition readiness would require token-level claims unavailable without `tokenizer.json`.
17. A prohibited payload must be downloaded.
18. Historical evidence would need modification.
19. A sibling repository must be inspected.
20. Work cannot fit in one pull-request-sized branch.
## Verification
Pass requires:
- frozen dependency synchronization;
- Ruff format and lint;
- strict mypy;
- complete pytest suite;
- every merged Track validator;
- every Track 12B schema and record validator;
- Track 12A implementation-review validation;
- embedded-template digest tests;
- standalone-template digest tests;
- JSON-decoding tests;
- exact-difference tests;
- no-normalization tests;
- line-ending tests;
- Unicode-normalization detection tests;
- publisher-precedence tests;
- runtime-precedence tests;
- mutable-drift tests;
- Jinja-subset tests;
- undefined-variable tests;
- prohibited-function tests;
- host-clock-denial tests;
- frozen-clock tests;
- locale tests;
- timezone tests;
- approved-format tests;
- reasoning-mode tests;
- system-override tests;
- tool-path tests;
- response-contract fixture tests;
- dual-template rendering tests;
- reproducibility tests;
- rendered-output digest tests;
- semantic-difference classification tests;
- EOS/BOS/pad evidence tests;
- pad-conflict tests;
- batch-size-1 tests;
- protocol-identity tests;
- override-required tests;
- readiness tests;
- zero-payload tests;
- no-download tests;
- no-execution tests;
- no-acquisition-authority tests;
- documentation checks;
- prohibited-artifact scan;
- dependency and lockfile check;
- workflow-policy validation;
- dependency-architecture-policy validation;
- `git diff --check`;
- `git status --short --branch`.
Also confirm:
- zero model or runtime payload bytes were saved;
- `tokenizer.json` was not downloaded;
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
- no hidden normalization occurred;
- no host clock or locale was used;
- `acquisitionAuthorized` remains false;
- `payloadTransferAuthorized` remains false;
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
4. Track 12A baseline
5. Exact pinned template identities
6. Embedded extraction method
7. Exact byte differences
8. Line-ending and Unicode findings
9. Publisher precedence evidence
10. Runtime/library precedence evidence
11. Mutable drift evidence
12. Jinja construct inventory
13. Reached and unreached constructs
14. Clock-path analysis
15. Frozen-clock assessment
16. Reasoning-mode assessment
17. Fixture inventory
18. Fixture identities
19. Embedded-template render results
20. Standalone-template render results
21. Rendered-output digests
22. Difference classifications
23. Determinism proof
24. EOS authority
25. BOS authority
26. Pad-token authority
27. Batch-size-1 implications
28. Token-level limitations
29. Canonical template decision
30. Protocol-rendering identity
31. Override requirement
32. Readiness disposition
33. Future acquisition prerequisites
34. Files changed
35. Dependency and lockfile impact
36. Every verification command and result
37. CI changes
38. Independent verification
39. Scope compliance
40. Residual risks
41. Exact next recommendation
42. Proposed Conventional Commit
43. Proposed PR title and summary
44. Required post-merge steps
Final verdict must be exactly one of:
- `TEMPLATE AUTHORITY RESOLVED`
- `PUBLISHER EVIDENCE REQUIRED`
- `PROTOCOL OVERRIDE REVIEW REQUIRED`
- `CANDIDATE ARTIFACT INELIGIBLE`
- `BLOCKED BY UNRESOLVED AUTHORITY`
Explicitly confirm:
- no prohibited payload was downloaded;
- no repository was cloned;
- no gated terms were accepted;
- no graph was loaded;
- no candidate execution occurred;
- no host clock or locale was used;
- no hidden normalization occurred;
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
`INTELLIGENCE TRACK 12B READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`
or:
`INTELLIGENCE TRACK 12B BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`

