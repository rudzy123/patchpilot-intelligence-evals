"""Track 12K implementation-review tests. The review does not transfer a payload."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_tag_target_authority import (
    load_authority,
    load_evidence,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12k_implementation_review import (
    ASSET_METADATA_DIGEST,
    AUTHORITY_VERSION,
    BLOCKING_CODE,
    CLASSIFICATION,
    COMMIT_METADATA_DIGEST,
    DECIDING_GATE,
    DISPOSITION,
    EVIDENCE_DIGEST,
    EVIDENCE_SET_DIGEST,
    GIT_REFERENCE_DIGEST,
    RELEASE_METADATA_DIGEST,
    REVALIDATION_CONTRACT_DIGEST,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    REVIEW_STATUS,
    ROUTE_POLICY_DIGEST,
    SCHEMA_NAME,
    SELECTED_ASSET_LIST_DIGEST,
    SOURCE_AUTHORITY_DIGEST,
    TAG_CHAIN_DIGEST,
    TRACK12G_CHECKPOINT_DIGEST,
    VERDICT,
    build_track12k_implementation_review,
    load_track12k_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12k_review_cli import VALIDATION


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12k_implementation_review()
    evidence = load_evidence()
    authority = load_authority()
    assert document == build_track12k_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert document["reviewDate"] == REVIEW_DATE == "2026-12-10"
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == REVIEW_STATUS == "accepted-by-principal-systems-architect"
    assert document["sessionId"] == "intelligence-track-12k"
    assert document["verdict"] == VERDICT == "RUNTIME SOURCE AUTHORITY SEALED"
    assert document["runtimeSourceDisposition"] == DISPOSITION == "runtime-source-authority-sealed"
    assert document["decidingGate"] == DECIDING_GATE == "all-identities-agree"
    assert document["blockingCode"] == BLOCKING_CODE == authority["blockingCode"] == "none"
    assert document["runtimeSourceAuthoritySealed"] is True
    assert authority["runtimeSourceAuthoritySealed"] is True
    assert document["authorityVersion"] == AUTHORITY_VERSION
    assert document["authorityVersion"] == "sealed-runtime-source-authority-1.0.0"
    assert document["correctedAcquisitionPlanUpdateAuthorized"] is False
    assert document["runtimeQualificationAuthorized"] is False
    assert document["planDigest"] == "not-issued"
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
    assert document["evidenceReviewStatus"] == "pending-principal-architect-review"
    assert evidence["reviewStatus"] == "pending-principal-architect-review"
    assert authority["reviewStatus"] == "pending-principal-architect-review"
    reference = document["gitReference"]
    assert reference["endpoint"] == "/repos/microsoft/onnxruntime/git/ref/tags/v1.31.1"
    assert reference["status"] == 200
    assert reference["ref"] == evidence["gitRef"]["ref"] == "refs/tags/v1.31.1"
    assert reference["objectType"] == "commit"
    assert reference["objectSha"] == "6af1a932e2286d5c58166085d24c68783033edee"
    assert reference["classification"] == CLASSIFICATION == "lightweight-tag"
    assert reference["evidenceClassification"] == evidence["classification"] == "lightweight"
    assert reference["nodeId"] == "MDM6UmVmMTU2OTM5NjcyOnJlZnMvdGFncy92MS4zMS4x"
    assert reference["responseBytes"] == 353
    assert reference["responseSha256"] == evidence["gitRef"]["responseSha256"]
    assert reference["responseSha256"] == (
        "30dc3a2935a870df8635b628a7cbdf3f9f06a49b14ebb33c7d701545985a2d87"
    )
    assert "/git/refs/tags/v1.31.1" in reference["responseUrl"]
    assert reference["responseUrlShape"] == "accepted-published-response-shape"
    assert reference["redirectFollowed"] is False
    assert reference["gitReferenceDigest"] == GIT_REFERENCE_DIGEST
    chain = document["tagChain"]
    assert chain["tagObjectRequests"] == 0
    assert chain["maximumDepth"] == 3
    assert chain["terminalDepth"] == 0
    assert chain["terminalType"] == "commit"
    assert chain["terminalSha"] == "6af1a932e2286d5c58166085d24c68783033edee"
    assert chain["cycleDetected"] is False
    assert evidence["tagChain"]["objects"] == []
    assert chain["tagChainDigest"] == TAG_CHAIN_DIGEST
    commit = document["terminalCommit"]
    assert commit["commitSha"] == evidence["commit"]["sha"]
    assert commit["treeSha"] == "09cbb8c89aa69e1c8dfbcc1779e36335f9b679fc"
    assert commit["parentSha"] == "402979ac1bef89dcd55add41eaa7277c407599eb"
    assert evidence["commit"]["parents"][0]["sha"] == commit["parentSha"]
    assert commit["verification"] == "verified"
    assert commit["verificationReason"] == "valid"
    assert evidence["commit"]["verificationVerified"] is True
    assert commit["responseBytes"] == 5190
    assert commit["rawResponseSha256"] == evidence["commit"]["responseSha256"]
    assert commit["messageDigest"] == evidence["commit"]["messageSha256"]
    assert commit["commitMetadataDigest"] == COMMIT_METADATA_DIGEST
    assert commit["rel1311Queried"] is False
    assert commit["rel1311UsedAsAuthority"] is False
    release = document["releaseEvidence"]
    assert release["releaseId"] == evidence["release"]["id"] == 424667771
    assert release["tag"] == "v1.31.1"
    assert release["releaseName"] == "ONNX Runtime v1.31.1"
    assert release["draft"] is False
    assert release["prerelease"] is False
    assert release["immutable"] is False
    assert release["targetCommitish"] == "rel-1.31.1"
    assert release["targetCommitishIsTagAuthority"] is False
    assert release["assetCount"] == 10
    assert release["exactCpuAssetNameCount"] == 1
    assert release["exactCpuAssetIdCount"] == 1
    asset = document["assetEvidence"]
    assert asset["assetId"] == evidence["asset"]["id"] == 679207935
    assert asset["name"] == "onnxruntime-linux-x64-1.31.1.tgz"
    assert asset["state"] == "uploaded"
    assert asset["contentType"] == "application/x-compressed"
    assert asset["size"] == 11_413_655
    assert asset["officialDigest"] == evidence["asset"]["digest"]
    assert asset["officialDigestMatchesSealedArchive"] is True
    assert asset["releaseListAndExactAssetEndpointAgree"] is True
    assert evidence["selectedAssetList"] == [evidence["asset"]]
    assert asset["binaryBodyBytes"] == 0
    assert asset["octetStreamRequest"] is False
    assert asset["browserUrlRequested"] is False
    scope = document["digestScope"]
    assert scope["retrievalTimestampsExcluded"] is True
    assert scope["rateLimitHeadersExcluded"] is True
    assert scope["requestIdsExcluded"] is True
    assert scope["hostIdentityExcluded"] is True
    assert scope["localPathsExcluded"] is True
    assert scope["operatorIdentityExcluded"] is True
    assert scope["downloadCountExcluded"] is True
    assert scope["rawResponseHashesCoverCompleteObservedResponses"] is True
    assert scope["librarySha256ReconfirmedByGitMetadata"] is False
    assert scope["dependencyClosureReconfirmedByGitMetadata"] is False
    assert scope["cpuExecutionProviderReconfirmedByGitMetadata"] is False
    assert evidence["boundLibrary"]["reconfirmedByTagMetadata"] is False
    assert "downloadCount" in scope["sealedExclusions"]
    future = document["futureRevalidation"]
    assert future["releaseImmutable"] is False
    assert future["bodyByteOneAuthorized"] is False
    assert future["driftStopsBeforeBodyByteOne"] is True
    assert future["matches"] is True
    assert future["required"]["tagObjectCount"] == 0
    assert future["required"]["commitSha"] == commit["commitSha"]
    assert authority["revalidationContract"]["bodyByteOneAuthorized"] is False
    digests = document["sealedDigests"]
    assert digests["evidence"] == evidence["evidenceDigest"] == EVIDENCE_DIGEST
    assert digests["evidenceSet"] == evidence["evidenceSetDigest"] == EVIDENCE_SET_DIGEST
    assert digests["gitReference"] == GIT_REFERENCE_DIGEST
    assert digests["tagChain"] == TAG_CHAIN_DIGEST
    assert digests["commitMetadata"] == COMMIT_METADATA_DIGEST
    assert digests["releaseMetadata"] == RELEASE_METADATA_DIGEST
    assert digests["assetMetadata"] == ASSET_METADATA_DIGEST
    assert digests["selectedAssetList"] == SELECTED_ASSET_LIST_DIGEST
    assert digests["routePolicy"] == authority["routePolicyDigest"] == ROUTE_POLICY_DIGEST
    assert digests["revalidationContract"] == REVALIDATION_CONTRACT_DIGEST
    assert digests["runtimeSourceAuthority"] == SOURCE_AUTHORITY_DIGEST
    assert digests["runtimeSourceAuthority"] == authority["sourceAuthorityDigest"]
    baseline = document["historicalBaseline"]
    assert baseline == authority["historicalBaseline"]
    assert baseline["track12hVerdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
    assert baseline["track12hRuntimeSourceAuthoritySealed"] is False
    assert baseline["track12iDecision"] == "wait-for-exact-runtime-restoration"
    assert baseline["restorationObserved"] is True
    assert baseline["furtherWaitingRequired"] is False
    assert baseline["track12jVerdict"] == "BLOCKED BY UNRESOLVED AUTHORITY"
    assert baseline["track12jBlockingCode"] == "tag-commit-unresolved"
    assert baseline["track12jRuntimeSourceAuthoritySealed"] is False
    assert baseline["track12jRecordsModified"] is False
    assert baseline["checkpointDigest"] == TRACK12G_CHECKPOINT_DIGEST
    assert baseline["checkpointApprovable"] is False
    assert baseline["checkpointReusable"] is False
    preservation = document["historicalPreservation"]
    assert preservation["track12hUnchanged"] is True
    assert preservation["track12iUnchanged"] is True
    assert preservation["track12jUnchanged"] is True
    assert preservation["historicalRecordsModified"] is False
    assert preservation["track12gCheckpointApprovable"] is False
    assert preservation["track12gCheckpointReusable"] is False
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
    assert VALIDATION == ("track12k-implementation-review-validation",)
    assert all("execute" not in name for name in VALIDATION)
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/track12k_implementation_review.py"
    ).read_text(encoding="utf-8")
    assert "urlopen" not in source
    assert "urllib.request" not in source
    record = (repo_root() / "docs/execution-records/intelligence-track-12k.md").read_text(
        encoding="utf-8"
    )
    narrative = (repo_root() / "docs/provenance/track12k-implementation-review.md").read_text(
        encoding="utf-8"
    )
    for text in (record, narrative):
        assert document["reviewDigest"] in text
        assert "accepted-by-principal-systems-architect" in text
        assert "RUNTIME SOURCE AUTHORITY SEALED" in text
        assert "runtime-source-authority-sealed" in text
        assert "all-identities-agree" in text
        assert "lightweight-tag" in text
        assert "6af1a932e2286d5c58166085d24c68783033edee" in text
        assert "09cbb8c89aa69e1c8dfbcc1779e36335f9b679fc" in text
        assert "402979ac1bef89dcd55add41eaa7277c407599eb" in text
        assert SOURCE_AUTHORITY_DIGEST in text
        assert "bodyByteOneAuthorized" in text
        assert "RUNTIME ASSET OFFICIALLY UNAVAILABLE" in text
        assert "wait-for-exact-runtime-restoration" in text
        assert "BLOCKED BY UNRESOLVED AUTHORITY" in text
        assert TRACK12G_CHECKPOINT_DIGEST in text
    assert "review_digest" in narrative
    assert "accepted published response shape" in narrative
    assert "/git/refs/" in narrative
    assert "download_count" in narrative
    assert "pending-principal-architect-review" in record
    rendered = json.loads(canonical_dumps(document))
    assert rendered["verdict"] == "RUNTIME SOURCE AUTHORITY SEALED"
    assert rendered["runtimeSourceAuthoritySealed"] is True
    assert rendered["correctedAcquisitionPlanUpdateAuthorized"] is False
