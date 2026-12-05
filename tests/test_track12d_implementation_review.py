"""Track 12D implementation-review tests. The review does not transfer a payload."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.smollm3_acquisition_plan import assemble_plan
from patchpilot_intelligence_evals.track12c_implementation_review import (
    build_track12c_implementation_review,
)
from patchpilot_intelligence_evals.track12d_implementation_review import (
    CHECKPOINT_DIGEST,
    PLAN_DIGEST,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    SCHEMA_NAME,
    VERDICT,
    build_track12d_implementation_review,
    load_track12d_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12d_review_cli import VALIDATION

_ORDER = (
    "transfer",
    "byte verification",
    "verified-unsealed quarantine state",
    "graph inspection",
    "no-Run load proof",
    "verification seal",
    "promotion-ready",
    "atomic promotion",
)


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12d_implementation_review()
    assert document == build_track12d_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert document["reviewDate"] == REVIEW_DATE
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == VERDICT
    assert document["sessionId"] == "intelligence-track-12d"
    assert document["acquisitionPlanDisposition"] == (
        "acquisition-plan-sealed-awaiting-operator-approval"
    )
    assert document["planSchema"] == "smollm3-acquisition-plan"
    assert document["planVersion"] == "1.0.0"
    assert document["planDigest"] == PLAN_DIGEST
    assert document["operatorCheckpointDigest"] == CHECKPOINT_DIGEST
    assert document["planStatus"] == "awaiting-operator-approval"
    assert document["acquisitionPlanCreated"] is True
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["candidateExecuted"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["repository"] == "HuggingFaceTB/SmolLM3-3B-ONNX"
    assert document["revision"] == "583cadea149c60c0a737786f61ace5775e165d99"
    assert document["precision"] == "q4"
    assert document["artifactFormat"] == "onnx"
    assert document["protocolVersion"] == "patchpilot-rendering-protocol-1.0.0"
    assert document["protocolDigest"] == (
        "0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd"
    )
    assert document["governanceVersion"] == "response-contract-governance-1.0.0"
    assert document["fileCount"] == 8
    assert document["logicalBytes"] == 2_854_440_223
    assert sum(item["expectedBytes"] for item in document["files"]) == 2_854_440_223
    assert all(item["localSha256Required"] is True for item in document["files"])
    assert document["candidateStateDuringGraphInspection"] == (
        "verified-unsealed quarantine candidate"
    )
    assert document["candidateStateDuringLoadProof"] == "verified-unsealed quarantine candidate"
    assert tuple(document["candidateStateOrder"]) == _ORDER
    assert document["terminologyChangesPlanDigest"] is False
    assert document["terminologyChangesCheckpointDigest"] is False
    assert document["observedDeliveryHost"] == "pending"
    assert document["actualFreeBytes"] is None
    assert document["actualFilesystemIdentity"] == "pending"
    assert document["externalRootCreated"] is False
    assert document["promotionPerformed"] is False
    assert document["promotionBoundary"]["promotedArtifactMode"] == "0500"
    assert document["promotionBoundary"]["method"] == "renameat2"
    assert document["promotionBoundary"]["flag"] == "RENAME_NOREPLACE"
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["payloadBytesTransferred"] == 0
    assert document["historicalAcquisitionPlanCreated"] is False
    assert document["historicalPlanDigest"] == "not-issued"
    notes = [item["noteId"] for item in document["independentReviewNotes"]]
    assert notes == [
        "nonempty-custom-domains-fail-closed",
        "bounded-marker-list",
        "transitions-bound-by-plan-digest",
        "seal-before-promotion",
        "external-data-allowlist",
    ]
    locations = document["graphInspectionAuthority"]["allowedExternalLocations"]
    assert locations == ["model_q4.onnx_data", "onnx/model_q4.onnx_data"]
    assert "transitions" not in document["loadProofAuthority"]
    changed = dict(document)
    changed["verdict"] = "CHANGED"
    assert review_digest(changed) != document["reviewDigest"]
    plan = assemble_plan()
    body = {key: value for key, value in plan.items() if key != "planDigest"}
    assert sha256_text(canonical_dumps(body)) == PLAN_DIGEST
    historical = build_track12c_implementation_review()
    assert historical["acquisitionPlanCreated"] is False
    assert historical["planDigest"] == "not-issued"
    assert "track12d-implementation-review-validation" in VALIDATION
    assert VALIDATION[-1] == "track12d-implementation-review-validation"
    assert all("execute" not in name for name in VALIDATION)
    record = (repo_root() / "docs/execution-records/intelligence-track-12d.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] in record
    assert "accepted" in record
    narrative = (repo_root() / "docs/provenance/track12d-implementation-review.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] in narrative
    assert "review_digest" in narrative
    assert json.loads(canonical_dumps(document))["planDigest"] == PLAN_DIGEST
