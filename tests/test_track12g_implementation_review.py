"""Track 12G implementation-review tests. The review does not transfer a payload."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.acquisition_preflight import inventory_digest
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import protocol_digest
from patchpilot_intelligence_evals.runtime_dependency_closure import closure_digest
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.smollm3_acquisition_plan import required_files
from patchpilot_intelligence_evals.track12g_implementation_review import (
    CLOSURE_DIGEST,
    FAILURE_CODES,
    INVENTORY_DIGEST,
    LOCAL_CHECKPOINT_DIGEST,
    PLAN_DIGEST,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    SCHEMA_NAME,
    VERDICT,
    build_track12g_implementation_review,
    load_track12g_implementation_review,
    require_local_checkpoint,
    review_schema,
)
from patchpilot_intelligence_evals.track12g_review_cli import VALIDATION


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12g_implementation_review()
    assert document == build_track12g_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert document["reviewDate"] == REVIEW_DATE
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == VERDICT
    assert document["sessionId"] == "intelligence-track-12g"
    assert document["preflightStatus"] == "failed"
    assert document["currentState"] == "preflight-failed-before-approval"
    assert document["decidingGate"] == "fresh-runtime-route-unavailable"
    assert document["localCheckpointDigest"] == LOCAL_CHECKPOINT_DIGEST
    assert tuple(document["failureCodes"]) == FAILURE_CODES
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["attemptId"] == "not-issued"
    assert document["attemptConsumed"] is False
    assert document["rootsCreated"] is False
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
    assert document["freshRuntimeAcquired"] is False
    assert document["planDigest"] == PLAN_DIGEST
    assert document["authorityAncestry"]["protocolDigest"] == protocol_digest()
    assert (
        document["authorityAncestry"]["inventoryDigest"] == inventory_digest() == INVENTORY_DIGEST
    )
    assert document["runtimeIdentity"]["dependencyClosure"] == closure_digest() == CLOSURE_DIGEST
    assert document["tasksFourThroughEightExecuted"] is False
    assert document["postApprovalPhase"] == "not-applicable"
    assert document["preflightRerunAuthorized"] is False
    assert document["automaticRetryAuthorized"] is False
    assert document["replacementAttemptAuthorized"] is False
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["operatorCheckpoint"]["canReceiveOperatorApproval"] is False
    assert document["operatorCheckpoint"]["approvable"] is False
    routes = document["candidateRoutes"]
    assert routes["status"] == "passed"
    assert routes["acceptedBodyBytes"] == 0
    assert routes["signedQueryPersisted"] is False
    assert routes["lfsPayloadCount"] == 3
    assert routes["gitMetadataCount"] == 5
    assert routes["failureCount"] == 0
    assert routes["routeRecordSource"] == "canonical-preflight-bound-route-evidence"
    assert len(routes["files"]) == 8
    files = required_files()
    assert [item["path"] for item in routes["files"]] == [item["path"] for item in files]
    assert sum(item["contentLength"] for item in routes["files"]) == 2_854_440_223
    lfs = [row for row in routes["files"] if row["routeClass"] == "lfs-payload"]
    git = [row for row in routes["files"] if row["routeClass"] == "git-metadata"]
    assert all(row["statusSequence"] == [302, 200] for row in lfs)
    assert all(row["terminalHost"] == "us.aws.cdn.hf.co" for row in lfs)
    assert all(row["statusSequence"] == [307, 200] for row in git)
    assert all(row["terminalHost"] == "huggingface.co" for row in git)
    assert all(row["bodyBytesAccepted"] == 0 and row["result"] == "ok" for row in routes["files"])
    runtime = document["runtimeRouteEvidence"]
    assert runtime["archiveOrigin"] == "github.com"
    assert runtime["expectedOriginStatus"] == 302
    assert runtime["expectedTerminalHost"] == "release-assets.githubusercontent.com"
    assert runtime["expectedTerminalStatus"] == 200
    assert runtime["expectedArchiveBytes"] == 11_413_655
    assert runtime["observedArchiveHeadStatus"] == 404
    assert runtime["observedContentLength"] == 9
    assert runtime["observedTerminalRoute"] == "absent"
    assert runtime["releasePageHeadStatus"] == 404
    assert runtime["bodyBytesAccepted"] == 0
    assert runtime["archiveByteDigestVerified"] is False
    assert runtime["routeResult"] == "route-class-mismatch"
    assert runtime["metadataResult"] == "terminal-status"
    ancillary = document["ancillaryRouteObservations"]
    assert ancillary["curlUserAgent"] == "curl/8.5.0"
    assert ancillary["curlUserAgentRetry"] == "same-404-results"
    assert ancillary["githubRootStatus"] == 200
    assert ancillary["recordedInCheckpoint"] is False
    interpretation = document["runtimeRouteInterpretation"]
    assert interpretation["headResult"] == "does-not-prove-permanent-absence"
    assert interpretation["routeConclusion"] == "sealed-zero-body-route-not-established"
    assert interpretation["stop"] == "before-attempt-issuance-and-transfer"
    storage = document["storageEvidence"]
    assert storage["actualFreeBytes"] == 1_410_059_931_648
    assert storage["correctedCandidateFloorBytes"] == 7_614_409_548
    assert storage["freshRuntimeStagingBytes"] == 41_098_300
    assert storage["reserveBytes"] == 65_536
    assert storage["requiredFreeBytes"] == 7_655_573_384
    assert storage["filesystemType"] == "ext4"
    assert storage["freeSpaceStatus"] == "meets-floor"
    assert storage["sameDevice"] is True
    assert storage["sameDeviceScope"] == "parent-level-observation"
    assert storage["fourRootSameDeviceProof"] == "not-performed"
    assert storage["proposedRootsIssued"] is False
    assert storage["rootsCreated"] is False
    historical = document["historicalIntegrity"]
    assert historical["payloadManifest"] == "matched"
    assert historical["evidenceSeals"] == "matched"
    assert historical["mutationPerformed"] is False
    assert historical["historicalCandidateMounted"] is False
    assert historical["historicalRuntimeReused"] is False
    identity = document["runtimeIdentity"]
    assert identity["version"] == "v1.31.1"
    assert identity["library"] == "libonnxruntime.so.1.31.1"
    assert identity["provider"] == "CPUExecutionProvider"
    assert identity["historicalRuntimeReused"] is False
    assert identity["freshRuntimeAcquired"] is False
    ancestry = document["authorityAncestry"]
    assert ancestry["authorityCommit"] == "35719dff8f8e606c26652f10f5be654e3f07b14e"
    assert ancestry["authorityParent"] == "f99917c2a563a2c41d31dde8df4382c128f2524e"
    assert ancestry["originMain"] == ancestry["authorityParent"]
    assert ancestry["oldPlanStatus"] == "consumed"
    assert ancestry["oldPlanReusable"] is False
    changed = dict(document)
    changed["verdict"] = "CHANGED"
    assert review_digest(changed) != document["reviewDigest"]
    assert (
        sha256_text(canonical_dumps({k: v for k, v in document.items() if k != "reviewDigest"}))
        == (document["reviewDigest"])
    )
    assert VALIDATION == ("track12g-implementation-review-validation",)
    assert all("execute" not in name for name in VALIDATION)
    checkpoint = repo_root() / "candidates/local-records/track12g-pretransfer-checkpoint.json"
    if checkpoint.is_file():
        require_local_checkpoint(document)
    record = (repo_root() / "docs/execution-records/intelligence-track-12g.md").read_text(
        encoding="utf-8"
    )
    narrative = (repo_root() / "docs/provenance/track12g-implementation-review.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] in record
    assert document["reviewDigest"] in narrative
    assert "accepted-by-principal-systems-architect" in record
    assert "accepted-by-principal-systems-architect" in narrative
    assert VERDICT in record
    assert VERDICT in narrative
    assert "review_digest" in narrative
    assert "not-issued" in record
    assert json.loads(canonical_dumps(document))["verdict"] == VERDICT
