"""Track 12H source-authority tests. No test contacts a network or accepts an archive."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_BYTES,
    ARCHIVE_NAME,
    ARCHIVE_SHA256,
    AUTHORITY_SCHEMA,
    CHECKPOINT_DIGEST,
    CHECKPOINT_SCHEMA,
    DISPOSITION,
    HISTORICAL_REVIEW_DIGEST,
    METADATA_SCHEMA,
    RELEASE_RESPONSE_BODY,
    VALIDATION,
    VERDICT,
    SourceAuthorityError,
    browser_head_establishes_absence,
    checkpoint_disposition_schema,
    classify_assets,
    classify_digest,
    classify_octet_stream,
    disposition_for_release_status,
    evaluate_bounded_range,
    frozen_authority,
    live_bounded_range_permitted,
    load_checkpoint_disposition,
    load_release_metadata,
    load_source_authority,
    metadata_binds_asset,
    redact_github_url,
    release_metadata_schema,
    release_response_sha256,
    seal_checkpoint_disposition,
    seal_release_metadata,
    seal_source_authority,
    source_authority_schema,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12g_implementation_review import (
    load_track12g_implementation_review,
)

_HOSTS = frozenset({"release-assets.githubusercontent.com"})


def _asset(
    name: str = ARCHIVE_NAME,
    size: int = ARCHIVE_BYTES,
    digest: str | None = None,
    state: str = "uploaded",
) -> dict[str, object]:
    return {"digest": digest, "name": name, "size": size, "state": state}


def test_release_observation_is_a_sealed_404() -> None:
    document = load_release_metadata()
    assert document == seal_release_metadata()
    assert load_schema(METADATA_SCHEMA) == release_metadata_schema()
    assert document["httpStatus"] == 404
    assert document["releaseFound"] is False
    assert document["authenticationUsed"] is False
    assert document["apiVersion"] == "2026-03-10"
    assert document["archiveBodyBytesAccepted"] == 0
    assert document["candidatePayloadBytesAccepted"] == 0
    assert document["responseSha256"] == release_response_sha256()
    assert sha256_text(RELEASE_RESPONSE_BODY) == document["responseSha256"]
    assert document["metadataDigest"] == sha256_text(
        canonical_dumps({key: value for key, value in document.items() if key != "metadataDigest"})
    )
    assert document["boundIdentity"]["archiveSha256"] == ARCHIVE_SHA256
    assert document["boundIdentity"]["reconfirmedByReleaseMetadata"] is False
    assert document["assetMetadataRequested"] is False
    assert document["htmlCorroboration"]["htmlBodyPersisted"] is False
    assert document["htmlCorroboration"]["releasePageStatus"] == 404


def test_source_authority_withholds_transfer() -> None:
    document = load_source_authority()
    assert document == seal_source_authority()
    assert load_schema(AUTHORITY_SCHEMA) == source_authority_schema()
    assert document["disposition"] == DISPOSITION
    assert document["verdict"] == VERDICT
    assert document["runtimeSourceAuthoritySealed"] is False
    assert document["authorityVersion"] == "not-issued"
    assert document["transferAuthorized"] is False
    assert document["officialDigestStatus"] == "not-published"
    assert document["officialDigestMatchesSealedSha256"] == "not-comparable"
    assert document["localSha256StillMandatory"] is True
    assert document["metadataBindsAsset"] is False
    assert document["replacementPlanAuthorized"] is False
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["assetMetadataDigest"] == "not-issued"
    assert document["boundedRange"]["performed"] is False
    assert document["boundedRange"]["liveRequestPermitted"] is False
    assert document["methods"]["octetStream"]["performed"] is False
    assert document["methods"]["browserHead"]["establishesAbsence"] is False
    assert document["methods"]["browserHead"]["historicalStatus"] == 404
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["historicalRuntimeReused"] is False
    assert document["signedQueryPersisted"] is False
    for key, value in frozen_authority().items():
        assert document[key] == value
    assert document["sourceAuthorityDigest"] == sha256_text(
        canonical_dumps(
            {key: value for key, value in document.items() if key != "sourceAuthorityDigest"}
        )
    )


def test_checkpoint_disposition_is_non_reusable_and_historical_record_is_unchanged() -> None:
    document = load_checkpoint_disposition()
    historical = load_track12g_implementation_review()
    assert document == seal_checkpoint_disposition()
    assert load_schema(CHECKPOINT_SCHEMA) == checkpoint_disposition_schema()
    assert document["checkpointDigest"] == CHECKPOINT_DIGEST
    assert document["approvable"] is False
    assert document["reusable"] is False
    assert document["attemptIssued"] is False
    assert document["attemptId"] == "not-issued"
    assert document["historicalRecordModified"] is False
    assert (
        document["historicalReviewDigest"] == historical["reviewDigest"] == HISTORICAL_REVIEW_DIGEST
    )
    assert historical["operatorCheckpoint"]["approvable"] is False
    assert historical["localCheckpointDigest"] == CHECKPOINT_DIGEST
    record = Path(repo_root() / "candidates/authorization/track12g-implementation-review.json")
    assert json.loads(record.read_text(encoding="utf-8")) == historical


def test_validators_do_not_include_an_execute_command() -> None:
    assert VALIDATION == (
        "runtime-release-metadata-validation",
        "runtime-source-authority-validation",
        "runtime-checkpoint-disposition-validation",
    )
    assert all("execute" not in name for name in VALIDATION)


def test_digest_absence_is_not_a_conflict_and_a_difference_is() -> None:
    assert classify_digest(None, ARCHIVE_SHA256) == "absent"
    assert classify_digest("", ARCHIVE_SHA256) == "absent"
    assert classify_digest(ARCHIVE_SHA256, ARCHIVE_SHA256) == "match"
    assert classify_digest(f"sha256:{ARCHIVE_SHA256}", ARCHIVE_SHA256) == "match"
    assert classify_digest("sha256:" + ("ab" * 32), ARCHIVE_SHA256) == "conflict"


def test_exact_asset_selection_fails_closed() -> None:
    selected = classify_assets(
        [_asset()], name=ARCHIVE_NAME, size=ARCHIVE_BYTES, sealed_sha256=ARCHIVE_SHA256
    )
    assert selected["disposition"] == "runtime-source-authority-resolved"
    assert selected["digestStatus"] == "absent"
    matched = classify_assets(
        [_asset(digest=f"sha256:{ARCHIVE_SHA256}")],
        name=ARCHIVE_NAME,
        size=ARCHIVE_BYTES,
        sealed_sha256=ARCHIVE_SHA256,
    )
    assert matched["digestStatus"] == "match"
    absent = classify_assets(
        [], name=ARCHIVE_NAME, size=ARCHIVE_BYTES, sealed_sha256=ARCHIVE_SHA256
    )
    assert absent["disposition"] == "runtime-asset-officially-unavailable"
    duplicate = classify_assets(
        [_asset(), _asset()],
        name=ARCHIVE_NAME,
        size=ARCHIVE_BYTES,
        sealed_sha256=ARCHIVE_SHA256,
    )
    assert duplicate["code"] == "duplicate-name"
    assert duplicate["disposition"] == "blocked-by-unresolved-authority"
    conflict = classify_assets(
        [_asset(digest="sha256:" + ("cd" * 32))],
        name=ARCHIVE_NAME,
        size=ARCHIVE_BYTES,
        sealed_sha256=ARCHIVE_SHA256,
    )
    assert conflict["disposition"] == "fresh-runtime-identity-conflict"
    size_conflict = classify_assets(
        [_asset(size=ARCHIVE_BYTES + 1)],
        name=ARCHIVE_NAME,
        size=ARCHIVE_BYTES,
        sealed_sha256=ARCHIVE_SHA256,
    )
    assert size_conflict["code"] == "size"
    other_name = classify_assets(
        [_asset(name="onnxruntime-linux-aarch64-1.31.1.tgz")],
        name="onnxruntime-linux-aarch64-1.31.1.tgz",
        size=ARCHIVE_BYTES,
        sealed_sha256=ARCHIVE_SHA256,
    )
    assert other_name["code"] == "architecture"


def test_release_404_does_not_bind_an_asset() -> None:
    assert disposition_for_release_status(404) == "runtime-asset-officially-unavailable"
    assert disposition_for_release_status(401) == "blocked-by-unresolved-authority"
    assert metadata_binds_asset(release_found=False, digest_status="absent", unique=False) is False
    assert metadata_binds_asset(release_found=True, digest_status="absent", unique=True) is True
    assert metadata_binds_asset(release_found=True, digest_status="conflict", unique=True) is False


def test_octet_stream_200_and_302_are_future_transfer_outcomes() -> None:
    assert classify_octet_stream(200, "application/octet-stream") == "future-transfer-outcome"
    assert classify_octet_stream(302, "application/octet-stream") == "future-transfer-outcome"
    assert classify_octet_stream(404, "application/octet-stream") == "fail-closed"
    assert classify_octet_stream(200, "application/vnd.github+json") == "not-a-binary-request"


@pytest.mark.parametrize("status", [200, 302, 404, 206])
def test_browser_head_is_not_authority(status: int) -> None:
    assert browser_head_establishes_absence(status) is False


def test_live_bounded_range_stays_unpermitted_without_a_precommitted_method() -> None:
    assert (
        live_bounded_range_permitted(
            implementation_precommitted=False,
            release_found=False,
            asset_id_known=False,
        )
        is False
    )
    assert (
        live_bounded_range_permitted(
            implementation_precommitted=True,
            release_found=False,
            asset_id_known=True,
        )
        is False
    )


def test_bounded_range_accepts_one_honored_byte_and_aborts_a_larger_body() -> None:
    accepted = evaluate_bounded_range(
        range_header="bytes=0-0",
        status=206,
        body=b"Z",
        range_honored=True,
        persisted=False,
        retry=False,
        redirects=(),
        allowed_redirect_hosts=_HOSTS,
    )
    assert accepted["code"] == "accepted"
    assert accepted["acceptedBodyBytes"] == 1
    assert accepted["archiveIdentity"] is False
    assert accepted["transportSha256"] != ARCHIVE_SHA256
    oversized = evaluate_bounded_range(
        range_header="bytes=0-0",
        status=200,
        body=b"ZZ",
        range_honored=True,
        persisted=False,
        retry=False,
        redirects=(),
        allowed_redirect_hosts=_HOSTS,
    )
    assert oversized["code"] == "body-cap"
    assert oversized["acceptedBodyBytes"] == 0
    ignored = evaluate_bounded_range(
        range_header="bytes=0-0",
        status=200,
        body=b"Z",
        range_honored=False,
        persisted=False,
        retry=False,
        redirects=(),
        allowed_redirect_hosts=_HOSTS,
    )
    assert ignored["code"] == "ignored-range"


def test_bounded_range_rejects_retry_persistence_and_unapproved_status() -> None:
    retry = evaluate_bounded_range(
        range_header="bytes=0-0",
        status=206,
        body=b"Z",
        range_honored=True,
        persisted=False,
        retry=True,
        redirects=(),
        allowed_redirect_hosts=_HOSTS,
    )
    assert retry["code"] == "retry"
    persisted = evaluate_bounded_range(
        range_header="bytes=0-0",
        status=206,
        body=b"Z",
        range_honored=True,
        persisted=True,
        retry=False,
        redirects=(),
        allowed_redirect_hosts=_HOSTS,
    )
    assert persisted["code"] == "persistence"
    assert persisted["persisted"] is False
    missing = evaluate_bounded_range(
        range_header="bytes=0-0",
        status=404,
        body=b"",
        range_honored=True,
        persisted=False,
        retry=False,
        redirects=(),
        allowed_redirect_hosts=_HOSTS,
    )
    assert missing["code"] == "status"


def test_redirect_is_redacted_before_body_acceptance_and_suffixes_are_rejected() -> None:
    location = "https://release-assets.githubusercontent.com/object/runtime?X-Amz-Signature=secret"
    redacted = redact_github_url(location, _HOSTS)
    assert redacted == "https://release-assets.githubusercontent.com/object/runtime"
    assert "secret" not in redacted
    redirected = evaluate_bounded_range(
        range_header="bytes=0-0",
        status=302,
        body=b"",
        range_honored=False,
        persisted=False,
        retry=False,
        redirects=(location,),
        allowed_redirect_hosts=_HOSTS,
    )
    assert redirected["code"] == "accepted"
    assert redirected["acceptedBodyBytes"] == 0
    with pytest.raises(SourceAuthorityError) as suffix:
        redact_github_url("https://evil.release-assets.githubusercontent.com/object", _HOSTS)
    assert suffix.value.code == "unexpected-host"
    with pytest.raises(SourceAuthorityError) as parent:
        redact_github_url("https://githubusercontent.com/object", _HOSTS)
    assert parent.value.code == "unexpected-host"
    rejected = evaluate_bounded_range(
        range_header="bytes=0-0",
        status=302,
        body=b"",
        range_honored=False,
        persisted=False,
        retry=False,
        redirects=("https://evil.release-assets.githubusercontent.com/object",),
        allowed_redirect_hosts=_HOSTS,
    )
    assert rejected["code"] == "unexpected-host"
    second = evaluate_bounded_range(
        range_header="bytes=0-0",
        status=302,
        body=b"",
        range_honored=False,
        persisted=False,
        retry=False,
        redirects=(location, location),
        allowed_redirect_hosts=_HOSTS,
    )
    assert second["code"] == "redirect-limit"


def test_module_has_no_network_client() -> None:
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/runtime_source_authority.py"
    ).read_text(encoding="utf-8")
    assert "urlopen" not in source
    assert "socket" not in source
    assert "requests" not in source
