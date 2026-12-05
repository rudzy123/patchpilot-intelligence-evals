"""Track 12E preflight tests. They do not contact a network or create a root."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import pytest

from patchpilot_intelligence_evals.acquisition_preflight import (
    AUTHORITY_COMMIT,
    AUTHORITY_PARENT,
    TRACK12D_REVIEW_DIGEST,
    HeaderExchange,
    Transport,
    assemble_canonical_preflight,
    assess_storage,
    build_canonical_preflight,
    inventory_digest,
    load_canonical_preflight,
    observe_route,
    preflight_schema,
    public_summary,
    require_host_checkpoint,
    run_host_preflight,
)
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.corpus import canonical_dumps
from patchpilot_intelligence_evals.schemas import load_schema
from patchpilot_intelligence_evals.smollm3_acquisition_plan import required_files
from patchpilot_intelligence_evals.track12a_authority import REQUIRED_LOGICAL_BYTES, REVISION
from patchpilot_intelligence_evals.track12d_implementation_review import (
    CHECKPOINT_DIGEST,
    PLAN_DIGEST,
    PROTOCOL_DIGEST,
)


def _authority() -> dict[str, Any]:
    return {
        "authorityCommit": AUTHORITY_COMMIT,
        "authorityParent": AUTHORITY_PARENT,
        "dependenciesUnchanged": True,
        "inventoryDigest": inventory_digest(),
        "inventoryFileCount": 8,
        "logicalBytes": REQUIRED_LOGICAL_BYTES,
        "originMain": AUTHORITY_PARENT,
        "payloadInGit": False,
        "planDigest": PLAN_DIGEST,
        "protocolDigest": PROTOCOL_DIGEST,
        "reviewDigest": TRACK12D_REVIEW_DIGEST,
        "status": "passed",
    }


def _runtime() -> dict[str, Any]:
    return {
        "candidateAttemptId": "cd-20b7ceee37a62cba",
        "closureDigest": "a" * 64,
        "closureMatched": True,
        "failureCode": None,
        "provider": "CPUExecutionProvider",
        "providerPluginInClosure": False,
        "providerSessionObserved": False,
        "runInvoked": False,
        "runtimeAttemptId": "rp-c2fe1c88f694fc1e",
        "runtimeVersion": "v1.31.1",
        "sessionCreated": False,
        "status": "passed",
    }


def _historical(*, read_only: bool = True) -> dict[str, Any]:
    return {
        "cleanupAuthorized": False,
        "directoryWriteEntries": 0 if read_only else 2,
        "failureCode": None if read_only else "historical-root-writable",
        "metadataWriteEntries": 0 if read_only else 1,
        "mutationPerformed": False,
        "outsideCleanup": True,
        "payloadWriteEntries": 0,
        "readOnly": read_only,
        "status": "passed" if read_only else "failed",
    }


def _transport(host: str, *, body: int = 0, length_delta: int = 0) -> Transport:
    def transport(url: str) -> HeaderExchange:
        parts = urlsplit(url)
        if parts.query:
            length = int(parse_qs(parts.query)["n"][0]) + length_delta
            return HeaderExchange(
                200,
                {"accept-ranges": "bytes", "content-length": str(length)},
                body,
            )
        relative = parts.path.split(f"/resolve/{REVISION}/", 1)[1]
        expected = next(
            int(item["expectedBytes"]) for item in required_files() if item["path"] == relative
        )
        location = f"https://{host}/object?X-Amz-Signature=secret&n={expected}"
        return HeaderExchange(
            302,
            {"accept-ranges": "bytes", "content-length": "4", "location": location},
            0,
        )

    return transport


def _run(tmp_path: Path, transport: Transport) -> dict[str, Any]:
    parent = tmp_path / "parent"
    parent.mkdir()
    with patch(
        "patchpilot_intelligence_evals.acquisition_preflight.available_bytes",
        return_value=8_000_000_000,
    ):
        document = run_host_preflight(
            transport=transport,
            parent=parent,
            authority=_authority,
            runtime_observer=_runtime,
            historical_observer=_historical,
            repository=tmp_path / "repo",
            entropy=lambda: "c" * 64,
            write=False,
        )
    assert not (parent / "patchpilot-evals-track12e").exists()
    return document


def test_canonical_record_keeps_host_evidence_out() -> None:
    document = load_canonical_preflight()
    assert document == build_canonical_preflight()
    assert document == assemble_canonical_preflight()
    assert document["planDigest"] == PLAN_DIGEST
    assert document["track12dCheckpointDigest"] == CHECKPOINT_DIGEST
    assert document["reviewDigest"] == TRACK12D_REVIEW_DIGEST
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadBytesTransferred"] == 0
    assert document["payloadBodyBytesAccepted"] == 0
    assert document["attemptId"] == "not-issued"
    assert document["hostEvidenceCommitted"] is False
    assert document["externalRootCreated"] is False
    assert document["runInvoked"] is False
    assert load_schema("acquisition-preflight") == preflight_schema()
    assert main(["track12e-acquisition-preflight-validation"]) == 0
    assert "/var/" not in canonical_dumps(document)
    assert "?" not in canonical_dumps(document)


def test_cdn_route_is_header_only_and_creates_no_root(tmp_path: Path) -> None:
    document = _run(tmp_path, _transport("us.aws.cdn.hf.co"))
    assert document["preflightStatus"] == "passed"
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadBodyBytesAccepted"] == 0
    assert document["payloadBytesTransferred"] == 0
    assert document["attemptConsumed"] is False
    assert document["externalRootCreated"] is False
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["rootsCreated"] is False
    assert document["attemptId"] != "not-issued"
    text = canonical_dumps(document)
    assert "X-Amz" not in text
    assert "secret" not in text
    assert "?" not in text
    assert "c" * 64 not in text
    require_host_checkpoint(document)
    summary = public_summary(document)
    assert summary["status"] == "ok"
    assert summary["deliveryHosts"] == ["us.aws.cdn.hf.co"]
    assert "path" not in summary


def test_same_host_redirect_rejects_the_route_and_issues_no_attempt(tmp_path: Path) -> None:
    document = _run(tmp_path, _transport("huggingface.co"))
    assert document["preflightStatus"] == "failed"
    assert document["attemptId"] == "not-issued"
    assert document["route"]["contentLengthsMatch"] is True
    assert document["route"]["bodyBytesAccepted"] == 0
    assert "delivery-host" in document["failureCodes"]
    assert "X-Amz" not in canonical_dumps(document)
    assert public_summary(document)["status"] == "failed"


def test_content_length_mismatch_fails_before_an_attempt(tmp_path: Path) -> None:
    document = _run(tmp_path, _transport("us.aws.cdn.hf.co", length_delta=1))
    assert document["preflightStatus"] == "failed"
    assert document["route"]["contentLengthsMatch"] is False
    assert document["attemptId"] == "not-issued"
    assert "size-mismatch" in document["failureCodes"]


def test_body_bytes_are_rejected(tmp_path: Path) -> None:
    document = _run(tmp_path, _transport("us.aws.cdn.hf.co", body=1))
    assert document["preflightStatus"] == "failed"
    assert document["attemptId"] == "not-issued"
    assert document["payloadBodyBytesAccepted"] == 0
    assert "payload-body" in document["failureCodes"]


def test_second_redirect_is_rejected() -> None:
    def transport(url: str) -> HeaderExchange:
        if urlsplit(url).query:
            return HeaderExchange(302, {"location": "https://us.aws.cdn.hf.co/again"}, 0)
        return HeaderExchange(
            302,
            {"location": "https://us.aws.cdn.hf.co/object?X-Amz-Signature=secret&n=1"},
            0,
        )

    route = observe_route(transport)
    assert route["status"] == "failed"
    assert route["bodyBytesAccepted"] == 0
    assert "redirect-limit" in route["failures"]
    assert "X-Amz" not in canonical_dumps(route)


def test_symlink_parent_is_rejected(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "link"
    link.symlink_to(real, target_is_directory=True)
    storage = assess_storage(link, repository=tmp_path / "repo", attempt_id=None)
    assert storage["status"] == "failed"
    assert storage["failureCode"] == "storage"
    assert storage["rootsCreated"] is False


def test_short_free_space_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    parent = tmp_path / "parent"
    parent.mkdir()

    def short(_path: Path) -> int:
        return 1

    monkeypatch.setattr(
        "patchpilot_intelligence_evals.acquisition_preflight.available_bytes",
        short,
    )
    storage = assess_storage(parent, repository=tmp_path / "repo", attempt_id=None)
    assert storage["freeSpaceStatus"] == "below-floor"
    assert storage["status"] == "failed"
    assert storage["rootsCreated"] is False
    assert not (parent / "patchpilot-evals-track12e").exists()


def test_historical_write_bit_blocks_the_attempt(tmp_path: Path) -> None:
    parent = tmp_path / "parent"
    parent.mkdir()

    def historical() -> dict[str, Any]:
        return _historical(read_only=False)

    with patch(
        "patchpilot_intelligence_evals.acquisition_preflight.available_bytes",
        return_value=8_000_000_000,
    ):
        document = run_host_preflight(
            transport=_transport("us.aws.cdn.hf.co"),
            parent=parent,
            authority=_authority,
            runtime_observer=_runtime,
            historical_observer=historical,
            repository=tmp_path / "repo",
            entropy=lambda: "b" * 64,
            write=False,
        )
    assert document["preflightStatus"] == "failed"
    assert document["attemptId"] == "not-issued"
    assert "historical-root-writable" in document["failureCodes"]
    assert document["historical"]["mutationPerformed"] is False
