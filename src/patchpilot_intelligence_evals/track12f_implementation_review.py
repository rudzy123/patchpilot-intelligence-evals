"""Principal Architect acceptance of the corrected SmolLM3 acquisition plan.

The review reads sealed records. It does not contact a network, transfer a
payload, create a root, issue an attempt, acquire a runtime, load a graph,
create a session, or call Run.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_preflight import inventory_digest
from patchpilot_intelligence_evals.acquisition_route_policy import (
    FAILURE_CODES,
    LOOP_RULE,
    NORMALIZATION_VERSION,
    durable_request,
    is_revisit,
    normalize_url,
    remember,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    DISPOSITION,
    FRESH_DECISION,
    CorrectedPlanError,
    build_disposition,
    build_runtime,
    corrected_transition,
    load_corrected_checkpoint,
    load_corrected_plan,
    load_historical_policy,
    load_route_evidence,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.official_source_evidence import (
    GOVERNANCE_VERSION,
    authority_fields,
)
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import protocol_digest
from patchpilot_intelligence_evals.runtime_dependency_closure import closure_digest
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    frozen_authority,
    load_smollm3_acquisition_plan,
    required_files,
)

SCHEMA_NAME = "track12f-implementation-review"
_RECORD = Path("candidates/authorization/track12f-implementation-review.json")
_INDEX = Path("docs/operations/workflow-governance.json")
VERDICT = "CORRECTED ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL"
REVIEW_DATE = "2026-12-05"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
SESSION_ID = "intelligence-track-12f"
PLAN_SCHEMA_NAME = "corrected-acquisition-plan"
PLAN_VERSION = "1.0.0"
PLAN_DIGEST = "5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0"
CHECKPOINT_DIGEST = "bbdcc137af2b461d401276d4379100d3d994c0ec7ab1355858b26e14034fd557"
ROUTE_EVIDENCE_DIGEST = "6a530229aac48fba9ad0dccca566194ea914c1d8ad4f9596863d2e0468981204"
POLICY_DIGEST = "161070c30798b093d4155c08b62c3432d99cdd40999c3e5179738c9b974b1268"
RUNTIME_DIGEST = "51ccf271307209a29cfffd88b0036dbd74372d30ab9ba1ca392e71005bbc133a"
DISPOSITION_DIGEST = "5e83a198d5bc39572f32259bae158b6ca4c8389f0dae40dd90f17b1aa97a3664"
OLD_PLAN_DIGEST = "908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0"
INVENTORY_DIGEST = "b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f"
PROTOCOL_DIGEST = "0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd"
PROTOCOL_VERSION = "patchpilot-rendering-protocol-1.0.0"
REPOSITORY = "HuggingFaceTB/SmolLM3-3B-ONNX"
REVISION = "583cadea149c60c0a737786f61ace5775e165d99"
LOGICAL_BYTES = 2_854_440_223
RUNTIME_NAME = "ONNX Runtime v1.31.1"
RUNTIME_VERSION = "v1.31.1"
RUNTIME_ATTEMPT = "rp-c2fe1c88f694fc1e"
CLOSURE_DIGEST = "7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd"
TMPFILES_RULE = "q /var/tmp 1777 root root 30d"
_REUSABLE = (
    "src/patchpilot_intelligence_evals/acquisition_route_policy.py",
    "src/patchpilot_intelligence_evals/historical_integrity.py",
    "src/patchpilot_intelligence_evals/corrected_acquisition_plan.py",
)
_HOST_MARKERS = (
    "/var/tmp",
    "/home/",
    "us.aws.cdn.hf.co",
    "huggingface.co",
    RUNTIME_ATTEMPT,
    "8e2f72373f18d6f5a7ba8d6d05aff781f7c63431",
)
_LFS = ("onnx/model_q4.onnx", "onnx/model_q4.onnx_data", "tokenizer.json")
_GIT = (
    "tokenizer_config.json",
    "chat_template.jinja",
    "config.json",
    "special_tokens_map.json",
    "generation_config.json",
)
_PRE_TERMINALS = (
    "approval-withheld",
    "preflight-failed-before-approval",
    "retention-precondition-failed",
)
_POST = (
    "approved",
    "transferring",
    "transferred",
    "verifying",
    "verified-unsealed",
    "inspecting",
    "load-proof-pending",
    "load-proof-passed",
    "sealed",
    "promotion-ready",
    "promoted",
)
_OBSERVED_CONTEXTS = (
    "Quality",
    "Tests",
    "Repository Contracts",
    "Analyze",
    "Dependency Review",
    "CodeQL",
)
_INTENDED_CONTEXTS = (
    "Validation / Quality",
    "Validation / Tests",
    "Validation / Repository Contracts",
    "CodeQL / Analyze",
    "Dependency Review / Dependency Review",
)
_RESIDUALS: tuple[tuple[str, str], ...] = (
    (
        "historical-source-constants",
        "Historical source constants remain only in sealed historical modules.",
    ),
    (
        "workflow-index-not-rewritten",
        "The workflow-governance index was not rewritten. The committed index stays not-applied.",
    ),
    (
        "per-file-retention-classification-unavailable",
        "Per-file retention classification was unavailable.",
    ),
    (
        "lfs-etag-is-not-inventory-sha256",
        (
            "The LFS response ETag is a linked CDN object identity and is not the "
            "inventory upstream SHA-256."
        ),
    ),
    (
        "git-query-value-not-persisted",
        "The Git query value was not persisted.",
    ),
)
_SCOPE = (
    "This acceptance records the corrected SmolLM3 acquisition plan and checkpoint "
    "as sealed and awaiting operator approval. It does not authorize operator "
    "approval, payload transfer, an attempt id, an external root, acquisition of "
    "a runtime, a graph load, a model session, Run, candidate selection, "
    "calibration, or production use."
)
_BANNED = (
    "?",
    "/home/",
    "/Users/",
    "AKIA",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "Signature=",
    "X-Amz",
    "token=",
)


class ReviewError(ValueError):
    """A Track 12F review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _assemble_track12f_body() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    plan = load_corrected_plan()
    checkpoint = load_corrected_checkpoint()
    evidence = load_route_evidence()
    policy = load_historical_policy()
    runtime = build_runtime()
    disposition = build_disposition()
    old = load_smollm3_acquisition_plan()
    _require_sources(plan, checkpoint, evidence, policy, runtime, disposition, old)
    _require_normalization()
    document: dict[str, Any] = {**authority_fields(), **frozen_authority()}
    document.update(
        {
            "acceptedResiduals": [
                {"residualId": residual_id, "statement": statement}
                for residual_id, statement in _RESIDUALS
            ],
            "arbitrarySubdomainSuffixMatching": False,
            "attemptId": "not-issued",
            "authorizedScope": _SCOPE,
            "candidateIdentity": _candidate(plan),
            "checkpointDigest": CHECKPOINT_DIGEST,
            "disposition": DISPOSITION,
            "externalRootCreated": False,
            "failureCodes": list(FAILURE_CODES),
            "freshRuntimeAcquired": False,
            "getRevalidatesBeforeBody": True,
            "governingDigestsMatched": True,
            "historicalIntegrity": _historical(policy),
            "historicalIntegrityPolicyDigest": POLICY_DIGEST,
            "historicalPlanDispositionDigest": DISPOSITION_DIGEST,
            "inventoryDigest": INVENTORY_DIGEST,
            "inventoryFileCount": 8,
            "logicalBytes": LOGICAL_BYTES,
            "loopDefinition": (
                "recurrence of the same normalized request identity within one file's chain"
            ),
            "loopRule": LOOP_RULE,
            "normalization": _normalization(),
            "normalizationVersion": NORMALIZATION_VERSION,
            "oldPlan": _old_plan(disposition, old),
            "oldPlanDispositionDigest": DISPOSITION_DIGEST,
            "parameterization": _parameterization(plan),
            "payloadBodyBytesAccepted": 0,
            "planDigest": PLAN_DIGEST,
            "planSchema": PLAN_SCHEMA_NAME,
            "planVersion": PLAN_VERSION,
            "protocolDigest": PROTOCOL_DIGEST,
            "protocolVersion": PROTOCOL_VERSION,
            "replacementPlanDigest": PLAN_DIGEST,
            "responseGovernanceVersion": GOVERNANCE_VERSION,
            "retentionEvidence": _retention(),
            "reviewAuthority": REVIEW_AUTHORITY,
            "reviewDate": REVIEW_DATE,
            "reviewStatus": REVIEW_STATUS,
            "routeClassDriftStopsBeforeBody": True,
            "routeClasses": _copy(evidence["routeClasses"]),
            "routeEvidenceDigest": ROUTE_EVIDENCE_DIGEST,
            "routeFiles": _route_files(evidence),
            "routeObservationAuthorizesTransfer": False,
            "routeObservationMethod": "HEAD",
            "runtimeDurability": _runtime(runtime),
            "runtimeDurabilityDigest": RUNTIME_DIGEST,
            "schemaVersion": "1.0.0",
            "sessionId": SESSION_ID,
            "stateMachine": _state(plan),
            "verdict": VERDICT,
            "workflowGovernance": _workflow(plan),
        }
    )
    _require_recorded(document)
    _reject_sensitive(document)
    return document


def _build_track12f_body() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12f_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12f_review(document)
    return document


def seal_track12f_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12f_implementation_review())
    require_track12f_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    _reject_sensitive(document)
    return document


def load_track12f_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12f_implementation_review_uncached, root)


def _load_track12f_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12f_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12f_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12f_implementation_review():
        raise ReviewError("review-drift")
    _require_recorded(document)
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12F implementation review",
        seal_track12f_implementation_review(),
    )


def _require_sources(
    plan: dict[str, Any],
    checkpoint: dict[str, Any],
    evidence: dict[str, Any],
    policy: dict[str, Any],
    runtime: dict[str, Any],
    disposition: dict[str, Any],
    old: dict[str, Any],
) -> None:
    if plan["planDigest"] != PLAN_DIGEST or checkpoint["checkpointDigest"] != CHECKPOINT_DIGEST:
        raise ReviewError("digest")
    if checkpoint["planDigest"] != PLAN_DIGEST or plan["disposition"] != DISPOSITION:
        raise ReviewError("digest")
    if evidence["evidenceDigest"] != ROUTE_EVIDENCE_DIGEST:
        raise ReviewError("digest")
    if policy["policyDigest"] != POLICY_DIGEST or runtime["decisionDigest"] != RUNTIME_DIGEST:
        raise ReviewError("digest")
    if disposition["dispositionDigest"] != DISPOSITION_DIGEST:
        raise ReviewError("digest")
    if PLAN_DIGEST in canonical_dumps(disposition):
        raise ReviewError("disposition")
    if old["planDigest"] != OLD_PLAN_DIGEST or old["planStatus"] != "awaiting-operator-approval":
        raise ReviewError("old-plan")
    if (
        protocol_digest() != PROTOCOL_DIGEST
        or plan["protocol"]["protocolDigest"] != PROTOCOL_DIGEST
    ):
        raise ReviewError("protocol")
    if plan["protocol"]["protocolVersion"] != PROTOCOL_VERSION:
        raise ReviewError("protocol")
    if inventory_digest() != INVENTORY_DIGEST or closure_digest() != CLOSURE_DIGEST:
        raise ReviewError("digest")
    if plan["governance"]["governanceVersion"] != GOVERNANCE_VERSION:
        raise ReviewError("governance")
    identity = plan["candidateIdentity"]
    if identity["repository"] != REPOSITORY or identity["revision"] != REVISION:
        raise ReviewError("candidate")
    if identity["precision"] != "q4" or identity["format"] != "onnx":
        raise ReviewError("candidate")
    files = required_files()
    total = sum(int(item["expectedBytes"]) for item in files)
    if len(files) != 8 or total != LOGICAL_BYTES or plan["fileCount"] != 8:
        raise ReviewError("inventory")
    if plan["requiredLogicalBytes"] != LOGICAL_BYTES:
        raise ReviewError("inventory")
    if evidence["method"] != "HEAD" or evidence["bodyBytesAccepted"] != 0:
        raise ReviewError("route")
    if evidence["credentialsUsed"] is not False or evidence["cookiesUsed"] is not False:
        raise ReviewError("route")
    if evidence["signedQueryPersisted"] is not False:
        raise ReviewError("route")
    if runtime["decision"] != FRESH_DECISION or runtime["selectedForReuse"] is not False:
        raise ReviewError("runtime")
    if (
        runtime["acquiredInThisSession"] is not False
        or runtime["byteIdentityRemeasured"] is not False
    ):
        raise ReviewError("runtime")


def _require_recorded(document: dict[str, Any]) -> None:
    if document["verdict"] != VERDICT or document["disposition"] != DISPOSITION:
        raise ReviewError("verdict")
    if document["sessionId"] != SESSION_ID or document["reviewDate"] != REVIEW_DATE:
        raise ReviewError("review")
    if document["reviewAuthority"] != REVIEW_AUTHORITY or document["reviewStatus"] != REVIEW_STATUS:
        raise ReviewError("review")
    if document["planDigest"] != PLAN_DIGEST or document["replacementPlanDigest"] != PLAN_DIGEST:
        raise ReviewError("digest")
    if document["operatorApproval"] != "not-issued" or document["attemptId"] != "not-issued":
        raise ReviewError("approval")
    if (
        document["payloadTransferAuthorized"] is not False
        or document["acquisitionAuthorized"] is not False
    ):
        raise ReviewError("approval")
    if document["payloadBodyBytesAccepted"] != 0 or document["payloadBytesTransferred"] != 0:
        raise ReviewError("payload")
    if (
        document["externalRootCreated"] is not False
        or document["freshRuntimeAcquired"] is not False
    ):
        raise ReviewError("payload")
    if document["graphLoaded"] is not False or document["modelSessionCreated"] is not False:
        raise ReviewError("execution")
    if document["runInvoked"] is not False or document["candidateExecuted"] is not False:
        raise ReviewError("execution")
    if document["empiricalScreenPassed"] is not False or document["weightedScore"] is not None:
        raise ReviewError("frozen")
    if (
        document["selectionOutcome"] != "no-selection"
        or document["calibrationStatus"] != "not-approved"
    ):
        raise ReviewError("frozen")
    if document["comparisonWinner"] is not None or document["productionReady"] is not False:
        raise ReviewError("frozen")
    if document["routeObservationAuthorizesTransfer"] is not False:
        raise ReviewError("route")
    if document["arbitrarySubdomainSuffixMatching"] is not False:
        raise ReviewError("route")
    if tuple(item["residualId"] for item in document["acceptedResiduals"]) != tuple(
        residual_id for residual_id, _statement in _RESIDUALS
    ):
        raise ReviewError("residual")


def _candidate(plan: dict[str, Any]) -> dict[str, Any]:
    identity = plan["candidateIdentity"]
    return {
        "format": identity["format"],
        "inventoryDigest": INVENTORY_DIGEST,
        "inventoryFileCount": 8,
        "logicalBytes": LOGICAL_BYTES,
        "precision": identity["precision"],
        "protocolDigest": PROTOCOL_DIGEST,
        "protocolVersion": PROTOCOL_VERSION,
        "repository": identity["repository"],
        "responseGovernanceVersion": GOVERNANCE_VERSION,
        "revision": identity["revision"],
    }


def _old_plan(disposition: dict[str, Any], old: dict[str, Any]) -> dict[str, Any]:
    if disposition["status"] != "consumed" or disposition["reusable"] is not False:
        raise ReviewError("old-plan")
    if disposition["historicalRecordModified"] is not False:
        raise ReviewError("old-plan")
    if disposition["planDigest"] != old["planDigest"]:
        raise ReviewError("old-plan")
    return {
        "cannotAuthorize": ["preflight", "attempt", "route", "transfer"],
        "dispositionDigest": DISPOSITION_DIGEST,
        "historicalPlanFileStatus": old["planStatus"],
        "historicalRecordModified": False,
        "planDigest": OLD_PLAN_DIGEST,
        "remainsValidEvidence": True,
        "replacementRewritesHistoricalPlan": False,
        "reusable": False,
        "status": "consumed",
    }


def _historical(policy: dict[str, Any]) -> dict[str, Any]:
    controls = policy["controls"]
    if controls["historicalCandidateMounted"] is not False:
        raise ReviewError("historical")
    if controls["historicalWriteAuthority"] is not False:
        raise ReviewError("historical")
    if controls["hostPermissionRole"] != "observation-only":
        raise ReviewError("historical")
    if policy["historicalMutation"] is not False or policy["chmodProhibited"] is not True:
        raise ReviewError("historical")
    if controls["cleanupScope"] != "opened-attempt-directory-identity":
        raise ReviewError("historical")
    return {
        "acquisitionWriteAuthority": False,
        "cleanupConfinedToOpenedAttemptDirectory": True,
        "cleanupIncludesHistoricalRoots": False,
        "evidenceManifestUnchanged": True,
        "historicalCandidateMounted": False,
        "historicalMutation": False,
        "historicalRuntimeMounted": False,
        "hostWriteBitsRole": "observation-only",
        "parentTraversalRejected": True,
        "payloadManifestUnchanged": True,
        "policyDigest": POLICY_DIGEST,
        "symlinkEscapeRejected": True,
    }


def _runtime(runtime: dict[str, Any]) -> dict[str, Any]:
    inputs = runtime["inputs"]
    if inputs["packageIdentityMatches"] is not True or inputs["closureMatches"] is not True:
        raise ReviewError("runtime")
    if runtime["runtimeVersion"] != RUNTIME_VERSION or runtime["closureDigest"] != CLOSURE_DIGEST:
        raise ReviewError("runtime")
    if runtime["historicalAttemptId"] != RUNTIME_ATTEMPT:
        raise ReviewError("runtime")
    if runtime["freshAcquisitionBoundary"] != "later-controlled-acquisition":
        raise ReviewError("runtime")
    return {
        "acquiredInThisSession": False,
        "byteIdentityRemeasured": False,
        "closureDigest": CLOSURE_DIGEST,
        "decision": FRESH_DECISION,
        "decisionDigest": RUNTIME_DIGEST,
        "freshAcquisitionBoundary": "later-controlled-acquisition",
        "historicalAttemptId": RUNTIME_ATTEMPT,
        "historicalPackageAndClosureMatch": True,
        "historicalRuntimeReused": False,
        "laterSessionAcquiresExactDigestIdenticalRuntime": True,
        "requiredRuntime": RUNTIME_NAME,
        "runtimeVersion": RUNTIME_VERSION,
        "selectedForReuse": False,
        "substituteAuthorized": False,
    }


def _retention() -> dict[str, Any]:
    return {
        "blocksReplacementPlan": False,
        "cleanupTimer": "active",
        "earliestIdentifiedAgeEligibility": "2026-12-16",
        "eligibleFileCount": 24,
        "eligibilityRemeasuredInThisReview": False,
        "historicalRuntimeReused": False,
        "hostPolicyChanged": False,
        "lastTrigger": "2026-12-05 08:20:14 CST",
        "nextTrigger": "2026-12-06 08:20:14 CST",
        "perFileClassification": "unavailable",
        "reasonPlanIsNotBlocked": "historical-runtime-reuse-is-false",
        "retainedArtifactTouched": False,
        "retainedFileCount": 40,
        "tmpfilesRule": TMPFILES_RULE,
    }


def _state(plan: dict[str, Any]) -> dict[str, Any]:
    machine = plan["stateMachine"]
    if tuple(machine["preApprovalTerminals"]) != _PRE_TERMINALS:
        raise ReviewError("state")
    if tuple(machine["postApproval"]) != _POST:
        raise ReviewError("state")
    if machine["historicalPreflightFailedReused"] is not False:
        raise ReviewError("state")
    if plan["historicalStateNamesReinterpreted"] is not False:
        raise ReviewError("state")
    try:
        corrected_transition("awaiting-operator-approval", "preflight-failed")
    except CorrectedPlanError as exc:
        if exc.code != "historical-state":
            raise ReviewError("state") from exc
    else:
        raise ReviewError("state")
    return {
        "historicalPreflightFailedReused": False,
        "historicalStateNamesReinterpreted": False,
        "postApproval": list(_POST),
        "preApproval": ["planned", "awaiting-operator-approval"],
        "preApprovalTerminals": list(_PRE_TERMINALS),
    }


def _parameterization(plan: dict[str, Any]) -> dict[str, Any]:
    if _host_constants_present():
        raise ReviewError("parameterization")
    observed = plan["parameterization"]
    if observed["deliveryHostsInModuleConstants"] is not False:
        raise ReviewError("parameterization")
    if observed["commitPinsInModuleConstants"] is not False:
        raise ReviewError("parameterization")
    return {
        "candidateIdentitySource": observed["candidateIdentitySource"],
        "commitPinsInModuleConstants": False,
        "deliveryHostsInModuleConstants": False,
        "historicalModulesRemainSealed": True,
        "hostConstantsAbsentFromNewModules": True,
        "inventorySource": observed["inventorySource"],
        "outputRecordSource": observed["outputRecordSource"],
        "rootPolicySource": observed["rootPolicySource"],
        "routeClassSource": observed["routeClassSource"],
        "runtimeBindingSource": observed["runtimeBindingSource"],
    }


def _workflow(plan: dict[str, Any]) -> dict[str, Any]:
    if plan["workflowGovernanceIndexUpdated"] is not False:
        raise ReviewError("workflow")
    index = json.loads((repo_root() / _INDEX).read_text(encoding="utf-8"))
    ruleset = index["currentRuleset"]
    if index["rulesetApplicationStatus"] != "not-applied":
        raise ReviewError("workflow")
    if ruleset["id"] != 26864084 or ruleset["name"] != "Require validation":
        raise ReviewError("workflow")
    if ruleset["enforcement"] != "active" or ruleset["observedCheckRunName"] != "validate":
        raise ReviewError("workflow")
    if tuple(_OBSERVED_CONTEXTS) == tuple(_INTENDED_CONTEXTS):
        raise ReviewError("workflow")
    return {
        "committedIndexStatus": "not-applied",
        "enforcement": "active",
        "historicalRecordsRewritten": False,
        "indexUpdated": False,
        "intendedSlashFormNames": list(_INTENDED_CONTEXTS),
        "name": "Require validation",
        "observedContexts": list(_OBSERVED_CONTEXTS),
        "observedContextsMatchIntendedSlashFormNames": False,
        "requiredChecksWeakened": False,
        "residualBlocksPlan": False,
        "rulesetId": 26864084,
        "rulesetMutatedByThisReview": False,
        "updated": "2026-11-11T16:37:48.525-06:00",
    }


def _route_files(evidence: dict[str, Any]) -> list[dict[str, Any]]:
    inventory = {str(item["path"]): item for item in required_files()}
    classes = {str(item["name"]): item for item in evidence["routeClasses"]}
    if classes["lfs-payload"]["suffixMatch"] is not False:
        raise ReviewError("route")
    if classes["git-metadata"]["suffixMatch"] is not False:
        raise ReviewError("route")
    if tuple(classes["lfs-payload"]["paths"]) != _LFS:
        raise ReviewError("route")
    if tuple(classes["git-metadata"]["paths"]) != _GIT:
        raise ReviewError("route")
    if classes["lfs-payload"]["terminalHost"] != "us.aws.cdn.hf.co":
        raise ReviewError("route")
    if classes["lfs-payload"]["pathPrefix"] != "xet-bridge-us":
        raise ReviewError("route")
    if classes["lfs-payload"]["namespace"] != "686d355da82c4fc93d31c5d2":
        raise ReviewError("route")
    if classes["git-metadata"]["terminalHost"] != "huggingface.co":
        raise ReviewError("route")
    if classes["git-metadata"]["pathPrefix"] != "api/resolve-cache/models":
        raise ReviewError("route")
    rows = []
    for row in evidence["files"]:
        rows.append(_route_row(row, inventory[str(row["path"])]))
    if [str(item["path"]) for item in rows] != [str(item["path"]) for item in required_files()]:
        raise ReviewError("route")
    if sum(int(item["bodyBytesAccepted"]) for item in rows) != 0:
        raise ReviewError("payload")
    return rows


def _route_row(row: dict[str, Any], inventory_row: dict[str, Any]) -> dict[str, Any]:
    route_class = str(row["routeClass"])
    etag = str(row["linkedIdentity"]["value"])
    upstream = inventory_row["upstreamSha256"]
    if isinstance(upstream, str) and upstream == etag:
        raise ReviewError("etag")
    origin_path = f"/{REPOSITORY}/resolve/{REVISION}/{row['path']}"
    if row["origin"]["path"] != origin_path or row["origin"]["host"] != "huggingface.co":
        raise ReviewError("route")
    if row["origin"]["queryShape"] != "absent" or row["bodyBytesAccepted"] != 0:
        raise ReviewError("route")
    if "query" in row["origin"] or "query" in row["terminal"]:
        raise ReviewError("query")
    kind = str(row["linkedIdentity"]["kind"])
    if route_class == "lfs-payload":
        if kind != "sha256-etag" or row["objectId"] != etag:
            raise ReviewError("etag")
        if row["statusSequence"] != [302, 200] or row["terminalHost"] != "us.aws.cdn.hf.co":
            raise ReviewError("route")
        if row["terminal"]["queryShape"] != "signed-redacted":
            raise ReviewError("query")
        role = "linked-cdn-object-identity"
    elif route_class == "git-metadata":
        if kind != "git-etag":
            raise ReviewError("etag")
        if row["statusSequence"] != [307, 200] or row["terminalHost"] != "huggingface.co":
            raise ReviewError("route")
        if row["terminal"]["queryShape"] != "non-credential-etag-binding":
            raise ReviewError("query")
        preserved = f"/{REPOSITORY}/{REVISION}/{row['path']}"
        if not str(row["terminal"]["path"]).endswith(preserved):
            raise ReviewError("route")
        role = "git-object-identity"
    else:
        raise ReviewError("route")
    if row["acceptRanges"] != "bytes" or row["contentLength"] != inventory_row["expectedBytes"]:
        raise ReviewError("route")
    if row["terminalStatus"] != 200 or len(row["statusSequence"]) != 2:
        raise ReviewError("route")
    return {
        "acceptRanges": row["acceptRanges"],
        "bodyBytesAccepted": 0,
        "contentLength": row["contentLength"],
        "etagEqualsInventoryUpstreamSha256": False,
        "linkedIdentityKind": kind,
        "linkedIdentityRole": role,
        "linkedIdentityValue": etag,
        "originHost": "huggingface.co",
        "originPath": origin_path,
        "originQueryShape": "absent",
        "path": row["path"],
        "queryValueStored": False,
        "routeClass": route_class,
        "statusSequence": list(row["statusSequence"]),
        "terminalHost": row["terminalHost"],
        "terminalPath": row["terminal"]["path"],
        "terminalQueryShape": row["terminal"]["queryShape"],
        "terminalStatus": 200,
    }


def _normalization() -> dict[str, Any]:
    return {
        "compareQueryInMemory": True,
        "dotSegmentFreePath": True,
        "durableQueryData": "queryShape",
        "effectivePort": True,
        "fragmentRemoved": True,
        "lowercaseSchemeAndHost": True,
        "version": NORMALIZATION_VERSION,
    }


def _require_normalization() -> None:
    if NORMALIZATION_VERSION != "route-normalization-1.0.0":
        raise ReviewError("normalization")
    if LOOP_RULE != "revisit-of-normalized-request-identity":
        raise ReviewError("normalization")
    normalized = normalize_url("HTTPS://Origin.Example:443/a/./b/../c?x=1#frag")
    if normalized["scheme"] != "https" or normalized["host"] != "origin.example":
        raise ReviewError("normalization")
    if normalized["port"] != 443 or normalized["path"] != "/a/c" or normalized["fragment"] != "":
        raise ReviewError("normalization")
    if normalized["query"] != "x=1":
        raise ReviewError("normalization")
    if normalized["identity"] != "https://origin.example:443/a/c?x=1":
        raise ReviewError("normalization")
    seen: list[str] = []
    remember(seen, "https://origin.example/a")
    if is_revisit(seen, "https://origin.example/b") or not is_revisit(
        seen, "https://origin.example/a"
    ):
        raise ReviewError("normalization")
    durable = durable_request("https://origin.example/a?etag=synthetic#frag")
    if durable["queryShape"] != "non-credential-etag-binding" or "synthetic" in canonical_dumps(
        durable
    ):
        raise ReviewError("normalization")
    signed = durable_request("https://origin.example/a?X-Amz-Signature=synthetic")
    if signed["queryShape"] != "signed-redacted" or "synthetic" in canonical_dumps(signed):
        raise ReviewError("normalization")
    if tuple(FAILURE_CODES) != (
        "redirect-loop",
        "redirect-limit",
        "route-class-mismatch",
        "unexpected-host",
        "scheme-downgrade",
        "path-identity-mismatch",
        "content-length-mismatch",
        "terminal-status",
    ):
        raise ReviewError("failure-code")


def _host_constants_present() -> bool:
    root = repo_root()
    for relative in _REUSABLE:
        text = (root / relative).read_text(encoding="utf-8")
        if any(marker in text for marker in _HOST_MARKERS):
            return True
    return False


def _reject_sensitive(document: dict[str, Any]) -> None:
    text = canonical_dumps(document)
    if text.count(TMPFILES_RULE) != 1:
        raise ReviewError("sensitive")
    stripped = text.replace(TMPFILES_RULE, "", 1)
    if "/var/" in stripped or any(marker in text for marker in _BANNED):
        raise ReviewError("sensitive")


def _copy(value: object) -> Any:
    return json.loads(json.dumps(value))


def _document_copy(encoded: str) -> dict[str, Any]:
    """Return a fresh document so a caller cannot mutate the cached body."""
    loaded = json.loads(encoded)
    if not isinstance(loaded, dict):
        raise ReviewError("review-drift")
    return loaded


@lru_cache(maxsize=1)
def _assemble_track12f_json() -> str:
    return canonical_dumps(_assemble_track12f_body())


@lru_cache(maxsize=1)
def _build_track12f_json() -> str:
    return canonical_dumps(_build_track12f_body())


def assemble_track12f_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    return _document_copy(_assemble_track12f_json())


def build_track12f_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    return _document_copy(_build_track12f_json())
