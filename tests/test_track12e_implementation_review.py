"""Track 12E implementation-review tests. The review does not transfer a payload."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.acquisition_preflight import inventory_digest
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import protocol_digest
from patchpilot_intelligence_evals.runtime_dependency_closure import closure_digest
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    load_smollm3_acquisition_plan,
    required_files,
)
from patchpilot_intelligence_evals.track12e_implementation_review import (
    CLOSURE_DIGEST,
    FAILURE_CODES,
    INVENTORY_DIGEST,
    LOCAL_CHECKPOINT_DIGEST,
    METADATA_FILES,
    PLAN_DIGEST,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    SCHEMA_NAME,
    VERDICT,
    build_track12e_implementation_review,
    load_track12e_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12e_review_cli import EXECUTE, VALIDATION


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12e_implementation_review()
    assert document == build_track12e_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert document["reviewDate"] == REVIEW_DATE
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == VERDICT
    assert document["sessionId"] == "intelligence-track-12e"
    assert document["preflightStatus"] == "failed"
    assert document["currentState"] == "preflight-failed"
    assert document["localCheckpointDigest"] == LOCAL_CHECKPOINT_DIGEST
    assert tuple(document["failureCodes"]) == FAILURE_CODES
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["attemptId"] == "not-issued"
    assert document["attemptConsumed"] is False
    assert document["attemptIdIssued"] is False
    assert document["externalRootCreated"] is False
    assert document["payloadBodyBytesAccepted"] == 0
    assert document["payloadBytesTransferred"] == 0
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["candidateExecuted"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["governingDigestsMatched"] is True
    assert document["planDigest"] == PLAN_DIGEST
    assert document["track12dCheckpointDigest"] == (
        "a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240"
    )
    assert document["track12dReviewDigest"] == (
        "c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199"
    )
    assert document["protocolDigest"] == protocol_digest()
    assert document["inventoryDigest"] == inventory_digest() == INVENTORY_DIGEST
    assert document["runtimeEvidence"]["closureDigest"] == closure_digest() == CLOSURE_DIGEST
    assert document["tasksFourThroughEightExecuted"] is False
    assert document["postApprovalPhase"] == "not-applicable"
    assert document["retryAuthorized"] is False
    assert document["replacementAttemptAuthorized"] is False
    assert document["replacementPlanDigest"] == "not-issued"
    files = required_files()
    assert document["inventoryFileCount"] == 8
    assert len(document["inventory"]) == 8
    assert [item["path"] for item in document["inventory"]] == [item["path"] for item in files]
    assert sum(item["expectedBytes"] for item in document["inventory"]) == 2_854_440_223
    assert "sourceUrl" not in document["inventory"][0]
    metadata = [
        row["path"] for row in document["routeEvidence"] if row["routeClass"] == "git-metadata"
    ]
    assert tuple(metadata) == METADATA_FILES
    assert tuple(document["metadataFiles"]) == METADATA_FILES
    assert document["deliveryEvidence"]["method"] == "HEAD"
    assert document["deliveryEvidence"]["acceptedBodyBytes"] == 0
    assert document["deliveryEvidence"]["persistedSignedUrl"] is False
    assert document["storageEvidence"]["actualFreeBytes"] == 1_409_849_470_976
    assert document["storageEvidence"]["requiredFloorBytes"] == 7_614_409_548
    assert document["storageEvidence"]["deviceIdentity"] == (
        "observed-locally-not-canonical-authority"
    )
    assert document["storageEvidence"]["freeSpaceStatus"] == "meets-floor"
    assert document["storageEvidence"]["proposedRootsIssued"] is False
    assert document["storageEvidence"]["rootsCreated"] is False
    assert document["runtimeEvidence"]["runtime"] == "ONNX Runtime v1.31.1"
    assert document["runtimeEvidence"]["provider"] == "CPUExecutionProvider"
    assert document["runtimeEvidence"]["runtimeAttemptId"] == "rp-c2fe1c88f694fc1e"
    assert document["runtimeEvidence"]["candidateAttemptId"] == "cd-20b7ceee37a62cba"
    assert document["runtimeEvidence"]["providerPlugin"] == "absent"
    assert document["runtimeEvidence"]["sessionCreated"] is False
    historical = document["historicalRootEvidence"]
    assert historical["writableDirectories"] == 13
    assert historical["writableJournalsSealsOrReceipts"] == 6
    assert historical["writableRejectionRecords"] == 2
    assert historical["retainedPayloadFilesHaveWriteBit"] is False
    assert historical["mutationPerformed"] is False
    assert historical["preflightClassification"] == "historical-root-writable"
    assert document["architecturalResidual"]["policyCorrectionInTrack12e"] is False
    assert document["routeInterpretation"]["track12eStop"] == "correct"
    assert document["routeInterpretation"]["silentPlanChange"] == "prohibited"
    changed = dict(document)
    changed["verdict"] = "CHANGED"
    assert review_digest(changed) != document["reviewDigest"]
    plan = load_smollm3_acquisition_plan()
    body = {key: value for key, value in plan.items() if key != "planDigest"}
    assert sha256_text(canonical_dumps(body)) == PLAN_DIGEST
    assert VALIDATION == (
        "track12e-acquisition-preflight-validation",
        "track12e-implementation-review-validation",
    )
    assert "track12e-implementation-review-validation" not in EXECUTE
    assert all("execute" not in name for name in VALIDATION)
    record = (repo_root() / "docs/execution-records/intelligence-track-12e.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] in record
    assert "accepted-by-principal-systems-architect" in record
    assert "PREFLIGHT FAILED" in record
    assert "not-issued" in record
    narrative = (repo_root() / "docs/provenance/track12e-implementation-review.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] in narrative
    assert "review_digest" in narrative
    assert json.loads(canonical_dumps(document))["verdict"] == VERDICT
