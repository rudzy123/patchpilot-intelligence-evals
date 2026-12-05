"""Corrected acquisition preflight stays zero-body until operator approval."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import pytest

from patchpilot_intelligence_evals.acquisition_attempt_state import derive_attempt_id
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.corpus import canonical_dumps
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    load_corrected_checkpoint,
    load_corrected_plan,
    load_historical_policy,
    load_route_evidence,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    HOST_COMMAND,
    SCHEMA_NAME,
    VALIDATION,
    HeaderExchange,
    assess_historical,
    build_canonical_preflight,
    load_canonical_preflight,
    preflight_schema,
    public_summary,
    recompute_authority,
    required_free_bytes,
    run_host_preflight,
)
from patchpilot_intelligence_evals.historical_integrity import evaluate_mounts
from patchpilot_intelligence_evals.schemas import repo_root, schema_path
from patchpilot_intelligence_evals.track12f_implementation_review import (
    load_track12f_implementation_review,
)

_ENTROPY = "a" * 32
_SECRET = "not-a-real-secret"


def _state() -> dict[str, Any]:
    return {
        "authorityCommit": "a" * 40,
        "authorityParent": "b" * 40,
        "dependenciesUnchanged": True,
        "failureCode": None,
        "originMain": "b" * 40,
        "payloadInGit": False,
        "status": "passed",
    }


def _historical() -> dict[str, Any]:
    return {
        "cleanupIncludesHistoricalRoots": False,
        "evidenceSealsMatch": True,
        "failureCode": None,
        "historicalCandidateMounted": False,
        "historicalRuntimeReused": False,
        "historicalWriteAuthority": False,
        "mountDecision": "ok",
        "mutationPerformed": False,
        "payloadUnchanged": True,
        "plannedMounts": [],
        "status": "passed",
    }


def _transport(authority: dict[str, Any], *, length_delta: int = 0, body: int = 0) -> Any:
    rows = list(authority["evidence"]["files"])
    by_origin = {str(row["origin"]["path"]): row for row in rows}
    by_terminal = {str(row["terminal"]["path"]): row for row in rows}
    transfer = str(authority["transferUrl"])
    release = str(authority["releasePageUrl"])
    final = str(authority["runtimeHops"]["finalHost"])
    archive_bytes = int(authority["archiveBytes"])

    def transport(url: str) -> HeaderExchange:
        parts = urlsplit(url)
        if url == release:
            return HeaderExchange(200, {"content-length": "2048"}, body)
        if url == transfer:
            location = f"https://{final}/runtime-object?X-Amz-Signature={_SECRET}"
            return HeaderExchange(302, {"location": location}, body)
        if parts.hostname == final:
            return HeaderExchange(
                200,
                {"accept-ranges": "bytes", "content-length": str(archive_bytes)},
                body,
            )
        if parts.query == "" and parts.path in by_origin:
            row = by_origin[parts.path]
            if str(row["routeClass"]) == "lfs-payload":
                location = (
                    f"https://{row['terminal']['host']}{row['terminal']['path']}"
                    f"?X-Amz-Signature={_SECRET}"
                )
                status = 302
            else:
                location = (
                    f"https://{row['terminal']['host']}{row['terminal']['path']}"
                    f"?etag={row['linkedIdentity']['value']}"
                )
                status = 307
            return HeaderExchange(status, {"content-length": "0", "location": location}, body)
        if parts.path in by_terminal:
            row = by_terminal[parts.path]
            length = int(row["contentLength"]) + length_delta
            return HeaderExchange(
                200,
                {
                    "accept-ranges": "bytes",
                    "content-length": str(length),
                    "etag": f'"{row["linkedIdentity"]["value"]}"',
                },
                body,
            )
        raise AssertionError(url)

    return transport


def _run(tmp_path: Path, transport: Any, *, free_bytes: int = 10**13) -> dict[str, Any]:
    parent = tmp_path / "parent"
    runtime = tmp_path / "runtime"
    model = tmp_path / "model"
    parent.mkdir()
    runtime.mkdir()
    model.mkdir()
    return run_host_preflight(
        transport=transport,
        parent=parent,
        runtime_root=runtime,
        model_root=model,
        repository_state=_state,
        entropy=lambda: _ENTROPY,
        free_bytes=free_bytes,
        filesystem_type="ext4",
        historical_result=_historical(),
    )


def test_recomputed_authority_matches_sealed_records() -> None:
    authority = recompute_authority()
    plan = load_corrected_plan()
    checkpoint = load_corrected_checkpoint()
    evidence = load_route_evidence()
    policy = load_historical_policy()
    review = load_track12f_implementation_review()
    assert authority["planDigest"] == plan["planDigest"] == review["planDigest"]
    assert authority["checkpointDigest"] == checkpoint["checkpointDigest"]
    assert authority["routeEvidenceDigest"] == evidence["evidenceDigest"]
    assert authority["historicalIntegrityDigest"] == policy["policyDigest"]
    assert authority["reviewDigest"] == review["reviewDigest"]
    assert authority["oldPlanStatus"] == "consumed"
    assert authority["oldPlanReusable"] is False
    assert authority["runtimeDecision"] == "fresh-digest-identical-runtime-required"
    space = required_free_bytes()
    assert space["requiredFreeBytes"] == (
        space["freeSpaceFloorBytes"] + space["freshRuntimeStagingBytes"] + space["reserveBytes"]
    )
    assert space["requiredFreeBytes"] > space["freeSpaceFloorBytes"]


def test_canonical_record_is_host_free() -> None:
    document = load_canonical_preflight()
    text = canonical_dumps(document)
    assert document == build_canonical_preflight()
    assert preflight_schema() == json.loads(schema_path(SCHEMA_NAME).read_text(encoding="utf-8"))
    for marker in ("/var/tmp", "/home/", "actualFreeBytes", "deviceId", "?", "X-Amz-", _SECRET):
        assert marker not in text
    assert document["operatorApproval"] == "not-issued"
    assert document["attemptId"] == "not-issued"
    assert document["payloadBodyBytesAccepted"] == 0
    assert document["historicalCandidateMounted"] is False
    assert document["historicalRuntimeReused"] is False
    assert document["hostEvidenceCommitted"] is False
    assert document["archiveDigestVerified"] is False
    assert document["routeClassCount"] == {"git-metadata": 5, "lfs-payload": 3}
    assert VALIDATION == ("corrected-acquisition-preflight-validation",)


def test_validator_accepts_the_canonical_record() -> None:
    assert main([VALIDATION[0]]) == 0


def test_zero_body_preflight_issues_an_unconsumed_attempt(tmp_path: Path) -> None:
    authority = recompute_authority()
    document = _run(tmp_path, _transport(authority))
    text = canonical_dumps(document)
    attempt = derive_attempt_id(str(authority["planDigest"]), _ENTROPY)
    assert document["preflightStatus"] == "passed"
    assert document["currentState"] == "awaiting-operator-approval"
    assert document["attemptId"] == attempt
    assert document["attemptConsumed"] is False
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadBodyBytesAccepted"] == 0
    assert document["rootsCreated"] is False
    assert document["historicalCandidateMounted"] is False
    assert document["historicalRuntimeReused"] is False
    assert document["runtimeRoutes"]["archive"]["byteDigestVerified"] is False
    assert document["runtimeRoutes"]["status"] == "passed"
    assert document["candidateRoutes"]["status"] == "passed"
    files = document["candidateRoutes"]["files"]
    lfs = [row for row in files if row["routeClass"] == "lfs-payload"]
    git = [row for row in files if row["routeClass"] == "git-metadata"]
    assert len(lfs) == 3
    assert len(git) == 5
    assert document["storage"]["sameDevice"] is True
    assert document["storage"]["rootsCreated"] is False
    assert len(document["storage"]["proposedRoots"]) == 4
    assert not (tmp_path / "parent" / "patchpilot-evals-track12g").exists()
    assert _SECRET not in text
    assert "X-Amz-" not in text
    assert "?" not in text
    summary = public_summary(document)
    assert summary["payloadTransferAuthorized"] is False
    assert summary["attemptConsumed"] is False
    assert canonical_dumps(summary).count(_SECRET) == 0


def test_short_free_space_does_not_issue_an_attempt(tmp_path: Path) -> None:
    authority = recompute_authority()
    space = required_free_bytes()
    document = _run(tmp_path, _transport(authority), free_bytes=space["requiredFreeBytes"] - 1)
    assert document["preflightStatus"] == "failed"
    assert document["attemptId"] == "not-issued"
    assert document["currentState"] == "preflight-failed-before-approval"
    assert "free-space" in document["failureCodes"]
    assert document["rootsCreated"] is False


def test_content_length_mismatch_stops_before_approval(tmp_path: Path) -> None:
    authority = recompute_authority()
    document = _run(tmp_path, _transport(authority, length_delta=1))
    assert document["attemptId"] == "not-issued"
    assert "content-length-mismatch" in document["failureCodes"]
    assert document["payloadBodyBytesAccepted"] == 0
    assert not (tmp_path / "parent" / "patchpilot-evals-track12g").exists()


def test_body_byte_stops_before_approval(tmp_path: Path) -> None:
    authority = recompute_authority()
    document = _run(tmp_path, _transport(authority, body=1))
    assert document["attemptId"] == "not-issued"
    assert "payload-body" in document["failureCodes"]
    assert document["payloadBodyBytesAccepted"] == 0


def test_redirect_loop_is_not_followed(tmp_path: Path) -> None:
    calls: list[str] = []

    def transport(url: str) -> HeaderExchange:
        calls.append(url)
        return HeaderExchange(302, {"location": url}, 0)

    document = _run(tmp_path, transport)
    assert document["attemptId"] == "not-issued"
    assert "redirect-loop" in document["failureCodes"]
    assert len(calls) == 10


def test_missing_historical_manifest_does_not_mount(tmp_path: Path) -> None:
    runtime = tmp_path / "runtime"
    model = tmp_path / "model"
    runtime.mkdir()
    model.mkdir()
    observed = assess_historical(runtime, model, recompute_authority())
    assert observed["status"] == "failed"
    assert observed["historicalCandidateMounted"] is False
    assert observed["historicalRuntimeReused"] is False
    assert observed["plannedMounts"] == []
    assert evaluate_mounts([], reuse_runtime=False) == "ok"
    assert (
        evaluate_mounts([{"class": "historical-candidate", "readOnly": True}], reuse_runtime=False)
        == "historical-candidate-mounted"
    )
    assert (
        evaluate_mounts([{"class": "retained-runtime", "readOnly": True}], reuse_runtime=False)
        == "runtime-mounted-without-reuse"
    )


def test_checkpoint_write_is_exclusive(tmp_path: Path) -> None:
    authority = recompute_authority()
    destination = tmp_path / "local" / "checkpoint.json"
    parent = tmp_path / "parent"
    parent.mkdir()
    (tmp_path / "runtime").mkdir()
    (tmp_path / "model").mkdir()
    document = run_host_preflight(
        transport=_transport(authority),
        parent=parent,
        runtime_root=tmp_path / "runtime",
        model_root=tmp_path / "model",
        repository_state=_state,
        entropy=lambda: _ENTROPY,
        free_bytes=10**13,
        filesystem_type="ext4",
        historical_result=_historical(),
        write=True,
        destination=destination,
    )
    assert destination.read_text(encoding="utf-8") == canonical_dumps(document) + "\n"
    assert stat_mode(destination) == 0o600
    with pytest.raises(FileExistsError):
        run_host_preflight(
            transport=_transport(authority),
            parent=parent,
            runtime_root=tmp_path / "runtime",
            model_root=tmp_path / "model",
            repository_state=_state,
            entropy=lambda: _ENTROPY,
            free_bytes=10**13,
            filesystem_type="ext4",
            historical_result=_historical(),
            write=True,
            destination=destination,
        )


def test_module_has_no_host_constants() -> None:
    text = (
        repo_root() / "src/patchpilot_intelligence_evals/corrected_acquisition_preflight.py"
    ).read_text(encoding="utf-8")
    for marker in (
        "huggingface.co",
        "us.aws.cdn.hf.co",
        "rp-c2fe1c88f694fc1e",
        "cd-20b7ceee37a62cba",
        "rt-e791f1518ae46ead",
    ):
        assert marker not in text
    assert text.count('"/var/tmp"') == 1
    assert text.count('"/home/"') == 1
    assert HOST_COMMAND == "corrected-acquisition-host-preflight"


def stat_mode(path: Path) -> int:
    return os.stat(path).st_mode & 0o777
