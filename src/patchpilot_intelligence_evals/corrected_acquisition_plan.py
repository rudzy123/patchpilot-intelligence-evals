"""Replacement SmolLM3 acquisition plan.

Candidate identity, route classes, inventory, and runtime binding are loaded
from sealed records. This module does not transfer a payload, create a root,
issue an attempt, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.acquisition_route_policy import (
    FAILURE_CODES,
    LOOP_RULE,
    NORMALIZATION_VERSION,
    require_route_evidence,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.historical_integrity import require_policy
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import load_smollm3_acquisition_plan
from patchpilot_intelligence_evals.track12e_implementation_review import (
    load_track12e_implementation_review,
)

PLAN_SCHEMA = "corrected-acquisition-plan"
CHECKPOINT_SCHEMA = "corrected-operator-checkpoint"
EVIDENCE_SCHEMA = "acquisition-route-evidence"
POLICY_SCHEMA = "historical-integrity-policy"
SESSION_ID = "intelligence-track-12f"
DISPOSITION = "corrected-acquisition-plan-sealed-awaiting-operator-approval"
REUSE_DECISION = "reuse-retained-runtime-with-durability-control"
FRESH_DECISION = "fresh-digest-identical-runtime-required"
VALIDATION = ("corrected-acquisition-plan-validation",)
_PLAN_RECORD = Path("candidates/authorization/smollm3-corrected-acquisition-plan.json")
_CHECKPOINT_RECORD = Path("candidates/authorization/corrected-acquisition-operator-checkpoint.json")
_EVIDENCE_RECORD = Path("candidates/authorization/acquisition-route-evidence.json")
_POLICY_RECORD = Path("candidates/authorization/historical-integrity-policy.json")
_DISPOSITION_RECORD = Path("candidates/authorization/track12d-plan-disposition.json")
_RUNTIME_RECORD = Path("candidates/authorization/smollm3-runtime-durability.json")
_BANNED = (
    "?",
    "/var" + "/tmp",
    "/" + "home/",
    "/Users/",
    "AKIA",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "Signature=",
    "X-Amz-",
    "Key-Pair-Id",
    "X-Xet-",
)
_COPIED = (
    "artifactCeilingBytes",
    "cleanupPolicy",
    "files",
    "fileCount",
    "governance",
    "graphInspectionPolicy",
    "licenseEvidence",
    "loadProofPolicy",
    "promotionPolicy",
    "protocol",
    "recoveryPolicy",
    "requiredLogicalBytes",
    "runtimeCompatibility",
    "sealPolicy",
    "sourceUrlTemplate",
    "storagePolicy",
    "transferPolicy",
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
_PRE_TERMINALS = (
    "approval-withheld",
    "preflight-failed-before-approval",
    "retention-precondition-failed",
)
_POST_FAILURES: dict[str, tuple[str, ...]] = {
    "cleanup-required": _POST[1:],
    "custom-operator-unresolved": ("inspecting",),
    "external-data-escape": ("inspecting",),
    "inspection-failed": ("inspecting",),
    "inventory-mismatch": ("verifying",),
    "load-proof-failed": ("load-proof-pending",),
    "local-digest-mismatch": ("verifying",),
    "promotion-failed": ("promotion-ready",),
    "provider-unresolved": ("inspecting",),
    "seal-failed": ("load-proof-passed",),
    "size-mismatch": ("transferring", "verifying"),
    "transfer-rejected": ("transferring",),
    "upstream-identity-mismatch": ("verifying",),
}


class CorrectedPlanError(ValueError):
    """The replacement plan failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def frozen_authority() -> dict[str, Any]:
    """Return the authority fields this Session cannot grant."""
    return {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "empiricalScreenPassed": False,
        "graphLoaded": False,
        "modelSessionCreated": False,
        "operatorApproval": "not-issued",
        "payloadBytesTransferred": 0,
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "weightedScore": None,
    }


def transition_table() -> tuple[tuple[str, str], ...]:
    """Legal edges. Pre-approval failure does not require an approval."""
    pre = [("planned", "awaiting-operator-approval"), ("awaiting-operator-approval", "approved")]
    pre.extend(("awaiting-operator-approval", terminal) for terminal in _PRE_TERMINALS)
    post = [(_POST[index], _POST[index + 1]) for index in range(len(_POST) - 1)]
    failures = [
        (source, failure) for failure, sources in _POST_FAILURES.items() for source in sources
    ]
    return tuple(pre + post + failures)


def corrected_transition(current: str, nxt: str) -> str:
    """Accept one legal edge. The historical name `preflight-failed` is absent."""
    if current == "preflight-failed" or nxt == "preflight-failed":
        raise CorrectedPlanError("historical-state")
    if (current, nxt) not in transition_table():
        raise CorrectedPlanError("prohibited-transition")
    return nxt


def choose_runtime(inputs: Mapping[str, bool]) -> str:
    """Choose reuse only when durability is already proven without mutation."""
    controlled = inputs["ageCleanupControlled"] or inputs["durableGovernedLocation"]
    reuse = (
        inputs["packageIdentityMatches"]
        and inputs["closureMatches"]
        and controlled
        and inputs["readOnlyVisibilityProven"]
        and inputs["historicalCandidateMounted"] is False
        and inputs["proofRequiresMutationOrUnsupportedHostChange"] is False
    )
    if reuse:
        return REUSE_DECISION
    return FRESH_DECISION


def required_runtime_inputs() -> dict[str, bool]:
    """Record the Task 1 durability facts used to seal the decision."""
    return {
        "ageCleanupControlled": False,
        "closureMatches": True,
        "durableGovernedLocation": False,
        "historicalCandidateMounted": False,
        "packageIdentityMatches": True,
        "proofRequiresMutationOrUnsupportedHostChange": True,
        "readOnlyVisibilityProven": False,
    }


def build_disposition(old_plan: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Mark the loaded Track 12D plan consumed without editing its record."""
    old = load_smollm3_acquisition_plan() if old_plan is None else old_plan
    document: dict[str, Any] = {
        "historicalRecordModified": False,
        "planDigest": old["planDigest"],
        "recordKind": "consumed-plan-disposition",
        "reusable": False,
        "schemaVersion": "1.0.0",
        "sessionId": SESSION_ID,
        "status": "consumed",
    }
    document["dispositionDigest"] = sha256_text(canonical_dumps(document))
    return document


def build_runtime(review: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Seal the fresh-runtime decision from the Track 12E runtime record."""
    source = load_track12e_implementation_review() if review is None else review
    if review_digest(dict(source)) != source["reviewDigest"]:
        raise CorrectedPlanError("review-digest")
    evidence = source["runtimeEvidence"]
    inputs = required_runtime_inputs()
    if evidence["closureMatched"] is not True or inputs["closureMatches"] is not True:
        raise CorrectedPlanError("runtime")
    decision = choose_runtime(inputs)
    document: dict[str, Any] = {
        "acquiredInThisSession": False,
        "byteIdentityRemeasured": False,
        "closureDigest": evidence["closureDigest"],
        "decision": decision,
        "freshAcquisitionBoundary": "later-controlled-acquisition",
        "historicalAttemptId": evidence["runtimeAttemptId"],
        "inputs": inputs,
        "provider": evidence["provider"],
        "recordKind": "runtime-durability-decision",
        "runtimeVersion": evidence["runtimeVersion"],
        "schemaVersion": "1.0.0",
        "selectedForReuse": decision == REUSE_DECISION,
    }
    document["decisionDigest"] = sha256_text(canonical_dumps(document))
    return document


def build_route_evidence(root: Path | None = None) -> dict[str, Any]:
    """Load the sealed zero-body evidence and revalidate every chain."""
    document = _read(_EVIDENCE_RECORD, root)
    require_route_evidence(document)
    return document


def build_policy(root: Path | None = None) -> dict[str, Any]:
    """Load the historical-integrity policy and require its digest."""
    document = _read(_POLICY_RECORD, root)
    require_policy(document)
    return document


def build_plan(root: Path | None = None) -> dict[str, Any]:
    """Assemble the replacement plan from sealed records."""
    old = load_smollm3_acquisition_plan(root)
    evidence = build_route_evidence(root)
    policy = build_policy(root)
    disposition = _matching_record(
        _DISPOSITION_RECORD,
        build_disposition(old),
        "dispositionDigest",
        root,
    )
    runtime = _matching_record(_RUNTIME_RECORD, build_runtime(), "decisionDigest", root)
    if evidence["candidate"] != {
        "repository": old["candidateIdentity"]["repository"],
        "revision": old["candidateIdentity"]["revision"],
    }:
        raise CorrectedPlanError("candidate")
    if runtime["decision"] != FRESH_DECISION or runtime["selectedForReuse"] is not False:
        raise CorrectedPlanError("runtime")
    document: dict[str, Any] = {
        **frozen_authority(),
        **{key: _copy(old[key]) for key in _COPIED},
        "acquisitionPlanCreated": True,
        "attemptId": "not-issued",
        "attemptRoot": _attempt_root(old),
        "candidateIdentity": _copy(old["candidateIdentity"]),
        "disposition": DISPOSITION,
        "externalRootCreated": False,
        "failureCodes": list(FAILURE_CODES),
        "getRevalidatesBeforeBody": True,
        "historicalIntegrity": {
            "hostWriteBitsArePassFail": False,
            "policyDigest": policy["policyDigest"],
        },
        "historicalStateNamesReinterpreted": False,
        "hostPathsInModuleConstants": False,
        "loopRule": LOOP_RULE,
        "normalizationVersion": NORMALIZATION_VERSION,
        "oldPlan": {
            "dispositionDigest": disposition["dispositionDigest"],
            "historicalRecordModified": False,
            "planDigest": disposition["planDigest"],
            "reusable": False,
            "status": "consumed",
        },
        "parameterization": {
            "candidateIdentitySource": "sealed-historical-plan",
            "commitPinsInModuleConstants": False,
            "deliveryHostsInModuleConstants": False,
            "inventorySource": "sealed-historical-plan",
            "outputRecordSource": "validated-record-path",
            "rootPolicySource": "sealed-historical-plan",
            "routeClassSource": "sealed-route-evidence",
            "runtimeBindingSource": "sealed-review-record",
        },
        "planStatus": "awaiting-operator-approval",
        "planVersion": "1.0.0",
        "recordKind": "corrected-acquisition-plan",
        "routeClasses": _copy(evidence["routeClasses"]),
        "routeEvidenceDigest": evidence["evidenceDigest"],
        "runtimeDurability": {
            "acquiredInThisSession": False,
            "decision": runtime["decision"],
            "decisionDigest": runtime["decisionDigest"],
            "freshAcquisitionBoundary": runtime["freshAcquisitionBoundary"],
        },
        "schemaVersion": "1.0.0",
        "sessionId": SESSION_ID,
        "stateMachine": {
            "checkpointState": "awaiting-operator-approval",
            "historicalPreflightFailedReused": False,
            "postApproval": list(_POST),
            "preApproval": ["planned", "awaiting-operator-approval"],
            "preApprovalTerminals": list(_PRE_TERMINALS),
            "recovery": {
                "failureIsTerminal": True,
                "inferSuccessFromPresence": False,
                "promoteFromRecovery": False,
                "reuseConsumedAttempt": False,
            },
            "transitions": [
                {"from": source, "to": target} for source, target in transition_table()
            ],
        },
        "workflowGovernanceIndexUpdated": False,
    }
    _reject_sensitive(document)
    if document["storagePolicy"]["actualFreeSpaceStatus"] != "pending":
        raise CorrectedPlanError("free-space")
    if document["attemptRoot"]["hostPathCommitted"] is not False:
        raise CorrectedPlanError("root")
    document["planDigest"] = sha256_text(canonical_dumps(document))
    return document


def build_checkpoint(root: Path | None = None) -> dict[str, Any]:
    """Seal the operator checkpoint. Approval stays not issued."""
    plan = build_plan(root)
    document: dict[str, Any] = {
        **frozen_authority(),
        "actualFreeSpace": "pending",
        "attemptId": "not-issued",
        "checkpointStatus": "awaiting-operator-approval",
        "historicalIntegrityDigest": plan["historicalIntegrity"]["policyDigest"],
        "oldPlanReusable": False,
        "oldPlanStatus": plan["oldPlan"]["status"],
        "planDigest": plan["planDigest"],
        "proposedRoots": "pending",
        "recordKind": "corrected-operator-checkpoint",
        "routeClassTable": _copy(plan["routeClasses"]),
        "routeEvidenceDigest": plan["routeEvidenceDigest"],
        "runtimeDecision": plan["runtimeDurability"]["decision"],
        "schemaVersion": "1.0.0",
        "sessionId": SESSION_ID,
    }
    _reject_sensitive(document)
    document["checkpointDigest"] = sha256_text(canonical_dumps(document))
    return document


def evidence_schema() -> dict[str, Any]:
    """Closed schema for the zero-body route evidence."""
    return _closed_schema(
        EVIDENCE_SCHEMA,
        "Zero-body acquisition route evidence",
        build_route_evidence(),
    )


def policy_schema() -> dict[str, Any]:
    """Closed schema for the historical-integrity policy."""
    return _closed_schema(POLICY_SCHEMA, "Historical artifact integrity policy", build_policy())


def plan_schema() -> dict[str, Any]:
    """Closed schema for the replacement acquisition plan."""
    return _closed_schema(PLAN_SCHEMA, "Corrected SmolLM3 acquisition plan", build_plan())


def checkpoint_schema() -> dict[str, Any]:
    """Closed schema for the replacement operator checkpoint."""
    return _closed_schema(
        CHECKPOINT_SCHEMA,
        "Corrected acquisition operator checkpoint",
        build_checkpoint(),
    )


def load_corrected_plan(root: Path | None = None) -> dict[str, Any]:
    """Load the replacement plan and refuse drift."""
    document = build_plan(root)
    if _read(_PLAN_RECORD, root) != document:
        raise CorrectedPlanError("record-drift")
    _validate(PLAN_SCHEMA, document)
    return document


def load_corrected_checkpoint(root: Path | None = None) -> dict[str, Any]:
    """Load the replacement checkpoint and refuse drift."""
    document = build_checkpoint(root)
    if _read(_CHECKPOINT_RECORD, root) != document:
        raise CorrectedPlanError("record-drift")
    _validate(CHECKPOINT_SCHEMA, document)
    if document["operatorApproval"] != "not-issued" or document["attemptId"] != "not-issued":
        raise CorrectedPlanError("approval")
    if document["payloadTransferAuthorized"] is not False:
        raise CorrectedPlanError("transfer")
    return document


def load_route_evidence(root: Path | None = None) -> dict[str, Any]:
    """Load route evidence through its closed schema."""
    document = build_route_evidence(root)
    _validate(EVIDENCE_SCHEMA, document)
    return document


def load_historical_policy(root: Path | None = None) -> dict[str, Any]:
    """Load the historical-integrity policy through its closed schema."""
    document = build_policy(root)
    _validate(POLICY_SCHEMA, document)
    return document


def register(commands: Any) -> None:
    """Add the Track 12F validator. It does not contact a network or call Run."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: Any) -> dict[str, Any]:
    """Validate the replacement plan and checkpoint."""
    if command not in VALIDATION:
        raise KeyError(command)
    plan = load_corrected_plan()
    checkpoint = load_corrected_checkpoint()
    load_route_evidence()
    load_historical_policy()
    return {
        "acquisitionAuthorized": False,
        "attemptId": "not-issued",
        "calibrationStatus": "not-approved",
        "checkpointDigest": checkpoint["checkpointDigest"],
        "comparisonWinner": None,
        "disposition": plan["disposition"],
        "oldPlanStatus": plan["oldPlan"]["status"],
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "planDigest": plan["planDigest"],
        "productionReady": False,
        "runtimeDecision": plan["runtimeDurability"]["decision"],
        "selectionOutcome": "no-selection",
        "status": "ok",
    }


def _attempt_root(old: Mapping[str, Any]) -> dict[str, Any]:
    root = cast(dict[str, Any], _copy(old["attemptRoot"]))
    root["attemptId"] = "not-issued"
    root["created"] = False
    root["deviceIdentityCommitted"] = False
    root["hostPathCommitted"] = False
    return root


def _matching_record(
    relative: Path,
    expected: Mapping[str, Any],
    digest_field: str,
    root: Path | None,
) -> dict[str, Any]:
    loaded = _read(relative, root)
    if loaded != expected or loaded.get(digest_field) != expected[digest_field]:
        raise CorrectedPlanError("record-drift")
    return loaded


def _copy(value: object) -> Any:
    loaded = json.loads(json.dumps(value))
    return cast(Any, loaded)


def _read(relative: Path, root: Path | None) -> dict[str, Any]:
    base = repo_root() if root is None else root
    loaded = json.loads((base / relative).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise CorrectedPlanError("record-type")
    return loaded


def _reject_sensitive(document: Mapping[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _BANNED):
        raise CorrectedPlanError("sensitive")
    if "actualFreeBytes" in text or '"deviceId"' in text or "observedAt" in text:
        raise CorrectedPlanError("machine-specific")


def _validate(schema_name: str, document: Mapping[str, Any]) -> None:
    try:
        validate(schema_name, document)
    except SchemaValidationError as exc:
        raise CorrectedPlanError("schema") from exc


def _closed_schema(schema_name: str, title: str, document: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"urn:patchpilot-intelligence-evals:schema:{schema_name}:v1",
        "additionalProperties": False,
        "properties": {key: _schema_value(document[key]) for key in sorted(document)},
        "required": sorted(document),
        "title": title,
        "type": "object",
    }


def _schema_value(value: object) -> dict[str, Any]:
    if isinstance(value, dict):
        return {
            "additionalProperties": False,
            "properties": {key: _schema_value(value[key]) for key in sorted(value)},
            "required": sorted(value),
            "type": "object",
        }
    if isinstance(value, list):
        return _schema_array(value)
    if isinstance(value, bool):
        return {"const": value}
    if isinstance(value, int) and not isinstance(value, bool):
        return {"const": value}
    if isinstance(value, str):
        return {"const": value}
    if value is None:
        return {"const": None}
    raise CorrectedPlanError("schema-type")


def _schema_array(values: list[Any]) -> dict[str, Any]:
    if not values:
        return {"items": False, "maxItems": 0, "type": "array"}
    return {
        "items": False,
        "maxItems": len(values),
        "minItems": len(values),
        "prefixItems": [_schema_value(item) for item in values],
        "type": "array",
    }


def _write(path: Path, document: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(canonical_dumps(document) + "\n", encoding="utf-8")
