"""Track 12J implementation-review tests. The review does not transfer a payload."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    load_authority,
    load_metadata,
)
from patchpilot_intelligence_evals.runtime_source_authority import load_checkpoint_disposition
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12h_implementation_review import (
    load_track12h_implementation_review,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    load_track12i_implementation_review,
)
from patchpilot_intelligence_evals.track12j_implementation_review import (
    ASSET_METADATA_DIGEST,
    DECIDING_GATE,
    DISPOSITION,
    RELEASE_METADATA_DIGEST,
    RESTORED_METADATA_DIGEST,
    REVALIDATION_CONTRACT_DIGEST,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    REVIEW_STATUS,
    ROUTE_POLICY_DIGEST,
    SCHEMA_NAME,
    SELECTED_ASSET_LIST_DIGEST,
    SOURCE_AUTHORITY_DIGEST,
    TRACK12G_CHECKPOINT_DIGEST,
    TRACK12I_DECISION,
    VERDICT,
    build_track12j_implementation_review,
    load_track12j_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12j_review_cli import VALIDATION


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12j_implementation_review()
    metadata = load_metadata()
    authority = load_authority()
    historical = load_track12h_implementation_review()
    current = load_track12i_implementation_review()
    checkpoint = load_checkpoint_disposition()
    assert document == build_track12j_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert document["reviewDate"] == REVIEW_DATE == "2026-12-09"
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == REVIEW_STATUS == "accepted-by-principal-systems-architect"
    assert document["sessionId"] == "intelligence-track-12j"
    assert document["verdict"] == VERDICT == "BLOCKED BY UNRESOLVED AUTHORITY"
    assert document["runtimeSourceDisposition"] == DISPOSITION == "blocked-by-unresolved-authority"
    assert document["decidingGate"] == DECIDING_GATE == authority["blockingCode"]
    assert document["decidingGate"] == "tag-commit-unresolved"
    assert document["runtimeSourceAuthoritySealed"] is False
    assert authority["runtimeSourceAuthoritySealed"] is False
    assert document["sourceAuthorityDigestDescribesBlockedRecord"] is True
    assert document["sourceAuthorityDigestMeansAuthoritySealed"] is False
    assert document["authorityVersion"] == "not-issued"
    assert document["correctedAcquisitionPlanUpdateAuthorized"] is False
    assert document["planDigest"] == "not-issued"
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["runtimeQualificationAuthorized"] is False
    assert document["operatorApproval"] == "not-issued"
    assert document["attemptId"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["candidateExecuted"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["archiveBodyBytesAccepted"] == 0
    assert document["candidatePayloadBytesAccepted"] == 0
    assert document["payloadBytesTransferred"] == 0
    assert document["binaryBodyBytesAccepted"] == 0
    assert document["boundedRangeRequestPerformed"] is False
    assert document["octetStreamRequest"] is False
    assert document["responseBodiesRetained"] is False
    assert document["historicalRecordsModified"] is False
    assert document["evidenceRecordsRewritten"] is False
    assert document["identityConflictObserved"] is False
    assert document["evidenceReviewStatus"] == "pending-principal-architect-review"
    assert metadata["reviewStatus"] == "pending-principal-architect-review"
    assert authority["reviewStatus"] == "pending-principal-architect-review"
    release = document["releaseEvidence"]
    assert release["repository"] == "microsoft/onnxruntime"
    assert release["releaseId"] == metadata["release"]["id"] == 424667771
    assert release["releaseNodeId"] == "RE_kwDOCVq1mM4ZT-p7"
    assert release["releaseName"] == "ONNX Runtime v1.31.1"
    assert release["tag"] == "v1.31.1"
    assert release["targetCommitish"] == "rel-1.31.1"
    assert release["expectedImmutableCommit"] == "6af1a932e2286d5c58166085d24c68783033edee"
    assert release["expectedImmutableCommitReturnedByEitherAuthorizedResponse"] is False
    assert release["immutableTargetEvidenceEstablished"] is False
    assert release["targetCommitishEquivalentToImmutableCommitProof"] is False
    assert metadata["release"]["tagCommitSha"] is None
    assert metadata["release"]["targetCommitishIsCommitSha"] is False
    assert release["draft"] is False
    assert release["prerelease"] is False
    assert release["immutable"] is False
    assert release["assetCount"] == 10
    assert release["createdAt"] == "2026-10-23T12:10:25Z"
    assert release["publishedAt"] == "2026-10-26T19:29:51Z"
    assert release["updatedAt"] == "2026-10-26T19:29:51Z"
    asset = document["assetEvidence"]
    assert asset["assetId"] == metadata["asset"]["id"] == 679207935
    assert asset["assetNodeId"] == "RA_kwDOCVq1mM4oe-P_"
    assert asset["name"] == "onnxruntime-linux-x64-1.31.1.tgz"
    assert asset["exactNameCount"] == 1
    assert asset["exactAssetIdCount"] == 1
    assert asset["state"] == "uploaded"
    assert asset["contentType"] == "application/x-compressed"
    assert asset["size"] == 11_413_655
    assert asset["officialDigest"] == metadata["asset"]["digest"]
    assert asset["digestMatchesSealedArchive"] is True
    assert asset["createdAt"] == "2026-10-26T19:24:20Z"
    assert asset["updatedAt"] == "2026-10-26T19:24:21Z"
    assert asset["assetListAndExactAssetEndpointAgree"] is True
    assert metadata["selectedAssetList"] == [metadata["asset"]]
    comparison = authority["revalidationContract"]["fieldComparison"]
    assert comparison["tagTarget"] == "unresolved"
    assert "diverged" not in comparison.values()
    assert authority["revalidationContract"]["matches"] is False
    boundaries = document["requestBoundaries"]
    assert boundaries["releaseMetadataStatus"] == 200
    assert boundaries["releaseResponseBytes"] == 18112
    assert boundaries["releaseResponseSha256"] == metadata["releaseResponse"]["sha256"]
    assert boundaries["assetMetadataStatus"] == 200
    assert boundaries["assetResponseBytes"] == 1507
    assert boundaries["assetResponseSha256"] == metadata["assetResponse"]["sha256"]
    assert boundaries["accept"] == "application/vnd.github+json"
    assert boundaries["apiVersion"] == "2026-03-10"
    assert boundaries["authentication"] == "none"
    assert boundaries["redirects"] == "none"
    assert boundaries["binaryBodyBytesAccepted"] == 0
    assert boundaries["responseBodiesRetained"] is False
    assert boundaries["octetStreamRequest"] is False
    assert boundaries["boundedRangeRequest"] is False
    digests = document["sealedDigests"]
    assert digests["metadataFile"] == metadata["metadataDigest"] == RESTORED_METADATA_DIGEST
    assert (
        digests["releaseMetadata"] == metadata["releaseMetadataDigest"] == RELEASE_METADATA_DIGEST
    )
    assert digests["assetMetadata"] == metadata["assetMetadataDigest"] == ASSET_METADATA_DIGEST
    assert digests["selectedAssetList"] == SELECTED_ASSET_LIST_DIGEST
    assert digests["selectedAssetList"] == metadata["selectedAssetListDigest"]
    assert digests["nonImmutableRevalidationContract"] == REVALIDATION_CONTRACT_DIGEST
    assert digests["nonImmutableRevalidationContract"] == authority["revalidationContractDigest"]
    assert digests["metadataRoutePolicy"] == authority["routePolicyDigest"] == ROUTE_POLICY_DIGEST
    assert digests["sourceAuthorityRecord"] == SOURCE_AUTHORITY_DIGEST
    assert digests["sourceAuthorityRecord"] == authority["sourceAuthorityDigest"]
    clarification = document["authorityClarification"]
    assert clarification["sourceAuthorityDigestDescribesBlockedRecord"] is True
    assert clarification["sourceAuthorityDigestMeansAuthoritySealed"] is False
    assert clarification["assetFieldsExposedByAuthorizedEndpointsMatch"] is True
    assert clarification["tagToCommitRelationship"] == "unresolved"
    assert clarification["targetCommitishEquivalentToImmutableCommitProof"] is False
    assert clarification["absenceOfCommitEvidenceIsTheSpecifiedFailClosedStop"] is True
    assert clarification["identityConflictObserved"] is False
    assert "describes a blocked record" in clarification["statement"]
    assert "not equivalent to immutable commit proof" in clarification["statement"]
    assert "No identity conflict was observed." in clarification["statement"]
    future = document["futureProof"]
    assert future["resolveThroughOfficialMetadata"] == "refs/tags/v1.31.1"
    assert future["distinguishLightweightTagFromAnnotatedTag"] is True
    assert future["annotatedTagMustBePeeledToItsCommit"] is True
    assert future["requiredCommit"] == "6af1a932e2286d5c58166085d24c68783033edee"
    assert future["mutableBranchCannotSubstitute"] is True
    assert future["mutableBranchName"] == "rel-1.31.1"
    assert future["anyDivergenceBlocksAuthority"] is True
    assert future["proofRequiresSeparateSession"] is True
    assert "cannot substitute" in future["statement"]
    track12h = document["historicalTrack12h"]
    assert track12h["historicalVerdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
    assert track12h["historicalObservationDate"] == "2026-12-05"
    assert track12h["historicalRecordsModified"] is False
    assert track12h["runtimeSourceAuthoritySealed"] is False
    assert track12h["reviewDigest"] == historical["reviewDigest"]
    assert historical["verdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
    track12i = document["historicalTrack12i"]
    assert track12i["decision"] == TRACK12I_DECISION == "wait-for-exact-runtime-restoration"
    assert track12i["restorationObserved"] is True
    assert track12i["furtherWaitingRequired"] is False
    assert track12i["historicalRecordsModified"] is False
    assert track12i["reviewDigest"] == current["reviewDigest"]
    assert current["runtimePathDecision"] == "wait-for-exact-runtime-restoration"
    track12g = document["historicalTrack12g"]
    assert track12g["digest"] == checkpoint["checkpointDigest"] == TRACK12G_CHECKPOINT_DIGEST
    assert track12g["approvable"] is False
    assert track12g["reusable"] is False
    assert track12g["attemptIssued"] is False
    assert track12g["historicalRecordModified"] is False
    assert checkpoint["approvable"] is False
    assert checkpoint["reusable"] is False
    changed = dict(document)
    changed["verdict"] = "CHANGED"
    assert review_digest(changed) != document["reviewDigest"]
    assert (
        sha256_text(
            canonical_dumps(
                {key: value for key, value in document.items() if key != "reviewDigest"}
            )
        )
        == document["reviewDigest"]
    )
    assert VALIDATION == ("track12j-implementation-review-validation",)
    assert all("execute" not in name for name in VALIDATION)
    record = (repo_root() / "docs/execution-records/intelligence-track-12j.md").read_text(
        encoding="utf-8"
    )
    narrative = (repo_root() / "docs/provenance/track12j-implementation-review.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] in record
    assert document["reviewDigest"] in narrative
    assert "accepted-by-principal-systems-architect" in record
    assert "accepted-by-principal-systems-architect" in narrative
    assert "BLOCKED BY UNRESOLVED AUTHORITY" in record
    assert "BLOCKED BY UNRESOLVED AUTHORITY" in narrative
    assert "tag-commit-unresolved" in record
    assert "tag-commit-unresolved" in narrative
    assert "review_digest" in narrative
    assert "describes a blocked record" in narrative
    assert "not equivalent to immutable commit proof" in narrative
    assert "No identity conflict was observed." in narrative
    assert "refs/tags/v1.31.1" in narrative
    assert "RUNTIME ASSET OFFICIALLY UNAVAILABLE" in narrative
    assert "wait-for-exact-runtime-restoration" in narrative
    rendered = json.loads(canonical_dumps(document))
    assert rendered["verdict"] == "BLOCKED BY UNRESOLVED AUTHORITY"
    assert rendered["runtimeSourceAuthoritySealed"] is False
