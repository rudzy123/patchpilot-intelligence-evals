"""Track 12J restored-runtime confirmation tests. No test contacts a network."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    ASSET_RESPONSE_BYTES,
    AUTHORITY_SCHEMA,
    BLOCKING_CODE,
    DISPOSITION,
    METADATA_SCHEMA,
    RELEASE_RESPONSE_BYTES,
    VALIDATION,
    VERDICT,
    authority_document,
    authority_schema,
    classify,
    frozen_authority,
    future_preflight_may_accept_body_byte_one,
    historical_baseline,
    live_observation,
    load_authority,
    load_metadata,
    metadata_document,
    metadata_schema,
    revalidation_comparison,
    revalidation_matches,
    session_body_bytes_accepted,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12i_implementation_review import (
    COMPARISON_DIGEST,
    DECISION_DIGEST,
    DISPOSITION_DIGEST,
    LANDSCAPE_DIGEST,
    METADATA_DIGEST,
    PIN_BYTES,
    PIN_COMMIT,
    PIN_DIGEST,
    ROUTE_POLICY_DIGEST,
    SOURCE_AUTHORITY_DIGEST,
    TRACK12H_REVIEW_DIGEST,
)


def test_live_observation_blocks_on_the_unresolved_tag_commit() -> None:
    observed = live_observation()
    result = classify(observed)
    assert result["disposition"] == DISPOSITION
    assert result["blockingCode"] == BLOCKING_CODE
    assert result["verdict"] == VERDICT
    assert result["runtimeSourceAuthoritySealed"] is False
    assert result["planUpdateAuthorized"] is False
    assert result["transferAuthorized"] is False
    assert result["binaryBodyBytesAccepted"] == 0
    comparison = revalidation_comparison(observed)
    assert comparison["officialDigest"] == "match"
    assert comparison["releaseId"] == "match"
    assert comparison["assetId"] == "match"
    assert comparison["assetName"] == "match"
    assert comparison["size"] == "match"
    assert comparison["state"] == "match"
    assert comparison["uniqueness"] == "match"
    assert comparison["draft"] == "match"
    assert comparison["prerelease"] == "match"
    assert comparison["tagTarget"] == "unresolved"
    assert revalidation_matches(observed) is False
    assert observed["releaseResponseBytes"] == RELEASE_RESPONSE_BYTES
    assert observed["assetResponseBytes"] == ASSET_RESPONSE_BYTES
    assert RELEASE_RESPONSE_BYTES < PIN_BYTES
    assert ASSET_RESPONSE_BYTES < PIN_BYTES


def test_exact_cpu_asset_is_unique() -> None:
    observed = live_observation()
    names = [row["name"] for row in observed["inventory"]]
    assert names.count("onnxruntime-linux-x64-1.31.1.tgz") == 1
    assert sum(1 for row in observed["inventory"] if row["id"] == 679207935) == 1
    assert len(observed["inventory"]) == 10


def test_duplicate_cpu_asset_fails_closed() -> None:
    observed = live_observation()
    observed["inventory"].append({"id": 1, "name": "onnxruntime-linux-x64-1.31.1.tgz"})
    result = classify(observed)
    assert result["disposition"] == "runtime-asset-missing-or-duplicate"
    assert result["blockingCode"] == "duplicate-asset"
    assert result["transferAuthorized"] is False


def test_missing_cpu_asset_fails_closed() -> None:
    observed = live_observation()
    observed["inventory"] = [
        row for row in observed["inventory"] if row["name"] != "onnxruntime-linux-x64-1.31.1.tgz"
    ]
    result = classify(observed)
    assert result["disposition"] == "runtime-asset-missing-or-duplicate"
    assert result["blockingCode"] == "missing-asset"


def test_digest_conflict_diverges_before_the_unresolved_commit() -> None:
    observed = live_observation()
    observed["asset"]["digest"] = "sha256:" + ("ab" * 32)
    result = classify(observed)
    assert result["disposition"] == "runtime-source-identity-diverged"
    assert result["blockingCode"] == "identity-digest"
    assert revalidation_comparison(observed)["officialDigest"] == "diverged"


def test_absent_digest_blocks_confirmation() -> None:
    observed = live_observation()
    observed["asset"]["digest"] = None
    result = classify(observed)
    assert result["disposition"] == "blocked-by-unresolved-authority"
    assert result["blockingCode"] == "digest-absent"
    assert revalidation_comparison(observed)["officialDigest"] == "absent"


def test_draft_and_prerelease_are_ineligible() -> None:
    draft = live_observation()
    draft["draft"] = True
    assert classify(draft)["disposition"] == "runtime-release-state-ineligible"
    assert classify(draft)["blockingCode"] == "draft"
    prerelease = live_observation()
    prerelease["prerelease"] = True
    assert classify(prerelease)["blockingCode"] == "prerelease"
    opened = live_observation()
    opened["asset"]["state"] = "open"
    assert classify(opened)["blockingCode"] == "asset-state"


def test_release_404_reports_the_asset_missing() -> None:
    observed = live_observation()
    observed["releaseStatus"] = 404
    observed["draft"] = True
    result = classify(observed)
    assert result["disposition"] == "runtime-asset-missing-or-duplicate"
    assert result["blockingCode"] == "release-not-found"


def test_authentication_binary_and_range_block() -> None:
    authenticated = live_observation()
    authenticated["authenticationRequired"] = True
    assert classify(authenticated)["blockingCode"] == "authentication-required"
    binary = live_observation()
    binary["binaryBodyBytesAccepted"] = PIN_BYTES
    assert classify(binary)["blockingCode"] == "binary-body"
    ranged = live_observation()
    ranged["boundedRangePerformed"] = True
    assert classify(ranged)["blockingCode"] == "bounded-range"
    octet = live_observation()
    octet["octetStreamAcceptSent"] = True
    assert classify(octet)["blockingCode"] == "octet-stream-sent"


def test_identity_drift_is_closed() -> None:
    release = live_observation()
    release["releaseId"] = 1
    assert classify(release)["blockingCode"] == "identity-release-id"
    tag = live_observation()
    tag["tagName"] = "v1.32.0"
    assert classify(tag)["blockingCode"] == "identity-tag"
    sized = live_observation()
    sized["asset"]["size"] = PIN_BYTES + 1
    assert classify(sized)["blockingCode"] == "identity-size"
    named = live_observation()
    named["asset"]["name"] = "onnxruntime-linux-x64-gpu_cuda12-1.31.1.tgz"
    assert classify(named)["blockingCode"] == "identity-asset-name"


def test_signed_query_is_not_persisted_as_authority() -> None:
    observed = live_observation()
    observed["asset"]["browserDownloadUrl"] = observed["asset"]["browserDownloadUrl"] + "?sig=1"
    assert classify(observed)["blockingCode"] == "signed-query"


def test_matching_commit_confirms_without_transfer() -> None:
    observed = live_observation()
    observed["tagCommitSha"] = PIN_COMMIT
    result = classify(observed)
    assert result["disposition"] == "runtime-source-authority-confirmed"
    assert result["runtimeSourceAuthoritySealed"] is True
    assert result["planUpdateAuthorized"] is True
    assert result["transferAuthorized"] is False
    assert result["binaryBodyBytesAccepted"] == 0
    assert revalidation_matches(observed) is True
    assert session_body_bytes_accepted() == 0


def test_different_commit_diverges() -> None:
    observed = live_observation()
    observed["tagCommitSha"] = "a" * 40
    assert classify(observed)["blockingCode"] == "tag-commit-diverged"
    assert classify(observed)["disposition"] == "runtime-source-identity-diverged"


def test_immutable_flag_does_not_replace_the_commit() -> None:
    observed = live_observation()
    observed["immutable"] = True
    assert classify(observed)["blockingCode"] == "tag-commit-unresolved"


def test_revalidation_drift_stops_before_body_byte_one() -> None:
    assert future_preflight_may_accept_body_byte_one(authority_sealed=False, matches=True) is False
    assert future_preflight_may_accept_body_byte_one(authority_sealed=True, matches=False) is False
    assert future_preflight_may_accept_body_byte_one(authority_sealed=True, matches=True) is True
    assert session_body_bytes_accepted() == 0
    drifted = live_observation()
    drifted["tagCommitSha"] = PIN_COMMIT
    drifted["asset"]["size"] = PIN_BYTES - 1
    assert revalidation_matches(drifted) is False
    assert revalidation_comparison(drifted)["size"] == "diverged"


def test_sealed_records_match_their_schemas() -> None:
    metadata = load_metadata()
    authority = load_authority()
    assert metadata == metadata_document()
    assert authority == authority_document()
    assert load_schema(METADATA_SCHEMA) == metadata_schema()
    assert load_schema(AUTHORITY_SCHEMA) == authority_schema()
    assert metadata["exactCpuNameCount"] == 1
    assert metadata["exactCpuIdCount"] == 1
    assert metadata["asset"]["digest"] == PIN_DIGEST
    assert metadata["release"]["tagCommitSha"] is None
    assert metadata["release"]["targetCommitish"] == "rel-1.31.1"
    assert metadata["release"]["immutable"] is False
    assert metadata["release"]["targetCommitishIsCommitSha"] is False
    assert metadata["binaryBodyBytesAccepted"] == 0
    assert metadata["boundedRangePerformed"] is False
    assert metadata["octetStreamAcceptSent"] is False
    assert metadata["boundLibrary"]["reconfirmedByReleaseMetadata"] is False
    assert authority["disposition"] == DISPOSITION
    assert authority["verdict"] == VERDICT
    assert authority["authorityVersion"] == "not-issued"
    assert authority["runtimeSourceAuthoritySealed"] is False
    assert authority["planUpdateAuthorized"] is False
    assert authority["correctedAcquisitionPlanUpdateAuthorized"] is False
    assert authority["transferAuthorized"] is False
    assert authority["revalidationContract"]["bodyByteOneAuthorized"] is False
    assert authority["revalidationContract"]["driftStopsBeforeBodyByteOne"] is True
    assert authority["revalidationContract"]["releaseImmutable"] is False
    assert authority["revalidationContract"]["matches"] is False
    assert authority["routePolicy"]["credentials"] is False
    assert authority["routePolicy"]["signedQueryPersisted"] is False
    assert authority["routePolicy"]["arbitrarySuffixTrust"] is False
    assert authority["routePolicy"]["binaryRouteObserved"] is False
    assert authority["routePolicy"]["browserUrlRole"] == "future-binary-identity-only"
    for key, value in frozen_authority().items():
        assert authority[key] == value
    assert authority["graphLoaded"] is False
    assert authority["modelSessionCreated"] is False
    assert authority["runInvoked"] is False
    assert "retrievedAt" not in json.dumps(authority)
    assert "?" not in json.dumps(metadata)
    assert "?" not in json.dumps(authority)


def test_component_digests_bind_their_bodies() -> None:
    metadata = metadata_document()
    authority = authority_document()
    assert metadata["releaseMetadataDigest"] == sha256_text(canonical_dumps(metadata["release"]))
    assert metadata["assetMetadataDigest"] == sha256_text(canonical_dumps(metadata["asset"]))
    assert metadata["selectedAssetListDigest"] == sha256_text(
        canonical_dumps(metadata["selectedAssetList"])
    )
    assert metadata["metadataDigest"] == sha256_text(
        canonical_dumps({key: value for key, value in metadata.items() if key != "metadataDigest"})
    )
    assert authority["routePolicyDigest"] == sha256_text(canonical_dumps(authority["routePolicy"]))
    assert authority["revalidationContractDigest"] == sha256_text(
        canonical_dumps(authority["revalidationContract"])
    )
    assert authority["sourceAuthorityDigest"] == sha256_text(
        canonical_dumps(
            {key: value for key, value in authority.items() if key != "sourceAuthorityDigest"}
        )
    )
    assert authority["sourceAuthorityDigest"] != metadata["metadataDigest"]


def test_historical_records_remain_stable() -> None:
    baseline = historical_baseline()
    assert baseline["track12hMetadataDigest"] == METADATA_DIGEST
    assert baseline["track12hRoutePolicyDigest"] == ROUTE_POLICY_DIGEST
    assert baseline["track12hSourceAuthorityDigest"] == SOURCE_AUTHORITY_DIGEST
    assert baseline["checkpointDispositionDigest"] == DISPOSITION_DIGEST
    assert baseline["track12hReviewDigest"] == TRACK12H_REVIEW_DIGEST
    assert baseline["landscapeDigest"] == LANDSCAPE_DIGEST
    assert baseline["comparisonDigest"] == COMPARISON_DIGEST
    assert baseline["decisionDigest"] == DECISION_DIGEST
    assert baseline["track12hVerdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
    assert baseline["track12hRuntimeSourceAuthoritySealed"] is False
    assert baseline["checkpointApprovable"] is False
    assert baseline["checkpointReusable"] is False
    assert baseline["historicalRecordsModified"] is False
    assert baseline["track12gCheckpointResurrected"] is False
    assert baseline["restorationObserved"] is True
    assert baseline["furtherWaitingRequired"] is False
    assert baseline["decision"] == "wait-for-exact-runtime-restoration"
    checkpoint = "0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433"
    assert baseline["checkpointDigest"] == checkpoint


def test_commands_are_validators_only() -> None:
    assert VALIDATION == (
        "restored-runtime-metadata-validation",
        "restored-runtime-source-authority-validation",
    )
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/restored_runtime_source_authority.py"
    ).read_text(encoding="utf-8")
    assert "urlopen" not in source
    assert "urllib.request" not in source
