"""Principal Architect acceptance of the Track 12O inventory correction.

The review reads sealed records and live verifier source. It does not transfer
a payload, open a preserved attempt, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.candidate_inventory_verification import (
    CONTRACT_VERSION,
    TRACK12N_ATTEMPT_ID,
    TRACK12N_CHECKPOINT_DIGEST,
    TRACK12N_PLAN_DIGEST,
    TRACK12N_REVIEW_DIGEST,
    contract_digest,
    contract_document,
)
from patchpilot_intelligence_evals.candidate_inventory_verification import (
    DISPOSITION as CONTRACT_DISPOSITION,
)
from patchpilot_intelligence_evals.corrected_abi_acquisition import load_plan
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_builder, cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)
from patchpilot_intelligence_evals.track12n_implementation_review import (
    ReviewError as Track12NReviewError,
)
from patchpilot_intelligence_evals.track12n_implementation_review import (
    load_track12n_implementation_review,
)

SCHEMA_NAME = "track12o-implementation-review"
_RECORD = Path("candidates/authorization/track12o-implementation-review.json")
REVIEW_DATE = "2026-12-18"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
SESSION_ID = "intelligence-track-12o"
VERDICT = "INVENTORY CANONICALIZATION CONTRACT CORRECTED"
DISPOSITION = CONTRACT_DISPOSITION
CONTRACT_DIGEST = "dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f"
_VERIFIER = "src/patchpilot_intelligence_evals/candidate_inventory_verification.py"
_EXECUTORS: tuple[tuple[str, str], ...] = (
    (
        "corrected_abi_execution.py",
        "src/patchpilot_intelligence_evals/corrected_abi_execution.py",
    ),
    (
        "restored_source_execution.py",
        "src/patchpilot_intelligence_evals/restored_source_execution.py",
    ),
)
_SCOPE = (
    "This acceptance records that the Track 12O candidate inventory "
    "canonicalization contract is corrected. Inventory equality is equality of "
    "normalized relative-path sets and their bound file attributes. Duplicate "
    "paths are rejected before mapping. Missing, unexpected, and substituted "
    "paths are rejected. Exact regular files are required. Symlink, hardlink, "
    "FIFO, socket, device, traversal, and unsafe path objects are rejected. "
    "File size comes from fstat. SHA-256 is streamed. The canonical-template "
    "digest is verified where required. Files without an upstream digest keep "
    "mandatory local SHA-256 evidence. Filesystem order, plan order, and "
    "transfer order are not identity. Canonical serialization stays "
    "deterministic. A failed inventory check blocks graph inspection, sealing, "
    "and promotion. A case-collision diagnostic is the deterministically "
    "sorted pair of conflicting paths. The failure code stays case-collision. "
    "Both acquisition executors call the shared verifier "
    "verify_transferred_inventory. The consumed Track 12N attempt stays "
    "consumed and its inventory gate stays failed. This acceptance does not "
    "authorize a new plan, a new attempt, operator approval, payload transfer, "
    "graph inspection, a session, Run, a verification seal, or promotion. "
    "selectionOutcome stays no-selection and productionReady stays false."
)
_INVARIANTS: tuple[tuple[str, str], ...] = (
    (
        "path-set-equality",
        "Expected and observed normalized relative-path sets must match.",
    ),
    (
        "duplicate-rejection",
        "Duplicate expected and observed paths are rejected before mapping.",
    ),
    (
        "missing-unexpected-substituted",
        "Missing, unexpected, and substituted paths are rejected.",
    ),
    (
        "regular-file",
        "Exact regular-file type is mandatory.",
    ),
    (
        "unsafe-objects",
        (
            "Symlink, hardlink, FIFO, socket, device, traversal, and unsafe "
            "path objects are rejected."
        ),
    ),
    (
        "fstat-size",
        "File size is verified through fstat.",
    ),
    (
        "streamed-sha256",
        "SHA-256 is streamed.",
    ),
    (
        "template-digest",
        "The canonical-template digest is verified where required.",
    ),
    (
        "local-sha256-evidence",
        "Files without an upstream digest retain mandatory local SHA-256 evidence.",
    ),
    (
        "order-is-not-identity",
        "Filesystem order, plan order, and transfer order do not determine identity.",
    ),
    (
        "deterministic-serialization",
        "Canonical serialization remains deterministic.",
    ),
    (
        "fail-closed-downstream",
        "A failed inventory check blocks graph inspection, sealing, and promotion.",
    ),
)
# scenarioId, expected, observed, status, detail
_REGRESSION: tuple[tuple[str, str, str, str, str], ...] = (
    (
        "original-plan-order",
        "pass",
        "inventory-membership-passed and complete-inventory-verification-passed",
        "passed",
        "",
    ),
    (
        "reverse-order",
        "pass",
        "same-canonical-evidence",
        "passed",
        "",
    ),
    (
        "shuffled-order",
        "pass",
        "same-canonical-evidence",
        "passed",
        "seed 20261218",
    ),
    (
        "reverse-directory-creation-order",
        "pass",
        "canonical names are the sorted path list",
        "passed",
        "",
    ),
    (
        "stable-canonical-digest",
        "identical",
        "one SHA-256 across those orders",
        "passed",
        "",
    ),
    (
        "duplicate-paths",
        "reject",
        "duplicate-expected-path and duplicate-observed-path",
        "passed",
        "",
    ),
    (
        "missing-and-unexpected-files",
        "reject",
        "missing-path and unexpected-path",
        "passed",
        "",
    ),
    (
        "same-count-substitution",
        "reject",
        "inventory-mismatch",
        "passed",
        "",
    ),
    (
        "wrong-size",
        "reject",
        "size-mismatch",
        "passed",
        "",
    ),
    (
        "wrong-sha256",
        "reject",
        "upstream-identity-mismatch, template-mismatch, and local-digest-mismatch",
        "passed",
        "",
    ),
    (
        "live-and-dangling-symlinks",
        "reject",
        "symlink and dangling-symlink",
        "passed",
        "",
    ),
    (
        "directory-symlink-escape",
        "reject",
        "symlink",
        "passed",
        "",
    ),
    (
        "unexpected-directory",
        "reject",
        "directory",
        "passed",
        "",
    ),
    (
        "fifo",
        "reject",
        "fifo",
        "passed",
        "",
    ),
    (
        "socket",
        "reject",
        "socket",
        "passed",
        "",
    ),
    (
        "hardlink",
        "reject",
        "hard-link-uniqueness",
        "passed",
        "",
    ),
    (
        "traversal",
        "reject",
        "path-traversal",
        "passed",
        "",
    ),
    (
        "duplicate-separators",
        "reject",
        "path-traversal",
        "passed",
        "",
    ),
    (
        "dot-segments",
        "reject",
        "path-traversal",
        "passed",
        "",
    ),
    (
        "absolute-paths",
        "reject",
        "absolute-path",
        "passed",
        "",
    ),
    (
        "backslashes",
        "reject",
        "path-traversal",
        "passed",
        "",
    ),
    (
        "nul",
        "reject",
        "path-traversal",
        "passed",
        "",
    ),
    (
        "case-folded-collisions",
        "reject",
        "case-collision",
        "passed",
        "deterministically-sorted-pair",
    ),
    (
        "downstream-fail-closed",
        "blocked",
        "graph, seal, and promotion not reached",
        "passed",
        "",
    ),
    (
        "device-node",
        "reject-when-the-platform-permits-a-node",
        "skipped",
        "skipped",
        "errno 1 Operation not permitted",
    ),
)


class ReviewError(ValueError):
    """A Track 12O review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@lru_cache(maxsize=1)
def _loaded_contract() -> dict[str, Any]:
    loaded = contract_document()
    if not isinstance(loaded, dict):
        raise ReviewError("contract")
    return loaded


@lru_cache(maxsize=1)
def _loaded_historical() -> dict[str, Any]:
    try:
        loaded = load_track12n_implementation_review()
    except Track12NReviewError as exc:
        raise ReviewError("historical") from exc
    if not isinstance(loaded, dict):
        raise ReviewError("historical")
    return loaded


@lru_cache(maxsize=1)
def _loaded_plan() -> dict[str, Any]:
    loaded = load_plan()
    if not isinstance(loaded, dict):
        raise ReviewError("plan")
    return loaded


def assemble_track12o_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    contract = _loaded_contract()
    historical = _loaded_historical()
    plan = _loaded_plan()
    _require_contract(contract)
    _require_historical(historical, plan)
    _require_executors()
    document: dict[str, Any] = {
        "acquisitionAuthorized": False,
        "authorizedScope": _SCOPE,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "caseCollisionDiagnostic": "deterministically-sorted-pair",
        "caseCollisionFailureCode": "case-collision",
        "comparisonWinner": None,
        "contractDigest": CONTRACT_DIGEST,
        "contractReviewStatus": "pending-principal-architect-review",
        "contractVersion": CONTRACT_VERSION,
        "disposition": DISPOSITION,
        "empiricalScreenPassed": False,
        "executorIntegration": _executor_integration(),
        "historicalInventoryGate": "failed",
        "historicalPreservation": _historical_preservation(),
        "inventoryInvariant": _inventory_invariant(),
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "pathNormalizationPolicy": "verification-seal.check_relative_name",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "providerBindingDynamicallyVerified": False,
        "regressionMatrix": _regression_matrix(),
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": REVIEW_STATUS,
        "schemaVersion": "1.0.0",
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "sharedVerifier": "verify_transferred_inventory",
        "track12nAttemptConsumed": True,
        "track12nAttemptId": TRACK12N_ATTEMPT_ID,
        "track12nReviewDigest": TRACK12N_REVIEW_DIGEST,
        "verdict": VERDICT,
        "weightedScore": None,
    }
    _require_frozen(document)
    reject_sensitive(document)
    return document


def build_track12o_implementation_review() -> dict[str, Any]:
    """Return the sealed document."""
    return cached_sealed_builder(_build_track12o_implementation_review_uncached)


def _build_track12o_implementation_review_uncached() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12o_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12o_review(document)
    return document


def seal_track12o_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12o_implementation_review())
    require_track12o_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12o_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12o_implementation_review_uncached, root)


def _load_track12o_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12o_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12o_review(document: Mapping[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12o_implementation_review():
        raise ReviewError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(dict(document)):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12O implementation review",
        seal_track12o_implementation_review(),
    )


def _expect(condition: bool, code: str) -> None:
    if not condition:
        raise ReviewError(code)


def _mapping(value: object, code: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ReviewError(code)
    return value


def _require_contract(contract: Mapping[str, Any]) -> None:
    _expect(contract.get("contractVersion") == CONTRACT_VERSION, "contract")
    _expect(contract.get("disposition") == DISPOSITION, "contract")
    _expect(contract.get("reviewStatus") == "pending-principal-architect-review", "contract")
    _expect(contract_digest() == CONTRACT_DIGEST, "contract")
    _expect(contract.get("track12nAttemptId") == TRACK12N_ATTEMPT_ID, "contract")
    _expect(contract.get("track12nPlanDigest") == TRACK12N_PLAN_DIGEST, "contract")
    _expect(contract.get("track12nCheckpointDigest") == TRACK12N_CHECKPOINT_DIGEST, "contract")
    _expect(contract.get("track12nReviewDigest") == TRACK12N_REVIEW_DIGEST, "contract")
    _expect(contract.get("historicalInventoryGate") == "failed", "contract")
    _expect(contract.get("consumedAttemptReuseAuthorized") is False, "contract")
    _expect(contract.get("historicalDigestMigration") == "prohibited", "contract")
    _expect(contract.get("newAcquisitionPlanCreated") is False, "contract")
    _expect(contract.get("newAttemptIssued") is False, "contract")
    _expect(contract.get("operatorApproval") == "not-issued", "contract")
    _expect(contract.get("payloadTransferAuthorized") is False, "contract")
    _expect(contract.get("acquisitionAuthorized") is False, "contract")
    _expect(contract.get("candidateExecuted") is False, "contract")
    _expect(contract.get("empiricalScreenPassed") is False, "contract")
    _expect(contract.get("weightedScore") is None, "contract")
    _expect(contract.get("selectionOutcome") == "no-selection", "contract")
    _expect(contract.get("calibrationStatus") == "not-approved", "contract")
    _expect(contract.get("comparisonWinner") is None, "contract")
    _expect(contract.get("productionReady") is False, "contract")
    _expect(contract.get("enumerationOrderIsIdentity") is False, "contract")
    _expect(contract.get("pathContract") == "verification-seal.check_relative_name", "contract")


def _require_historical(historical: Mapping[str, Any], plan: Mapping[str, Any]) -> None:
    defect = _mapping(historical.get("inventoryDefect"), "historical")
    _expect(historical.get("reviewDigest") == TRACK12N_REVIEW_DIGEST, "historical")
    _expect(historical.get("attemptId") == TRACK12N_ATTEMPT_ID, "historical")
    _expect(historical.get("attemptConsumed") is True, "historical")
    _expect(historical.get("attemptResumable") is False, "historical")
    _expect(historical.get("attemptReuseAuthorized") is False, "historical")
    _expect(defect.get("inventoryVerificationGate") == "failed", "historical")
    _expect(historical.get("executorInventoryComparatorModified") is False, "historical")
    _expect(historical.get("failedCheckBypassed") is False, "historical")
    _expect(historical.get("planDigest") == TRACK12N_PLAN_DIGEST, "historical")
    _expect(historical.get("checkpointDigest") == TRACK12N_CHECKPOINT_DIGEST, "historical")
    _expect(historical.get("dynamicProviderBindingVerified") is False, "historical")
    _expect(historical.get("runInvoked") is False, "historical")
    _expect(historical.get("graphLoaded") is False, "historical")
    _expect(plan.get("planDigest") == TRACK12N_PLAN_DIGEST, "plan")
    _expect(plan.get("operatorApproval") == "not-issued", "plan")
    _expect(plan.get("attemptId") == "not-issued", "plan")
    _expect(plan.get("payloadTransferAuthorized") is False, "plan")


def _require_executors() -> None:
    root = repo_root()
    verifier = (root / _VERIFIER).read_text(encoding="utf-8")
    _expect(verifier.count("def verify_candidate_inventory(") == 1, "verifier")
    _expect(verifier.count("def verify_transferred_inventory(") == 1, "verifier")
    _expect("inspect_graph" not in verifier, "verifier")
    for _name, relative in _EXECUTORS:
        source = (root / relative).read_text(encoding="utf-8")
        _expect(source.count("verify_transferred_inventory(") == 1, "executor")
        _expect("def verify_candidate_inventory(" not in source, "executor")
        _expect("def verify_transferred_inventory(" not in source, "executor")
        _expect("def compare_inventory_members(" not in source, "executor")
        _expect("_regular_files(quarantine) != names" not in source, "executor")


def _require_frozen(document: Mapping[str, Any]) -> None:
    _expect(document.get("verdict") == VERDICT, "verdict")
    _expect(document.get("disposition") == DISPOSITION, "disposition")
    _expect(document.get("reviewStatus") == REVIEW_STATUS, "review")
    _expect(document.get("reviewAuthority") == REVIEW_AUTHORITY, "review")
    _expect(document.get("sessionId") == SESSION_ID, "review")
    _expect(document.get("contractVersion") == CONTRACT_VERSION, "contract")
    _expect(document.get("contractDigest") == CONTRACT_DIGEST, "contract")
    _expect(
        document.get("contractReviewStatus") == "pending-principal-architect-review",
        "contract",
    )
    _expect(document.get("caseCollisionFailureCode") == "case-collision", "diagnostic")
    _expect(
        document.get("caseCollisionDiagnostic") == "deterministically-sorted-pair", "diagnostic"
    )
    _expect(
        document.get("pathNormalizationPolicy") == "verification-seal.check_relative_name",
        "path",
    )
    _expect(document.get("track12nAttemptId") == TRACK12N_ATTEMPT_ID, "historical")
    _expect(document.get("track12nAttemptConsumed") is True, "historical")
    _expect(document.get("historicalInventoryGate") == "failed", "historical")
    _expect(document.get("track12nReviewDigest") == TRACK12N_REVIEW_DIGEST, "historical")
    _expect(document.get("newAcquisitionPlanCreated") is False, "frozen")
    _expect(document.get("newAttemptIssued") is False, "frozen")
    _expect(document.get("operatorApproval") == "not-issued", "frozen")
    _expect(document.get("payloadTransferAuthorized") is False, "frozen")
    _expect(document.get("acquisitionAuthorized") is False, "frozen")
    _expect(document.get("providerBindingDynamicallyVerified") is False, "frozen")
    _expect(document.get("candidateExecuted") is False, "frozen")
    _expect(document.get("empiricalScreenPassed") is False, "frozen")
    _expect(document.get("weightedScore") is None, "frozen")
    _expect(document.get("selectionOutcome") == "no-selection", "frozen")
    _expect(document.get("calibrationStatus") == "not-approved", "frozen")
    _expect(document.get("comparisonWinner") is None, "frozen")
    _expect(document.get("productionReady") is False, "frozen")
    _expect(document.get("inventoryInvariant") == _inventory_invariant(), "invariant")
    _expect(document.get("regressionMatrix") == _regression_matrix(), "regression")
    _expect(document.get("historicalPreservation") == _historical_preservation(), "historical")
    _expect(document.get("executorIntegration") == _executor_integration(), "executor")
    device = [row for row in _regression_matrix() if row["scenarioId"] == "device-node"]
    _expect(len(device) == 1, "regression")
    _expect(device[0]["status"] == "skipped", "regression")
    _expect(device[0]["observed"] == "skipped", "regression")
    _expect(device[0]["detail"] == "errno 1 Operation not permitted", "regression")


def _inventory_invariant() -> list[dict[str, str]]:
    return [
        {"invariantId": identifier, "statement": statement} for identifier, statement in _INVARIANTS
    ]


def _regression_matrix() -> list[dict[str, str]]:
    return [
        {
            "detail": detail,
            "expected": expected,
            "observed": observed,
            "scenarioId": scenario_id,
            "status": status,
        }
        for scenario_id, expected, observed, status, detail in _REGRESSION
    ]


def _executor_integration() -> list[dict[str, Any]]:
    return [
        {
            "definesVerifier": False,
            "module": name,
            "sharedVerifier": "verify_transferred_inventory",
        }
        for name, _relative in _EXECUTORS
    ]


def _historical_preservation() -> dict[str, Any]:
    return {
        "candidatePayloadTransferred": False,
        "checkpointDigest": TRACK12N_CHECKPOINT_DIGEST,
        "checkpointDigestUnchanged": True,
        "historicalCheckpointChanged": False,
        "historicalInventoryGate": "failed",
        "historicalPlanChanged": False,
        "historicalProvenanceChanged": False,
        "historicalReviewChanged": False,
        "historicalReviewDigest": TRACK12N_REVIEW_DIGEST,
        "localAttemptRecordChanged": False,
        "planDigest": TRACK12N_PLAN_DIGEST,
        "planDigestUnchanged": True,
        "preservedPayloadsChmodded": False,
        "preservedPayloadsCleaned": False,
        "preservedPayloadsHashed": False,
        "preservedPayloadsModified": False,
        "preservedPayloadsMoved": False,
        "preservedPayloadsOpened": False,
        "runtimePayloadTransferred": False,
        "track12nAttemptConsumed": True,
        "track12nAttemptId": TRACK12N_ATTEMPT_ID,
    }
