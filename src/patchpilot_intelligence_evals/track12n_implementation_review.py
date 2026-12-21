"""Principal Architect acceptance of the Track 12N candidate-acquisition failure.

The review reads sealed records. It does not transfer a payload, resume the
consumed attempt, modify the inventory comparator, mutate an external root,
load a graph, create a session, or call Run.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    C_API_SHA256,
    CXX_SHA256,
    FACTORY_SHA256,
    SESSION_ID,
    load_plan,
)
from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    DISPOSITION as PLAN_DISPOSITION,
)
from patchpilot_intelligence_evals.corrected_abi_execution import (
    ABI_CONTRACT_DIGEST,
    APPROVAL_TIME,
    APPROVER,
    ATTEMPT_ID,
    CHECKPOINT_DIGEST,
    EVIDENCE_MANIFEST_DIGEST,
    EVIDENCE_SET_DIGEST,
    IDENTITY_DIGEST,
    INVENTORY_DIGEST,
    PAYLOAD_MANIFEST_DIGEST,
    PLAN_DIGEST,
    ROUTE_OBSERVATION_DIGEST,
    SOURCE_AUTHORITY_DIGEST,
)
from patchpilot_intelligence_evals.cpu_provider_abi import VERSIONED_SYMBOL
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    EXPECTED_FILE_COUNT,
    EXPECTED_LOGICAL_BYTES,
)
from patchpilot_intelligence_evals.runtime_dependency_closure import LIBRARY_NAME
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_BYTES,
    ARCHIVE_NAME,
    ARCHIVE_SHA256,
    CLOSURE_DIGEST,
    LIBRARY_SHA256,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_builder, cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)

SCHEMA_NAME = "track12n-implementation-review"
_RECORD = Path("candidates/authorization/track12n-implementation-review.json")
REVIEW_DATE = "2026-12-18"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
VERDICT = "CANDIDATE ACQUISITION FAILED"
DISPOSITION = "candidate-acquisition-failed"
FAILURE_CODE = "inventory-mismatch"
ATTEMPT_STATE = "transfer-rejected"
ATTEMPT_PHASE = "candidate"
CHECKPOINT_REVIEW = "approved"
CHECKPOINT_VERDICT = "APPROVED FOR EXPLICIT OPERATOR AUTHORIZATION"
LIBRARY_BYTES = 29_345_384
ACCEPTED_BODY_BYTES = ARCHIVE_BYTES + EXPECTED_LOGICAL_BYTES
_PLAN_ORDER: tuple[str, ...] = (
    "onnx/model_q4.onnx",
    "onnx/model_q4.onnx_data",
    "tokenizer.json",
    "tokenizer_config.json",
    "chat_template.jinja",
    "config.json",
    "special_tokens_map.json",
    "generation_config.json",
)
_SORTED_ORDER: tuple[str, ...] = tuple(sorted(_PLAN_ORDER))
# path, bytes, observed SHA-256, plan expectedLocalSha256, upstream identity
_CANDIDATE_ROWS: tuple[tuple[str, int, str, str | None, str], ...] = (
    (
        "onnx/model_q4.onnx",
        300_023,
        "bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d",
        "bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d",
        "sha256",
    ),
    (
        "onnx/model_q4.onnx_data",
        2_842_501_120,
        "0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488",
        "0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488",
        "sha256",
    ),
    (
        "tokenizer.json",
        11_574_059,
        "900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2",
        "900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2",
        "sha256",
    ),
    (
        "tokenizer_config.json",
        56_919,
        "0f0673f9fa75dec75a5a4355187a9b5da6a07416cfd9f2b3b39e2a7f0d8d59d6",
        None,
        "unavailable",
    ),
    (
        "chat_template.jinja",
        5_575,
        "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec",
        "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec",
        "canonical-template-digest",
    ),
    (
        "config.json",
        2_056,
        "785178cae2140c0fe64dd7cf1f8ddb12c79f180661643ed6f08900960f261745",
        None,
        "unavailable",
    ),
    (
        "special_tokens_map.json",
        289,
        "12403efb970f069ba62ddf3b66166a27254be4a198166b61ad1ee604bd3a4515",
        None,
        "unavailable",
    ),
    (
        "generation_config.json",
        182,
        "3458d62b3f9654f4bbe285223b0f4e5a1e67cae61c92bb6aeaadf04468bf9e01",
        None,
        "unavailable",
    ),
)
_SCOPE = (
    "This acceptance records that the Track 12N candidate acquisition failed. "
    "The failure code is inventory-mismatch. The approved attempt is consumed "
    "and is not resumable. The runtime archive, runtime library, and dependency "
    "closure match their sealed identities. The corrected CPU ABI static check "
    "passed. Dynamic provider binding was not verified. All eight candidate "
    "files match their expected sizes and SHA-256 identities. Inventory "
    "membership is consistent with the expected paths. The executor compared a "
    "sorted filesystem directory walk with the plan file order and rejected "
    "that comparison. The sorted walk equals the sorted plan paths. No "
    "unexpected file or symlink was reported. This is an inventory-ordering "
    "implementation defect. It is not evidence of artifact corruption. This "
    "acceptance does not mark the inventory verification gate passed, does not "
    "modify the inventory comparator, does not bypass the failed check, does "
    "not resume the consumed attempt, does not authorize another transfer, "
    "does not load a graph, does not create a session, does not call Run, does "
    "not issue a verification seal, does not promote either artifact, does not "
    "select a candidate, and does not mark production ready."
)
_DISTINCTIONS: tuple[tuple[str, str], ...] = (
    (
        "verified-runtime-bytes",
        (
            "The runtime archive, the extracted library, and the dependency "
            "closure match their sealed identities. The corrected CPU ABI "
            "static check passed. Dynamic provider binding was not verified."
        ),
    ),
    (
        "verified-candidate-byte-identities",
        (
            "The quarantine contains the eight expected regular files. Every "
            "expected size matches. Every expected SHA-256 matches. No "
            "unexpected file or symlink was reported."
        ),
    ),
    (
        "inventory-ordering-implementation-defect",
        (
            "The directory walk was sorted and the plan inventory retained its "
            "original order. Comparing those sequences produced "
            "inventory-mismatch. The observed sorted paths equal the sorted "
            "expected paths. The inventory verification gate stays failed."
        ),
    ),
    (
        "failed-acquisition-attempt",
        (
            "The approved attempt is consumed in state transfer-rejected. It "
            "must not be resumed. Graph inspection, external-data confinement, "
            "session creation, Run, seals, and promotion did not occur."
        ),
    ),
)
_CORRECTIONS: tuple[tuple[str, str], ...] = (
    (
        "compare-membership-independent-of-order",
        "Compare inventory membership independently of enumeration order.",
    ),
    (
        "reject-duplicate-relative-paths",
        "Reject duplicate relative paths.",
    ),
    (
        "reject-unexpected-paths",
        "Reject unexpected paths.",
    ),
    (
        "reject-missing-paths",
        "Reject missing paths.",
    ),
    (
        "validate-exact-file-types",
        "Validate exact file types.",
    ),
    (
        "validate-exact-sizes",
        "Validate exact sizes.",
    ),
    (
        "validate-exact-sha256",
        "Validate exact SHA-256 values.",
    ),
    (
        "reject-symlink-and-path-traversal",
        "Reject symlink and path traversal.",
    ),
    (
        "canonical-ordering-for-serialization-only",
        "Use deterministic canonical ordering only for serialization.",
    ),
    (
        "preserve-sealed-plan-identity",
        "Preserve the sealed acquisition-plan identity.",
    ),
    (
        "synthetic-shuffled-order-regression-tests",
        "Provide synthetic shuffled-order regression tests.",
    ),
    (
        "fresh-plan-and-checkpoint",
        (
            "Require a fresh plan and a fresh operator checkpoint before any "
            "new transfer. The correction does not authorize reuse of the "
            "consumed attempt."
        ),
    ),
)


class ReviewError(ValueError):
    """A Track 12N review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_track12n_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    plan = load_plan()
    _require_plan(plan)
    document: dict[str, Any] = {
        "abiContractDigest": ABI_CONTRACT_DIGEST,
        "acceptedBodyBytes": ACCEPTED_BODY_BYTES,
        "acquisitionAuthorized": False,
        "acquisitionDisposition": DISPOSITION,
        "approvalBinding": _approval_binding(),
        "archiveEvidence": _archive_evidence(),
        "artifactCorruption": False,
        "attemptConsumed": True,
        "attemptId": ATTEMPT_ID,
        "attemptPhase": ATTEMPT_PHASE,
        "attemptResumable": False,
        "attemptReuseAuthorized": False,
        "attemptState": ATTEMPT_STATE,
        "authorizedScope": _SCOPE,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "candidateFiles": _candidate_files(),
        "candidateLogicalBytes": EXPECTED_LOGICAL_BYTES,
        "candidateVerificationSeal": "not-issued",
        "checkpointDigest": CHECKPOINT_DIGEST,
        "checkpointReview": _checkpoint_review(),
        "closeoutDigest": "not-issued",
        "committedPlanDisposition": PLAN_DISPOSITION,
        "committedPlanOperatorApproval": "not-issued",
        "comparisonWinner": None,
        "consumedAttemptReusable": False,
        "corrections": _corrections(),
        "cpuAbiStaticCheck": _cpu_abi_static_check(),
        "decidingGate": FAILURE_CODE,
        "dependencyClosure": _dependency_closure(),
        "distinctions": _distinctions(),
        "dynamicProviderBindingVerified": False,
        "empiricalScreenPassed": False,
        "executorInventoryComparatorModified": False,
        "failedCheckBypassed": False,
        "failureCode": FAILURE_CODE,
        "freshOperatorCheckpointRequired": True,
        "freshPlanRequired": True,
        "graphInspection": "not-started",
        "graphLoaded": False,
        "historicalRecordsModified": False,
        "inventoryDefect": _inventory_defect(),
        "libraryEvidence": _library_evidence(),
        "loadProof": _load_proof(),
        "modelSessionCreated": False,
        "planDigest": PLAN_DIGEST,
        "planRecordRewritten": False,
        "productionReady": False,
        "promotion": "not-attempted",
        "replacementPlanDigest": "not-issued",
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": REVIEW_STATUS,
        "runInvoked": False,
        "runtimeSourceDigest": SOURCE_AUTHORITY_DIGEST,
        "runtimeVerificationSeal": "not-issued",
        "sandboxLaunched": False,
        "schemaVersion": "1.0.0",
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "verdict": VERDICT,
        "weightedScore": None,
    }
    _require_frozen(document)
    reject_sensitive(document)
    return document


def build_track12n_implementation_review() -> dict[str, Any]:
    """Return the sealed document."""
    return cached_sealed_builder(_build_track12n_implementation_review_uncached)


def _build_track12n_implementation_review_uncached() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12n_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12n_review(document)
    return document


def seal_track12n_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12n_implementation_review())
    require_track12n_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12n_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12n_implementation_review_uncached, root)


def _load_track12n_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12n_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12n_review(document: Mapping[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12n_implementation_review():
        raise ReviewError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(dict(document)):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12N implementation review",
        seal_track12n_implementation_review(),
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
    abi = _mapping(plan.get("cpuProviderAbi"), "abi")
    files = plan.get("files")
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
    _expect(plan.get("logicalBytes") == EXPECTED_LOGICAL_BYTES, "inventory")
    _expect(abi.get("contractDigest") == ABI_CONTRACT_DIGEST, "abi")
    _expect(abi.get("mechanism") == "global-c-export", "abi")
    _expect(abi.get("versionedSymbol") == VERSIONED_SYMBOL, "abi")
    _expect(runtime.get("archiveName") == ARCHIVE_NAME, "archive")
    _expect(runtime.get("archiveBytes") == ARCHIVE_BYTES, "archive")
    _expect(runtime.get("archiveSha256") == ARCHIVE_SHA256, "archive")
    _expect(runtime.get("libraryName") == LIBRARY_NAME, "library")
    _expect(runtime.get("librarySha256") == LIBRARY_SHA256, "library")
    _expect(runtime.get("closureDigest") == CLOSURE_DIGEST, "closure")
    _expect(runtime.get("provider") == "CPUExecutionProvider", "provider")
    _expect(runtime.get("sourceAuthorityDigest") == SOURCE_AUTHORITY_DIGEST, "authority")
    _require_plan_files(files)


def _require_plan_files(files: object) -> None:
    if not isinstance(files, list) or len(files) != EXPECTED_FILE_COUNT:
        raise ReviewError("inventory")
    if tuple(str(row["path"]) for row in files) != _PLAN_ORDER:
        raise ReviewError("inventory")
    if _PLAN_ORDER == _SORTED_ORDER:
        raise ReviewError("inventory")
    if tuple(sorted(_PLAN_ORDER)) != _SORTED_ORDER:
        raise ReviewError("inventory")
    total = 0
    for row, expected in zip(files, _CANDIDATE_ROWS, strict=True):
        item = _mapping(row, "inventory")
        path, size, observed, plan_sha, upstream = expected
        _expect(item.get("path") == path, "inventory")
        _expect(item.get("expectedBytes") == size, "inventory")
        _expect(item.get("upstreamIdentity") == upstream, "inventory")
        _expect(item.get("expectedLocalSha256") == plan_sha, "inventory")
        total += size
        _ = observed
    _expect(total == EXPECTED_LOGICAL_BYTES, "inventory")


def _require_frozen(document: Mapping[str, Any]) -> None:
    _expect(document.get("verdict") == VERDICT, "verdict")
    _expect(document.get("failureCode") == FAILURE_CODE, "failure")
    _expect(document.get("attemptState") == ATTEMPT_STATE, "attempt")
    _expect(document.get("attemptPhase") == ATTEMPT_PHASE, "attempt")
    _expect(document.get("attemptConsumed") is True, "attempt")
    _expect(document.get("attemptResumable") is False, "attempt")
    _expect(document.get("attemptReuseAuthorized") is False, "attempt")
    _expect(document.get("consumedAttemptReusable") is False, "attempt")
    _expect(document.get("attemptId") == ATTEMPT_ID, "attempt")
    _expect(document.get("acceptedBodyBytes") == ACCEPTED_BODY_BYTES, "bytes")
    _expect(ACCEPTED_BODY_BYTES == 2_865_853_878, "bytes")
    _expect(document.get("approvalBinding") == _approval_binding(), "approval")
    _expect(document.get("checkpointReview") == _checkpoint_review(), "checkpoint")
    _expect(document.get("executorInventoryComparatorModified") is False, "comparator")
    _expect(document.get("failedCheckBypassed") is False, "comparator")
    _expect(document.get("artifactCorruption") is False, "inventory")
    _expect(document.get("inventoryDefect") == _inventory_defect(), "inventory")
    defect = _mapping(document.get("inventoryDefect"), "inventory")
    _expect(defect.get("inventoryVerificationGate") == "failed", "inventory")
    _expect(defect.get("inventoryOrderingComparison") == "failed", "inventory")
    _expect(document.get("candidateFiles") == _candidate_files(), "candidate")
    _expect(document.get("graphInspection") == "not-started", "graph")
    _expect(document.get("graphLoaded") is False, "graph")
    _expect(document.get("loadProof") == _load_proof(), "load")
    _expect(document.get("modelSessionCreated") is False, "load")
    _expect(document.get("runInvoked") is False, "load")
    _expect(document.get("sandboxLaunched") is False, "load")
    _expect(document.get("dynamicProviderBindingVerified") is False, "abi")
    _expect(document.get("cpuAbiStaticCheck") == _cpu_abi_static_check(), "abi")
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
    _expect(document.get("planDigest") == PLAN_DIGEST, "plan")
    _expect(document.get("checkpointDigest") == CHECKPOINT_DIGEST, "checkpoint")
    _expect(document.get("abiContractDigest") == ABI_CONTRACT_DIGEST, "abi")
    _expect(document.get("runtimeSourceDigest") == SOURCE_AUTHORITY_DIGEST, "authority")
    corrections = document.get("corrections")
    _expect(isinstance(corrections, list), "correction")
    if isinstance(corrections, list):
        _expect(all(item.get("performed") is False for item in corrections), "correction")
        _expect(
            all(item.get("appliedInTrack12n") is False for item in corrections),
            "correction",
        )
        _expect(
            all(item.get("authorizesAttemptReuse") is False for item in corrections),
            "correction",
        )


def _approval_binding() -> dict[str, Any]:
    return {
        "abiContractDigest": ABI_CONTRACT_DIGEST,
        "approvalTime": APPROVAL_TIME,
        "approver": APPROVER,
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
        "principalArchitectCheckpointReview": CHECKPOINT_REVIEW,
        "routeObservationDigest": ROUTE_OBSERVATION_DIGEST,
        "singleUse": True,
        "sourceAuthorityDigest": SOURCE_AUTHORITY_DIGEST,
    }


def _checkpoint_review() -> dict[str, str]:
    return {
        "reviewDate": REVIEW_DATE,
        "status": CHECKPOINT_REVIEW,
        "verdict": CHECKPOINT_VERDICT,
    }


def _archive_evidence() -> dict[str, Any]:
    return {
        "archiveBytes": ARCHIVE_BYTES,
        "archiveName": ARCHIVE_NAME,
        "bytesAccepted": ARCHIVE_BYTES,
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
        "symbol": VERSIONED_SYMBOL,
        "symbolCount": 1,
        "symbolStatus": "matched",
    }


def _dependency_closure() -> dict[str, Any]:
    return {
        "classification": "matched",
        "closureDigest": CLOSURE_DIGEST,
        "reachedByExecutor": True,
        "status": "matched",
    }


def _cpu_abi_static_check() -> dict[str, Any]:
    return {
        "cApiHeaderSha256": C_API_SHA256,
        "cApiHeaderStatus": "matched",
        "contractDigest": ABI_CONTRACT_DIGEST,
        "cxxInlineHeaderExecutorGate": False,
        "cxxInlineHeaderSha256": CXX_SHA256,
        "cxxInlineHeaderStatus": "matched",
        "dynamicProviderBindingVerified": False,
        "factoryHeaderSha256": FACTORY_SHA256,
        "factoryHeaderStatus": "matched",
        "result": "passed",
        "sandboxLaunched": False,
        "symbol": VERSIONED_SYMBOL,
        "symbolStatus": "matched",
    }


def _candidate_files() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path, size, observed, _plan_sha, upstream in _CANDIDATE_ROWS:
        rows.append(
            {
                "bytes": size,
                "localDigestRecorded": True,
                "path": path,
                "sha256": observed,
                "sha256Status": "matched",
                "sizeStatus": "matched",
                "upstreamIdentity": upstream,
            }
        )
    return rows


def _inventory_defect() -> dict[str, Any]:
    return {
        "artifactCorruption": False,
        "classification": "inventory-ordering-implementation-defect",
        "comparedSequences": "sorted-directory-walk-against-plan-order",
        "directoryCount": 1,
        "directoryWalkSorted": True,
        "expectedFileCount": EXPECTED_FILE_COUNT,
        "expectedPlanOrder": list(_PLAN_ORDER),
        "inventoryMembership": "consistent-with-expected-paths",
        "inventoryOrderingComparison": "failed",
        "inventoryVerificationGate": "failed",
        "missingPathCount": 0,
        "observedRegularFileCount": EXPECTED_FILE_COUNT,
        "observedSortedOrder": list(_SORTED_ORDER),
        "planOrderRetained": True,
        "sha256IdentitiesMatched": True,
        "sizesMatched": True,
        "sortedPathsEqual": True,
        "symlinkReported": False,
        "unexpectedFileReported": False,
        "unexpectedPathCount": 0,
    }


def _load_proof() -> dict[str, Any]:
    return {
        "externalDataConfinement": "not-evaluated",
        "graphInspection": "not-started",
        "qualificationResult": "withheld",
        "result": "not-started",
        "runInvoked": False,
        "sandboxLaunched": False,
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
            "appliedInTrack12n": False,
            "authorizesAttemptReuse": False,
            "correctionId": identifier,
            "performed": False,
            "statement": statement,
        }
        for identifier, statement in _CORRECTIONS
    ]
