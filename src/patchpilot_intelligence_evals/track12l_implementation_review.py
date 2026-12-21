"""Principal Architect acceptance of the Track 12L runtime-acquisition failure.

The review reads sealed records. It does not transfer a payload, resume the
consumed attempt, mutate an external root, load a graph, create a session, or
call Run. It does not modify the executor provider binding.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    DISPOSITION as PLAN_DISPOSITION,
)
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    load_plan,
)
from patchpilot_intelligence_evals.restored_source_execution import (
    APPROVAL_TIME,
    ATTEMPT_ID,
    CHECKPOINT_DIGEST,
    EVIDENCE_MANIFEST_DIGEST,
    EVIDENCE_SET_DIGEST,
    IDENTITY_DIGEST,
    INVENTORY_DIGEST,
    PAYLOAD_MANIFEST_DIGEST,
    PLAN_DIGEST,
    SOURCE_AUTHORITY_DIGEST,
)
from patchpilot_intelligence_evals.runtime_dependency_closure import LIBRARY_NAME
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_BYTES,
    ARCHIVE_NAME,
    ARCHIVE_SHA256,
    CLOSURE_DIGEST,
    LIBRARY_SHA256,
    PROVIDER,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)

SCHEMA_NAME = "track12l-implementation-review"
_RECORD = Path("candidates/authorization/track12l-implementation-review.json")
REVIEW_DATE = "2026-12-11"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
SESSION_ID = "intelligence-track-12l"
VERDICT = "RUNTIME ACQUISITION FAILED"
DISPOSITION = "runtime-acquisition-failed"
FAILURE_CODE = "provider-unresolved"
ATTEMPT_STATE = "transfer-rejected"
PROVIDER_BINDING = "unresolved"
EXPECTED_TABLE_MEMBER = "SessionOptionsAppendExecutionProvider_CPU"
VERSIONED_GLOBAL_SYMBOL = "OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1"
ORT_API_VERSION = 31
ORT_API_SLOT_COUNT = 417
LIBRARY_BYTES = 29_345_384
RUNTIME_ARCHIVE_BYTES_ACCEPTED = ARCHIVE_BYTES
CANDIDATE_BYTES_TRANSFERRED = 0
_SCOPE = (
    "This acceptance records that the Track 12L runtime acquisition failed. "
    "The failure code is provider-unresolved. The approved attempt is consumed "
    "and is not resumable. The runtime archive and extracted library match "
    "their sealed SHA-256 identities. An independent read of the preserved "
    "library matches the sealed dependency closure. The executor stopped "
    "before that closure check because OrtApi has no member named "
    "SessionOptionsAppendExecutionProvider_CPU. The library exports "
    "OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1. That symbol "
    "does not prove a safe provider invocation, and the absent table member "
    "does not classify CPUExecutionProvider as unavailable. The archive is "
    "not classified as corrupt or incompatible. This acceptance does not "
    "modify the executor provider binding, bypass the failed check, authorize "
    "another transfer, load a graph, create a session, call Run, select a "
    "candidate, or mark production ready."
)
_DISTINCTIONS: tuple[tuple[str, str], ...] = (
    (
        "verified-runtime-archive-and-library",
        (
            "The runtime archive and the extracted library match their sealed "
            "SHA-256 identities. That match is a verified digest result. It "
            "does not classify the archive as corrupt or incompatible."
        ),
    ),
    (
        "independently-matching-dependency-closure",
        (
            "An independent read of the preserved library resolved the sealed "
            "dependency closure. The executor did not reach its own closure "
            "check."
        ),
    ),
    (
        "unresolved-provider-api-binding",
        (
            "The executor expected OrtApi member "
            "SessionOptionsAppendExecutionProvider_CPU. That member is absent "
            "from 417 slots. The versioned global symbol is present. Neither "
            "fact establishes a safe CPUExecutionProvider invocation."
        ),
    ),
    (
        "failed-acquisition-attempt",
        (
            "The approved attempt is consumed in state transfer-rejected. It "
            "must not be resumed. Candidate bytes, graph inspection, load "
            "proof, seals, and promotion did not occur."
        ),
    ),
)
_CORRECTIONS: tuple[tuple[str, str], ...] = (
    (
        "inspect-c-api-header",
        (
            "Inspect the exact ONNX Runtime v1.31.1 C API header before any "
            "corrected binding is adopted."
        ),
    ),
    (
        "establish-registration-mechanism",
        (
            "Establish whether CPU provider registration is supported through "
            "a directly exported function, a documented OrtApi member, or "
            "another official mechanism."
        ),
    ),
    (
        "bind-signature-and-abi",
        "Bind the exact signature and ABI of the supported mechanism.",
    ),
    (
        "preserve-cpu-only-authority",
        "Preserve CPUExecutionProvider-only authority.",
    ),
    (
        "exclude-gpu-and-custom-providers",
        "Verify that no GPU or custom provider becomes available.",
    ),
    (
        "synthetic-binding-test",
        (
            "Test the corrected binding with synthetic or otherwise "
            "non-consequential evidence before another acquisition attempt."
        ),
    ),
    (
        "fresh-plan-and-checkpoint",
        ("Require a fresh plan and a fresh operator checkpoint before any new transfer."),
    ),
)


class ReviewError(ValueError):
    """A Track 12L review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_track12l_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    plan = load_plan()
    _require_plan(plan)
    document: dict[str, Any] = {
        "acquisitionAuthorized": False,
        "acquisitionDisposition": DISPOSITION,
        "approvalBinding": _approval_binding(),
        "archiveEvidence": _archive_evidence(),
        "attemptConsumed": True,
        "attemptId": ATTEMPT_ID,
        "attemptResumable": False,
        "attemptState": ATTEMPT_STATE,
        "authorizedScope": _SCOPE,
        "calibrationStatus": "not-approved",
        "candidateAcquisition": _candidate_acquisition(),
        "candidateExecuted": False,
        "candidateVerificationSeal": "not-issued",
        "closeoutDigest": "not-issued",
        "committedPlanDisposition": PLAN_DISPOSITION,
        "committedPlanOperatorApproval": "not-issued",
        "comparisonWinner": None,
        "corrections": _corrections(),
        "decidingGate": FAILURE_CODE,
        "dependencyClosure": _dependency_closure(),
        "distinctions": _distinctions(),
        "empiricalScreenPassed": False,
        "executorProviderBindingModified": False,
        "failedCheckBypassed": False,
        "failureCode": FAILURE_CODE,
        "freshOperatorCheckpointRequired": True,
        "freshPlanRequired": True,
        "graphInspection": "not-started",
        "graphLoaded": False,
        "historicalRecordsModified": False,
        "libraryEvidence": _library_evidence(),
        "loadProof": _load_proof(),
        "modelSessionCreated": False,
        "planDigest": PLAN_DIGEST,
        "planRecordRewritten": False,
        "productionReady": False,
        "promotion": "not-attempted",
        "providerBinding": _provider_binding(),
        "replacementPlanDigest": "not-issued",
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": REVIEW_STATUS,
        "runInvoked": False,
        "runtimeVerificationSeal": "not-issued",
        "schemaVersion": "1.0.0",
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "verdict": VERDICT,
        "weightedScore": None,
    }
    _require_frozen(document)
    reject_sensitive(document)
    return document


def build_track12l_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12l_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12l_review(document)
    return document


def seal_track12l_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12l_implementation_review())
    require_track12l_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12l_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12l_implementation_review_uncached, root)


def _load_track12l_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12l_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12l_review(document: Mapping[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12l_implementation_review():
        raise ReviewError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(dict(document)):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12L implementation review",
        seal_track12l_implementation_review(),
    )


def _expect(condition: bool, code: str) -> None:
    if not condition:
        raise ReviewError(code)


def _mapping(value: object, code: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ReviewError(code)
    return value


def _require_plan(plan: Mapping[str, Any]) -> None:
    runtime = _mapping(plan.get("runtimeSource"), "runtime")
    _expect(plan.get("planDigest") == PLAN_DIGEST, "plan")
    _expect(plan.get("sessionId") == SESSION_ID, "plan")
    _expect(plan.get("disposition") == PLAN_DISPOSITION, "plan")
    _expect(plan.get("operatorApproval") == "not-issued", "plan-approval")
    _expect(plan.get("attemptId") == "not-issued", "plan-attempt")
    _expect(plan.get("attemptConsumed") is False, "plan-attempt")
    _expect(plan.get("payloadTransferAuthorized") is False, "plan")
    _expect(plan.get("acquisitionAuthorized") is False, "plan")
    _expect(plan.get("productionReady") is False, "frozen")
    _expect(plan.get("selectionOutcome") == "no-selection", "frozen")
    _expect(plan.get("candidateExecuted") is False, "frozen")
    _expect(plan.get("empiricalScreenPassed") is False, "frozen")
    _expect(plan.get("weightedScore") is None, "frozen")
    _expect(plan.get("calibrationStatus") == "not-approved", "frozen")
    _expect(plan.get("comparisonWinner") is None, "frozen")
    _expect(plan.get("runInvoked") is False, "frozen")
    _expect(plan.get("graphLoaded") is False, "frozen")
    _expect(plan.get("modelSessionCreated") is False, "frozen")
    _expect(plan.get("evidenceSetDigest") == EVIDENCE_SET_DIGEST, "authority")
    _expect(plan.get("inventoryDigest") == INVENTORY_DIGEST, "inventory")
    _expect(runtime.get("archiveName") == ARCHIVE_NAME, "archive")
    _expect(runtime.get("archiveBytes") == ARCHIVE_BYTES, "archive")
    _expect(runtime.get("archiveSha256") == ARCHIVE_SHA256, "archive")
    _expect(runtime.get("libraryName") == LIBRARY_NAME, "library")
    _expect(runtime.get("librarySha256") == LIBRARY_SHA256, "library")
    _expect(runtime.get("closureDigest") == CLOSURE_DIGEST, "closure")
    _expect(runtime.get("provider") == PROVIDER, "provider")
    _expect(runtime.get("sourceAuthorityDigest") == SOURCE_AUTHORITY_DIGEST, "authority")


def _require_frozen(document: Mapping[str, Any]) -> None:
    _expect(document.get("verdict") == VERDICT, "verdict")
    _expect(document.get("failureCode") == FAILURE_CODE, "failure")
    _expect(document.get("attemptState") == ATTEMPT_STATE, "attempt")
    _expect(document.get("attemptConsumed") is True, "attempt")
    _expect(document.get("attemptResumable") is False, "attempt")
    _expect(document.get("attemptId") == ATTEMPT_ID, "attempt")
    _expect(document.get("approvalBinding") == _approval_binding(), "approval")
    _expect(document.get("providerBinding") == _provider_binding(), "provider")
    _expect(document.get("executorProviderBindingModified") is False, "binding")
    _expect(document.get("failedCheckBypassed") is False, "binding")
    _expect(document.get("candidateAcquisition") == _candidate_acquisition(), "candidate")
    _expect(document.get("graphInspection") == "not-started", "graph")
    _expect(document.get("graphLoaded") is False, "graph")
    _expect(document.get("loadProof") == _load_proof(), "load")
    _expect(document.get("modelSessionCreated") is False, "load")
    _expect(document.get("runInvoked") is False, "load")
    _expect(document.get("runtimeVerificationSeal") == "not-issued", "seal")
    _expect(document.get("candidateVerificationSeal") == "not-issued", "seal")
    _expect(document.get("promotion") == "not-attempted", "promotion")
    _expect(document.get("closeoutDigest") == "not-issued", "closeout")
    _expect(document.get("selectionOutcome") == "no-selection", "frozen")
    _expect(document.get("productionReady") is False, "frozen")
    _expect(document.get("candidateExecuted") is False, "frozen")
    _expect(document.get("empiricalScreenPassed") is False, "frozen")
    _expect(document.get("weightedScore") is None, "frozen")
    _expect(document.get("calibrationStatus") == "not-approved", "frozen")
    _expect(document.get("comparisonWinner") is None, "frozen")
    _expect(document.get("acquisitionAuthorized") is False, "frozen")
    _expect(document.get("freshPlanRequired") is True, "correction")
    _expect(document.get("freshOperatorCheckpointRequired") is True, "correction")
    _expect(document.get("replacementPlanDigest") == "not-issued", "correction")
    _expect(document.get("historicalRecordsModified") is False, "historical")
    _expect(document.get("planRecordRewritten") is False, "plan")
    _expect(document.get("committedPlanOperatorApproval") == "not-issued", "plan-approval")


def _approval_binding() -> dict[str, Any]:
    return {
        "approvalTime": APPROVAL_TIME,
        "binding": "valid",
        "checkpointDigest": CHECKPOINT_DIGEST,
        "checkpointRewritten": False,
        "committedPlanOperatorApproval": "not-issued",
        "evidenceManifestDigest": EVIDENCE_MANIFEST_DIGEST,
        "evidenceSetDigest": EVIDENCE_SET_DIGEST,
        "identityDigest": IDENTITY_DIGEST,
        "inventoryDigest": INVENTORY_DIGEST,
        "payloadManifestDigest": PAYLOAD_MANIFEST_DIGEST,
        "planDigest": PLAN_DIGEST,
        "singleUse": True,
        "sourceAuthorityDigest": SOURCE_AUTHORITY_DIGEST,
    }


def _archive_evidence() -> dict[str, Any]:
    return {
        "archiveBytes": ARCHIVE_BYTES,
        "archiveName": ARCHIVE_NAME,
        "bytesAccepted": RUNTIME_ARCHIVE_BYTES_ACCEPTED,
        "classification": "verified-digest-match",
        "corrupt": False,
        "incompatible": False,
        "sha256": ARCHIVE_SHA256,
        "sha256Status": "matched",
    }


def _library_evidence() -> dict[str, Any]:
    return {
        "bytes": LIBRARY_BYTES,
        "classification": "verified-digest-match",
        "extractedSharedLibraryCount": 1,
        "libraryName": LIBRARY_NAME,
        "sha256": LIBRARY_SHA256,
        "sha256Status": "matched",
    }


def _dependency_closure() -> dict[str, Any]:
    return {
        "classification": "independently-matched",
        "closureDigest": CLOSURE_DIGEST,
        "reachedByExecutor": False,
        "status": "matched",
    }


def _provider_binding() -> dict[str, Any]:
    return {
        "binding": PROVIDER_BINDING,
        "cpuExecutionProviderAvailability": "not-determined",
        "documentationCommentAdoptedAsInvocationContract": False,
        "expectedTableMember": EXPECTED_TABLE_MEMBER,
        "expectedTableMemberPresent": False,
        "expectedTableMemberOccursOnlyInsideGlobalName": True,
        "functionPrototypePresent": False,
        "globalNameHeaderOccurrenceCount": 1,
        "globalNameOccurrenceKind": "create-session-options-documentation-comment",
        "gpuOrCustomProviderAvailabilityEvaluated": False,
        "gpuOrCustomProviderInvoked": False,
        "ortApiSlotCount": ORT_API_SLOT_COUNT,
        "ortApiVersion": ORT_API_VERSION,
        "ortGetApiBasePresent": True,
        "provider": PROVIDER,
        "versionedGlobalSymbol": VERSIONED_GLOBAL_SYMBOL,
        "versionedGlobalSymbolPresent": True,
        "versionedSymbolProvesSafeInvocation": False,
    }


def _candidate_acquisition() -> dict[str, Any]:
    return {
        "bytesTransferred": CANDIDATE_BYTES_TRANSFERRED,
        "quarantine": "empty",
        "started": False,
    }


def _load_proof() -> dict[str, Any]:
    return {
        "externalDataConfinement": "not-evaluated",
        "result": "not-started",
        "runInvoked": False,
        "sessionCreated": False,
    }


def _distinctions() -> list[dict[str, str]]:
    return [
        {"distinctionId": identifier, "statement": statement}
        for identifier, statement in _DISTINCTIONS
    ]


def _corrections() -> list[dict[str, Any]]:
    return [
        {
            "appliedInTrack12l": False,
            "correctionId": identifier,
            "performed": False,
            "statement": statement,
        }
        for identifier, statement in _CORRECTIONS
    ]
