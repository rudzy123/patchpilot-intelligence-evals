"""Track 12K tag-target authority tests. No test contacts a network."""

from __future__ import annotations

import json
from copy import deepcopy
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    ASSET_RESPONSE_SHA256 as TRACK12J_ASSET_RESPONSE_SHA256,
)
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    RELEASE_RESPONSE_SHA256 as TRACK12J_RELEASE_RESPONSE_SHA256,
)
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    live_observation as track12j_observation,
)
from patchpilot_intelligence_evals.runtime_tag_target_authority import (
    ASSET_RESPONSE_BYTES,
    ASSET_RESPONSE_SHA256,
    AUTHORITY_SCHEMA,
    AUTHORITY_VERSION,
    COMMIT_RESPONSE_BYTES,
    DISPOSITION,
    EVIDENCE_SCHEMA,
    PARENT_SHA,
    REF_RESPONSE_BYTES,
    RELEASE_RESPONSE_BYTES,
    RELEASE_RESPONSE_SHA256,
    TRACK12G_CHECKPOINT,
    TRACK12J_REVIEW_DIGEST,
    TRACK12J_SOURCE_AUTHORITY_DIGEST,
    TREE_SHA,
    VALIDATION,
    VERDICT,
    authority_document,
    authority_schema,
    classify,
    evidence_document,
    evidence_schema,
    frozen_authority,
    future_preflight_may_accept_body_byte_one,
    historical_baseline,
    live_observation,
    load_authority,
    load_evidence,
    object_url,
    peel_chain,
    revalidation_comparison,
    revalidation_matches,
    session_body_bytes_accepted,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12i_implementation_review import (
    PIN_BYTES,
    PIN_COMMIT,
    PIN_DIGEST,
)

_TAG = "v1.31.1"


def _tag(sha: str, kind: str, target: str) -> dict[str, Any]:
    if kind == "commit":
        target_url = object_url("commit", target)
    elif kind == "tag":
        target_url = object_url("tag", target)
    else:
        target_url = "https://example.invalid/blob"
    return {
        "bytes": 128,
        "messageSha256": "ab" * 32,
        "nodeId": "tag-node",
        "objectSha": target,
        "objectType": kind,
        "objectUrl": target_url,
        "responseContentType": "application/json; charset=utf-8",
        "responseSha256": "cd" * 32,
        "sha": sha,
        "status": 200,
        "tag": _TAG,
        "taggerDate": "2026-10-23T12:10:25Z",
        "taggerEmail": "example@example.com",
        "taggerName": "example",
        "url": object_url("tag", sha),
        "verificationReason": "unsigned",
        "verificationVerified": False,
    }


def _annotated(links: list[tuple[str, str, str]]) -> dict[str, Any]:
    observed = deepcopy(live_observation())
    first = links[0][0]
    observed["gitRef"]["objectType"] = "tag"
    observed["gitRef"]["objectSha"] = first
    observed["gitRef"]["objectUrl"] = object_url("tag", first)
    observed["tagObjects"] = [_tag(*item) for item in links]
    observed["retrievalOrder"] = [
        "git-ref",
        *["git-tag"] * len(links),
        "git-commit",
        "release-by-tag",
        "exact-asset",
    ]
    return observed


def test_lightweight_tag_seals_on_the_required_commit() -> None:
    observed = live_observation()
    chain = peel_chain(observed)
    result = classify(observed)
    assert chain["classification"] == "lightweight"
    assert chain["objects"] == []
    assert chain["visitedShaCount"] == 0
    assert chain["cycleDetected"] is False
    assert chain["depthBreached"] is False
    assert chain["terminalType"] == "commit"
    assert chain["terminalSha"] == PIN_COMMIT
    assert result["disposition"] == DISPOSITION
    assert result["verdict"] == VERDICT
    assert result["runtimeSourceAuthoritySealed"] is True
    assert result["authorityVersion"] == AUTHORITY_VERSION
    assert result["correctedAcquisitionPlanUpdateAuthorized"] is False
    assert result["transferAuthorized"] is False
    assert result["binaryBodyBytesAccepted"] == 0
    assert revalidation_matches(observed) is True
    assert observed["gitRef"]["bytes"] == REF_RESPONSE_BYTES
    assert observed["commit"]["bytes"] == COMMIT_RESPONSE_BYTES
    assert observed["release"]["bytes"] == RELEASE_RESPONSE_BYTES
    assert observed["asset"]["bytes"] == ASSET_RESPONSE_BYTES
    assert REF_RESPONSE_BYTES < PIN_BYTES
    assert COMMIT_RESPONSE_BYTES < PIN_BYTES
    assert RELEASE_RESPONSE_BYTES < PIN_BYTES
    assert ASSET_RESPONSE_BYTES < PIN_BYTES
    assert observed["tagObjects"] == []
    assert observed["release"]["targetCommitish"] == "rel-1.31.1"
    assert observed["branchLookupUsedAsAuthority"] is False


def test_annotated_and_nested_tags_seal_when_they_peel_to_the_commit() -> None:
    one = "1" * 40
    two = "2" * 40
    three = "3" * 40
    annotated = _annotated([(one, "commit", PIN_COMMIT)])
    nested = _annotated([(one, "tag", two), (two, "commit", PIN_COMMIT)])
    depth3 = _annotated(
        [
            (one, "tag", two),
            (two, "tag", three),
            (three, "commit", PIN_COMMIT),
        ]
    )
    for observed in (annotated, nested, depth3):
        result = classify(observed)
        assert result["disposition"] == DISPOSITION
        assert result["blockingCode"] == "none"
        assert result["transferAuthorized"] is False
        assert revalidation_matches(observed) is False
    assert peel_chain(annotated)["visitedShaCount"] == 1
    assert peel_chain(nested)["visitedShaCount"] == 2
    assert peel_chain(depth3)["visitedShaCount"] == 3
    assert revalidation_comparison(annotated)["objectType"] == "diverged"
    assert revalidation_comparison(nested)["tagObjectCount"] == "diverged"
    assert revalidation_comparison(depth3)["commitSha"] == "match"


def test_cycle_and_depth_failures_are_invalid_chains() -> None:
    one = "1" * 40
    two = "2" * 40
    three = "3" * 40
    four = "4" * 40
    cycle = classify(_annotated([(one, "tag", one)]))
    assert cycle["disposition"] == "tag-object-chain-invalid"
    assert cycle["blockingCode"] == "tag-cycle"
    mutual = classify(_annotated([(one, "tag", two), (two, "tag", one)]))
    assert mutual["blockingCode"] == "tag-cycle"
    depth = classify(
        _annotated(
            [
                (one, "tag", two),
                (two, "tag", three),
                (three, "tag", four),
                (four, "commit", PIN_COMMIT),
            ]
        )
    )
    assert depth["disposition"] == "tag-object-chain-invalid"
    assert depth["blockingCode"] == "tag-depth-exceeded"
    assert (
        peel_chain(
            _annotated(
                [
                    (one, "tag", two),
                    (two, "tag", three),
                    (three, "tag", four),
                    (four, "commit", PIN_COMMIT),
                ]
            )
        )["visitedShaCount"]
        == 3
    )
    blob = classify(_annotated([(one, "blob", PIN_COMMIT)]))
    assert blob["blockingCode"] == "unsupported-object-type"


def test_commit_divergence_and_endpoint_mismatch_fail_closed() -> None:
    other = "ab" * 20
    diverged = deepcopy(live_observation())
    diverged["gitRef"]["objectSha"] = other
    diverged["gitRef"]["objectUrl"] = object_url("commit", other)
    diverged["commit"]["sha"] = other
    diverged["commit"]["url"] = object_url("commit", other)
    diverged["commit"]["finalUrl"] = object_url("commit", other)
    result = classify(diverged)
    assert result["disposition"] == "tag-target-diverged"
    assert result["blockingCode"] == "commit-diverged"
    assert result["runtimeSourceAuthoritySealed"] is False
    mismatched = deepcopy(live_observation())
    mismatched["commit"]["treeSha"] = "cd" * 20
    assert classify(mismatched)["blockingCode"] == "commit-endpoint-mismatch"
    substituted = deepcopy(live_observation())
    substituted["release"]["targetCommitish"] = PIN_COMMIT
    substituted["gitRef"]["objectSha"] = other
    substituted["gitRef"]["objectUrl"] = object_url("commit", other)
    assert classify(substituted)["disposition"] == "tag-target-diverged"


def test_asset_drift_and_duplicates_diverge() -> None:
    drifted = deepcopy(live_observation())
    drifted["asset"]["digest"] = "ef" * 32
    drifted["releaseAsset"]["digest"] = "ef" * 32
    result = classify(drifted)
    assert result["disposition"] == "release-asset-identity-diverged"
    assert result["blockingCode"] == "identity-digest"
    assert revalidation_comparison(drifted)["officialDigest"] == "diverged"
    duplicate = deepcopy(live_observation())
    duplicate["inventory"].append({"id": 1, "name": "onnxruntime-linux-x64-1.31.1.tgz"})
    assert classify(duplicate)["blockingCode"] == "duplicate-asset"
    missing = deepcopy(live_observation())
    missing["inventory"] = [
        row for row in missing["inventory"] if row["name"] != "onnxruntime-linux-x64-1.31.1.tgz"
    ]
    assert classify(missing)["blockingCode"] == "missing-asset"
    absent = deepcopy(live_observation())
    absent["asset"]["digest"] = None
    absent["releaseAsset"]["digest"] = None
    assert classify(absent)["disposition"] == "blocked-by-unresolved-authority"
    assert classify(absent)["blockingCode"] == "digest-absent"


def test_transport_and_branch_substitution_block_authority() -> None:
    missing_ref = deepcopy(live_observation())
    missing_ref["gitRef"]["status"] = 404
    assert classify(missing_ref)["disposition"] == "blocked-by-unresolved-authority"
    assert classify(missing_ref)["blockingCode"] == "ref-not-found"
    branch = deepcopy(live_observation())
    branch["branchLookupUsedAsAuthority"] = True
    assert classify(branch)["blockingCode"] == "branch-substituted"
    octet = deepcopy(live_observation())
    octet["octetStreamAcceptSent"] = True
    assert classify(octet)["blockingCode"] == "octet-stream-sent"
    unexpected = deepcopy(live_observation())
    unexpected["tagObjects"] = [_tag("1" * 40, "commit", PIN_COMMIT)]
    assert classify(unexpected)["blockingCode"] == "unexpected-tag-request"


def test_release_identity_continues_and_raw_responses_are_new() -> None:
    observed = live_observation()
    previous = track12j_observation()
    assert observed["inventory"] == previous["inventory"]
    assert observed["asset"]["id"] == 679207935
    assert observed["asset"]["name"] == "onnxruntime-linux-x64-1.31.1.tgz"
    assert observed["asset"]["size"] == PIN_BYTES
    assert observed["asset"]["digest"] == PIN_DIGEST
    assert observed["asset"]["state"] == "uploaded"
    assert observed["release"]["id"] == 424667771
    assert observed["release"]["draft"] is False
    assert observed["release"]["prerelease"] is False
    assert observed["release"]["immutable"] is False
    assert RELEASE_RESPONSE_SHA256 != TRACK12J_RELEASE_RESPONSE_SHA256
    assert ASSET_RESPONSE_SHA256 != TRACK12J_ASSET_RESPONSE_SHA256
    assert observed["release"]["bytes"] == previous["releaseResponseBytes"]
    assert observed["asset"]["bytes"] == previous["assetResponseBytes"]
    names = [row["name"] for row in observed["inventory"]]
    assert names.count("onnxruntime-linux-x64-1.31.1.tgz") == 1
    assert sum(1 for row in observed["inventory"] if row["id"] == 679207935) == 1


def test_revalidation_drift_stops_before_body_byte_one() -> None:
    assert future_preflight_may_accept_body_byte_one(authority_sealed=False, matches=True) is False
    assert future_preflight_may_accept_body_byte_one(authority_sealed=True, matches=False) is False
    assert future_preflight_may_accept_body_byte_one(authority_sealed=True, matches=True) is True
    assert session_body_bytes_accepted() == 0
    drifted = deepcopy(live_observation())
    drifted["asset"]["size"] = PIN_BYTES - 1
    drifted["releaseAsset"]["size"] = PIN_BYTES - 1
    assert revalidation_matches(drifted) is False
    assert revalidation_comparison(drifted)["size"] == "diverged"
    assert revalidation_comparison(drifted)["commitSha"] == "match"


def test_sealed_records_match_their_schemas() -> None:
    evidence = load_evidence()
    authority = load_authority()
    assert evidence == evidence_document()
    assert authority == authority_document()
    assert load_schema(EVIDENCE_SCHEMA) == evidence_schema()
    assert load_schema(AUTHORITY_SCHEMA) == authority_schema()
    assert evidence["classification"] == "lightweight"
    assert evidence["tagChain"]["objects"] == []
    assert evidence["tagChain"]["terminalSha"] == PIN_COMMIT
    assert evidence["tagChain"]["maximumDepth"] == 3
    assert evidence["commit"]["sha"] == PIN_COMMIT
    assert evidence["commit"]["treeSha"] == TREE_SHA
    assert evidence["commit"]["parents"][0]["sha"] == PARENT_SHA
    assert evidence["commit"]["verificationVerified"] is True
    assert evidence["commit"]["verificationReason"] == "valid"
    assert evidence["release"]["targetCommitishIsTagAuthority"] is False
    assert evidence["exactCpuNameCount"] == 1
    assert evidence["exactCpuIdCount"] == 1
    assert evidence["binaryBodyBytesAccepted"] == 0
    assert evidence["boundedRangePerformed"] is False
    assert evidence["octetStreamAcceptSent"] is False
    assert evidence["boundLibrary"]["reconfirmedByTagMetadata"] is False
    assert authority["disposition"] == DISPOSITION
    assert authority["verdict"] == VERDICT
    assert authority["authorityVersion"] == AUTHORITY_VERSION
    assert authority["runtimeSourceAuthoritySealed"] is True
    assert authority["correctedAcquisitionPlanUpdateAuthorized"] is False
    assert authority["transferAuthorized"] is False
    assert authority["planDigest"] == "not-issued"
    assert authority["revalidationContract"]["bodyByteOneAuthorized"] is False
    assert authority["revalidationContract"]["driftStopsBeforeBodyByteOne"] is True
    assert authority["revalidationContract"]["releaseImmutable"] is False
    assert authority["revalidationContract"]["matches"] is True
    assert authority["routePolicy"]["branchHeadAuthority"] is False
    assert authority["routePolicy"]["credentials"] is False
    assert authority["routePolicy"]["octetStreamAcceptSent"] is False
    assert authority["routePolicy"]["endpoints"][1]["requested"] is False
    for key, value in frozen_authority().items():
        assert authority[key] == value
    assert authority["graphLoaded"] is False
    assert authority["modelSessionCreated"] is False
    assert authority["runInvoked"] is False
    assert "retrievedAt" not in json.dumps(evidence)
    assert "retrievedAt" not in json.dumps(authority)
    assert "?" not in json.dumps(evidence)
    assert "?" not in json.dumps(authority)


def test_evidence_set_digests_bind_their_bodies() -> None:
    evidence = evidence_document()
    authority = authority_document()
    assert evidence["gitReferenceDigest"] == sha256_text(canonical_dumps(evidence["gitRef"]))
    assert evidence["tagChainDigest"] == sha256_text(canonical_dumps(evidence["tagChain"]))
    assert evidence["commitMetadataDigest"] == sha256_text(canonical_dumps(evidence["commit"]))
    assert evidence["releaseMetadataDigest"] == sha256_text(canonical_dumps(evidence["release"]))
    assert evidence["assetMetadataDigest"] == sha256_text(canonical_dumps(evidence["asset"]))
    assert evidence["selectedAssetListDigest"] == sha256_text(
        canonical_dumps(evidence["selectedAssetList"])
    )
    assert evidence["evidenceSetDigest"] == sha256_text(canonical_dumps(evidence["evidenceSet"]))
    assert evidence["evidenceDigest"] == sha256_text(
        canonical_dumps({key: value for key, value in evidence.items() if key != "evidenceDigest"})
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
    assert authority["evidenceSetDigest"] == evidence["evidenceSetDigest"]
    assert authority["sourceAuthorityDigest"] != evidence["evidenceDigest"]
    assert evidence["evidenceSet"]["tagObjectResponseSha256"] == []
    assert evidence["evidenceSet"]["authenticationUsed"] is False
    assert evidence["evidenceSet"]["binaryBodyBytesAccepted"] == 0


def test_historical_records_remain_stable() -> None:
    baseline = historical_baseline()
    assert baseline["checkpointDigest"] == TRACK12G_CHECKPOINT
    assert baseline["checkpointApprovable"] is False
    assert baseline["checkpointReusable"] is False
    assert baseline["track12hVerdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
    assert baseline["track12hRuntimeSourceAuthoritySealed"] is False
    assert baseline["track12iDecision"] == "wait-for-exact-runtime-restoration"
    assert baseline["restorationObserved"] is True
    assert baseline["furtherWaitingRequired"] is False
    assert baseline["track12jVerdict"] == "BLOCKED BY UNRESOLVED AUTHORITY"
    assert baseline["track12jBlockingCode"] == "tag-commit-unresolved"
    assert baseline["track12jDisposition"] == "blocked-by-unresolved-authority"
    assert baseline["track12jRuntimeSourceAuthoritySealed"] is False
    assert baseline["track12jSourceAuthorityDigest"] == TRACK12J_SOURCE_AUTHORITY_DIGEST
    assert baseline["track12jReviewDigest"] == TRACK12J_REVIEW_DIGEST
    assert baseline["track12jRecordsModified"] is False


def test_commands_are_validators_only() -> None:
    assert VALIDATION == (
        "git-tag-target-evidence-validation",
        "sealed-runtime-source-authority-validation",
    )
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/runtime_tag_target_authority.py"
    ).read_text(encoding="utf-8")
    assert "urlopen" not in source
    assert "urllib.request" not in source
