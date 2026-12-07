"""Track 12H implementation-review tests. The review does not transfer a payload."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_source_authority import (
    HISTORICAL_REVIEW_DIGEST,
    load_release_metadata,
    seal_checkpoint_disposition,
    seal_route_policy,
    seal_source_authority,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12h_implementation_review import (
    DISPOSITION_DIGEST,
    METADATA_DIGEST,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    REVIEW_STATUS,
    ROUTE_POLICY_DIGEST,
    SCHEMA_NAME,
    SOURCE_AUTHORITY_DIGEST,
    build_track12h_implementation_review,
    load_track12h_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12h_review_cli import VALIDATION


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12h_implementation_review()
    assert document == build_track12h_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert document["reviewDate"] == REVIEW_DATE == "2026-12-05"
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == REVIEW_STATUS == "accepted-by-principal-systems-architect"
    assert document["sessionId"] == "intelligence-track-12h"
    assert document["verdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
    assert document["runtimeSourceDisposition"] == "runtime-asset-officially-unavailable"
    assert document["runtimeSourceAuthoritySealed"] is False
    assert document["authorityVersion"] == "not-issued"
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["metadataBindsAsset"] is False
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
    assert document["evidenceRecordsRewritten"] is False
    assert document["evidenceReviewStatus"] == "pending-principal-architect-review"
    assert document["alternateRepositoryAdopted"] is False
    assert document["alternateSourceAuthorized"] is False
    assert document["mirrorAuthorized"] is False
    assert document["packageSourceAuthorized"] is False
    assert document["runtimeSubstituteAuthorized"] is False
    assert document["historicalRuntimeReused"] is False
    identity = document["boundRuntime"]
    assert identity["version"] == "v1.31.1"
    assert identity["archiveBytes"] == 11_413_655
    assert identity["archiveSha256"] == (
        "c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9"
    )
    assert identity["library"] == "libonnxruntime.so.1.31.1"
    assert identity["librarySha256"] == (
        "a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea"
    )
    assert identity["dependencyClosure"] == (
        "7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd"
    )
    assert identity["provider"] == "CPUExecutionProvider"
    assert identity["reconfirmedByReleaseMetadata"] is False
    assert identity["overwritten"] is False
    request = document["releaseRequest"]
    assert request["observedAt"] == "2026-12-05T20:55:32Z"
    assert request["endpoint"] == (
        "https://api.github.com/repos/microsoft/onnxruntime/releases/tags/v1.31.1"
    )
    assert request["method"] == "GET"
    assert request["accept"] == "application/vnd.github+json"
    assert request["apiVersion"] == "2026-03-10"
    assert request["authentication"] == "none"
    assert request["status"] == 404
    assert request["contentType"] == "application/json; charset=utf-8"
    assert request["bytes"] == 133
    assert request["redirects"] == 0
    assert request["bodySha256"] == (
        "010563d2cfb8f1e87f700936ce59ee3a33364da46e3db41b0049227918ece74d"
    )
    assert request["releaseId"] == "not-returned"
    assert request["releaseNodeId"] == "not-returned"
    assert request["targetCommit"] == "not-returned"
    assert request["draft"] == "not-returned"
    assert request["prerelease"] == "not-returned"
    assert request["timestamps"] == "not-returned"
    assert request["assetCount"] == "not-returned"
    assert request["assetListDigest"] == "not-issued"
    repository = document["repositoryCorroboration"]
    assert repository["status"] == 404
    assert repository["bytes"] == 118
    assert repository["bodySha256"] == (
        "4f50e254a719a6b1b06b529bdaa08980e4acf0878aad0090cba7771f6ebdf0b9"
    )
    assert repository["alternateRepositoryAdopted"] is False
    asset = document["assetIdentity"]
    assert asset["assetObjectReturned"] is False
    assert asset["assetMetadataRequestMade"] is False
    assert asset["officialDigest"] == "not-published"
    assert asset["officialDigestComparison"] == "not-comparable"
    assert asset["localSha256RemainsMandatory"] is True
    for key in (
        "apiUrl",
        "architecture",
        "browserUrl",
        "contentType",
        "name",
        "nodeId",
        "size",
        "state",
        "timestamps",
        "uploader",
    ):
        assert asset[key] == "not-returned"
    methods = document["methodInterpretation"]
    assert methods["releaseMetadataJsonGet"] == "authoritative-metadata-method"
    assert methods["assetMetadataJsonGet"] == "permitted-only-after-exact-asset-id"
    assert methods["browserUrlHead"] == "observational-only"
    assert methods["priorBrowserHeadStatus"] == 404
    assert methods["priorBrowserHeadContentLength"] == 9
    assert methods["browserHeadRepeatedInTrack12h"] is False
    assert methods["browserHeadDoesNotEstablishPermanentAbsence"] is True
    assert methods["octetStream"] == "future-transfer-method"
    assert methods["documentedBinaryOutcomes"] == [200, 302]
    assert methods["publicResourcesWithoutAuthentication"] is True
    assert methods["assetApiBinaryRequestPerformed"] is False
    bounded = document["boundedRangeDecision"]
    assert bounded["performed"] is False
    assert bounded["liveRequestPermitted"] is False
    assert bounded["status"] == "not-performed"
    assert bounded["reason"] == "release-not-found-and-method-not-precommitted"
    assert bounded["archiveBodyBytesAccepted"] == 0
    assert bounded["assetIdBound"] is False
    assert bounded["guessedBrowserRouteUsed"] is False
    route = document["routePolicy"]
    assert route == seal_route_policy()
    assert route["routePolicyDigest"] == ROUTE_POLICY_DIGEST
    assert route["metadataRoute"]["established"] is False
    assert route["metadataRoute"]["observedStatus"] == 404
    assert route["assetApiRoute"]["assetId"] == "not-returned"
    assert route["binaryRoute"]["redirectLimit"] == 1
    assert route["binaryRoute"]["deliveryHostObserved"] is False
    assert route["arbitrarySuffixTrust"] is False
    assert route["binaryRoute"]["signedQueryPersisted"] is False
    assert route["browserUrlRole"] == "identity-metadata-only"
    assert route["documentedAssetBehavior"]["headRequired"] is False
    assert route["documentedAssetBehavior"]["rangeSemanticsDocumented"] is False
    checkpoint = document["checkpointDisposition"]
    assert checkpoint == seal_checkpoint_disposition()
    assert checkpoint["checkpointDigest"] == (
        "0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433"
    )
    assert checkpoint["approvable"] is False
    assert checkpoint["reusable"] is False
    assert checkpoint["attemptIssued"] is False
    assert checkpoint["historicalRecordModified"] is False
    assert checkpoint["dispositionDigest"] == DISPOSITION_DIGEST
    assert document["releaseMetadata"] == load_release_metadata()
    assert document["releaseMetadata"]["metadataDigest"] == METADATA_DIGEST
    assert document["sourceAuthority"] == seal_source_authority()
    assert document["sourceAuthority"]["sourceAuthorityDigest"] == SOURCE_AUTHORITY_DIGEST
    assert document["sourceAuthority"]["reviewStatus"] == "pending-principal-architect-review"
    assert checkpoint["historicalReviewDigest"] == HISTORICAL_REVIEW_DIGEST
    assert document["deviationsEstablishRuntimeAssetAuthority"] is False
    assert [item["id"] for item in document["acceptedDeviations"]] == [
        "repository-endpoint",
        "html-corroboration",
        "reachability-control",
    ]
    assert all(item["approval"] == "accepted" for item in document["acceptedDeviations"])
    assert all(
        item["establishesRuntimeAssetAuthority"] is False for item in document["acceptedDeviations"]
    )
    sequencing = document["verificationSequencing"]
    assert sequencing["firstComparisonCheck"] == "affected-by-leftover-comparison-file"
    assert sequencing["cleanRerunWinner"] is None
    assert sequencing["cleanRerunComparisonValidationStatus"] == "ok"
    assert sequencing["temporaryBuildDirectoriesRemoved"] is True
    assert sequencing["payloadExistedAfterCleanup"] is False
    changed = dict(document)
    changed["verdict"] = "CHANGED"
    assert review_digest(changed) != document["reviewDigest"]
    assert (
        sha256_text(canonical_dumps({k: v for k, v in document.items() if k != "reviewDigest"}))
        == document["reviewDigest"]
    )
    assert VALIDATION == ("track12h-implementation-review-validation",)
    assert all("execute" not in name for name in VALIDATION)
    record = (repo_root() / "docs/execution-records/intelligence-track-12h.md").read_text(
        encoding="utf-8"
    )
    narrative = (repo_root() / "docs/provenance/track12h-implementation-review.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] in record
    assert document["reviewDigest"] in narrative
    assert "accepted-by-principal-systems-architect" in record
    assert "accepted-by-principal-systems-architect" in narrative
    assert "RUNTIME ASSET OFFICIALLY UNAVAILABLE" in record
    assert "RUNTIME ASSET OFFICIALLY UNAVAILABLE" in narrative
    assert "review_digest" in narrative
    assert "not-issued" in record
    rendered = json.loads(canonical_dumps(document))
    assert rendered["verdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
