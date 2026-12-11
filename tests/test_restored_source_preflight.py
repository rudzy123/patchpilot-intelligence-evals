"""Zero-body restored-source preflight, revalidation, and unconsumed attempt."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from patchpilot_intelligence_evals.acquisition_attempt_state import derive_attempt_id
from patchpilot_intelligence_evals.acquisition_plan import (
    runtime_release_page_url,
    runtime_transfer_url,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    HeaderExchange,
    assess_storage,
)
from patchpilot_intelligence_evals.restored_source_preflight import (
    _PREFIX,
    JsonExchange,
    _promotion_proof,
    collect_metadata,
    load_canonical_preflight,
    run_host_preflight,
)
from patchpilot_intelligence_evals.runtime_source_authority import ARCHIVE_BYTES, ARCHIVE_NAME
from patchpilot_intelligence_evals.runtime_tag_target_authority import (
    ASSET_API_URL,
    ASSET_CONTENT_TYPE,
    BROWSER_URL,
    COMMIT_HTML_URL,
    COMMIT_URL,
    PARENT_HTML_URL,
    PARENT_SHA,
    PARENT_URL,
    REF_REQUEST_URL,
    REF_RESPONSE_URL,
    RELEASE_API_URL,
    RELEASE_HTML_URL,
    RELEASE_OBJECT_URL,
    TAG,
    TREE_SHA,
    TREE_URL,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12i_implementation_review import (
    PIN_ARCHIVE,
    PIN_ASSET_ID,
    PIN_BYTES,
    PIN_COMMIT,
    PIN_DIGEST,
    PIN_RELEASE_ID,
)

_PLAN_DIGEST = "a521a1342f7325f51a0547e3b0ff6f93dd779544cf0301be984750ce816dc91e"
_IDENTITY = "b59e1acea23fef632a873ad9bfc5e878830c8da9cc175865acbd6f8504e6835b"
_SECRET = "track12l-test-secret"
_STAMP = "2026-01-01T00:00:00Z"


def _asset(*, browser: str | None = None) -> dict[str, object]:
    return {
        "browser_download_url": BROWSER_URL if browser is None else browser,
        "content_type": ASSET_CONTENT_TYPE,
        "created_at": _STAMP,
        "digest": PIN_DIGEST,
        "id": PIN_ASSET_ID,
        "name": PIN_ARCHIVE,
        "node_id": "asset-node",
        "size": PIN_BYTES,
        "state": "uploaded",
        "updated_at": _STAMP,
        "url": ASSET_API_URL,
    }


def _documents(*, object_sha: str = PIN_COMMIT, browser: str | None = None) -> dict[str, bytes]:
    ref = {
        "node_id": "ref-node",
        "object": {"sha": object_sha, "type": "commit", "url": COMMIT_URL},
        "ref": f"refs/tags/{TAG}",
        "url": REF_RESPONSE_URL,
    }
    person = {"date": _STAMP, "email": "dev@example.com", "name": "Dev"}
    commit = {
        "author": person,
        "committer": person,
        "html_url": COMMIT_HTML_URL,
        "message": "What changed?",
        "node_id": "commit-node",
        "parents": [{"html_url": PARENT_HTML_URL, "sha": PARENT_SHA, "url": PARENT_URL}],
        "sha": PIN_COMMIT,
        "tree": {"sha": TREE_SHA, "url": TREE_URL},
        "url": COMMIT_URL,
        "verification": {"reason": "valid", "verified": True},
    }
    asset = _asset(browser=browser)
    other = {
        "content_type": "text/plain",
        "digest": None,
        "id": PIN_ASSET_ID + 1,
        "name": "other.txt",
        "size": 1,
        "state": "uploaded",
    }
    release = {
        "assets": [asset, other],
        "body": "See the notes?",
        "created_at": _STAMP,
        "draft": False,
        "html_url": RELEASE_HTML_URL,
        "id": PIN_RELEASE_ID,
        "name": "ONNX Runtime v1.31.1",
        "node_id": "release-node",
        "prerelease": False,
        "published_at": _STAMP,
        "tag_name": TAG,
        "target_commitish": "rel-1.31.1",
        "updated_at": _STAMP,
        "url": RELEASE_OBJECT_URL,
    }
    rows = {
        REF_REQUEST_URL: ref,
        COMMIT_URL: commit,
        RELEASE_API_URL: release,
        ASSET_API_URL: asset,
    }
    return {
        url: json.dumps(body, separators=(",", ":")).encode("utf-8") for url, body in rows.items()
    }


def _json_transport(documents: dict[str, bytes]) -> Callable[[str], JsonExchange]:
    def transport(url: str) -> JsonExchange:
        body = documents[url]
        return JsonExchange(200, {"Content-Type": "application/json"}, body)

    return transport


def test_canonical_preflight_excludes_host_evidence() -> None:
    document = load_canonical_preflight()
    assert document["planDigest"] == _PLAN_DIGEST
    assert document["identityDigest"] == _IDENTITY
    assert document["attemptId"] == "not-issued"
    assert document["rootsCreated"] is False
    assert document["binaryBodyBytesAccepted"] == 0
    assert document["hostEvidenceCommitted"] is False
    assert document["requiredFreeBytes"] == 7655573384
    text = canonical_dumps(document)
    assert "actualFreeBytes" not in text
    assert "deviceId" not in text
    assert "?" not in text


def test_revalidation_matches_without_persisting_question_marks() -> None:
    result = collect_metadata(_json_transport(_documents()))
    assert result["status"] == "passed"
    assert result["matches"] is True
    assert result["tagType"] == "lightweight"
    assert result["tagObjectRequests"] == 0
    assert result["redirectsFollowed"] == 0
    assert result["binaryBodyBytesAccepted"] == 0
    assert result["octetStreamAcceptSent"] is False
    assert result["nameCount"] == 1
    assert result["idCount"] == 1
    assert result["immutable"] is False
    assert result["observed"]["commitSha"] == PIN_COMMIT
    assert result["observed"]["officialDigest"] == PIN_DIGEST
    assert result["observed"]["targetCommitishIsTagAuthority"] is False
    text = canonical_dumps(result)
    assert "?" not in text
    assert "What changed" not in text
    assert "See the notes" not in text
    kinds = [row["kind"] for row in result["endpoints"]]
    assert kinds == ["git-ref", "git-tag", "git-commit", "release-by-tag", "exact-asset"]
    assert result["endpoints"][1]["requested"] is False


def test_revalidation_drift_and_signed_browser_url_are_not_persisted() -> None:
    drifted = collect_metadata(_json_transport(_documents(object_sha="0" * 40)))
    assert drifted["status"] == "failed"
    assert drifted["matches"] is False
    assert "revalidation" in drifted["failures"]
    signed = f"{BROWSER_URL}?X-Amz-Signature={_SECRET}"
    hidden = collect_metadata(_json_transport(_documents(browser=signed)))
    assert hidden["status"] == "failed"
    assert "signed-query" in hidden["failures"]
    assert _SECRET not in canonical_dumps(hidden)
    assert "X-Amz-" not in canonical_dumps(hidden)


def test_storage_check_lists_roots_without_creating_them(tmp_path: Path) -> None:
    runtime = tmp_path / "runtime"
    model = tmp_path / "model"
    runtime.mkdir()
    model.mkdir()
    attempt = "ab" * 32
    storage = assess_storage(
        tmp_path,
        repository=repo_root(),
        attempt_id=attempt,
        prefix=_PREFIX,
        historical_roots=(runtime, model),
        free_bytes=10**15,
        filesystem_type="ext4",
    )
    assert storage["status"] == "passed"
    assert storage["rootsCreated"] is False
    assert storage["proposedRootsIssued"] is True
    assert len(storage["proposedRoots"]) == 4
    proof = _promotion_proof(tmp_path, storage["proposedRoots"])
    assert proof["sameDevice"] is True
    assert {row["sourceClass"] for row in proof["pairs"]} == {
        "runtime-staging",
        "candidate-quarantine",
    }
    for row in storage["proposedRoots"]:
        path = Path(str(row["path"]))
        assert path.exists() is False
        assert row["created"] is False
    assert (tmp_path / _PREFIX).exists() is False


def _head_transport() -> Callable[[str], HeaderExchange]:
    root = repo_root()
    evidence = json.loads(
        (root / "candidates/authorization/acquisition-route-evidence.json").read_text(
            encoding="utf-8"
        )
    )
    plan = json.loads(
        (root / "candidates/authorization/smollm3-corrected-acquisition-plan.json").read_text(
            encoding="utf-8"
        )
    )
    allowlist = json.loads(
        (root / "candidates/authorization/acquisition-allowlist.json").read_text(encoding="utf-8")
    )
    sealed = {str(row["path"]): row for row in evidence["files"]}
    routes: dict[tuple[str, str], HeaderExchange] = {}
    for item in plan["files"]:
        row = sealed[str(item["path"])]
        origin = urlsplit(str(item["sourceUrl"]))
        terminal = row["terminal"]
        if row["routeClass"] == "lfs-payload":
            query = f"X-Amz-Signature={_SECRET}"
        else:
            query = f"etag={row['linkedIdentity']['value']}"
        location = f"https://{terminal['host']}{terminal['path']}?{query}"
        routes[(str(origin.hostname), origin.path)] = HeaderExchange(
            int(row["redirectStatus"]),
            {"location": location},
            0,
        )
        routes[(str(terminal["host"]), str(terminal["path"]))] = HeaderExchange(
            200,
            {
                "content-length": str(item["expectedBytes"]),
                "etag": str(row["linkedIdentity"]["value"]),
            },
            0,
        )
    observed = next(
        row for row in allowlist["redirectObservations"] if row["artifact"] == ARCHIVE_NAME
    )
    terminal_host = str(observed["hops"][1]["host"])
    terminal_path = f"/{ARCHIVE_NAME}"
    transfer = urlsplit(runtime_transfer_url())
    release = urlsplit(runtime_release_page_url())
    routes[(str(transfer.hostname), transfer.path)] = HeaderExchange(
        int(observed["hops"][0]["status"]),
        {"location": f"https://{terminal_host}{terminal_path}"},
        0,
    )
    routes[(terminal_host, terminal_path)] = HeaderExchange(
        200,
        {"content-length": str(ARCHIVE_BYTES)},
        0,
    )
    routes[(str(release.hostname), release.path)] = HeaderExchange(200, {}, 0)

    def transport(url: str) -> HeaderExchange:
        parts = urlsplit(url)
        return routes[(str(parts.hostname), parts.path)]

    return transport


def _historical() -> dict[str, Any]:
    digest = "a" * 64
    return {
        "cleanupIncludesHistoricalRoots": False,
        "evidenceManifestDigest": digest,
        "evidenceSealsMatch": True,
        "failureCode": None,
        "historicalCandidateMounted": False,
        "historicalRuntimeReused": False,
        "historicalWriteAuthority": False,
        "mountDecision": "ok",
        "mutationPerformed": False,
        "payloadManifestDigest": digest,
        "payloadUnchanged": True,
        "plannedMounts": [],
        "rootsDistinct": True,
        "sealedPayloadManifestDigest": digest,
        "status": "passed",
    }


def _repository_state() -> dict[str, Any]:
    parent = "b" * 40
    return {
        "authorityCommit": "c" * 40,
        "authorityParent": parent,
        "dependenciesUnchanged": True,
        "failureCode": None,
        "originMain": parent,
        "payloadInGit": False,
        "status": "passed",
    }


def _run(tmp_path: Path, *, documents: dict[str, bytes]) -> dict[str, Any]:
    runtime = tmp_path / "runtime"
    model = tmp_path / "model"
    runtime.mkdir()
    model.mkdir()
    return run_host_preflight(
        json_transport=_json_transport(documents),
        head_transport=_head_transport(),
        parent=tmp_path,
        runtime_root=runtime,
        model_root=model,
        repository_state=_repository_state,
        entropy=lambda: "ab" * 16,
        free_bytes=10**15,
        filesystem_type="ext4",
        historical_result=_historical(),
        write=False,
    )


def test_passing_preflight_issues_one_unconsumed_attempt(tmp_path: Path) -> None:
    document = _run(tmp_path, documents=_documents())
    assert document["preflightStatus"] == "passed", document["failureCodes"]
    assert document["currentState"] == "awaiting-operator-approval"
    assert document["attemptConsumed"] is False
    assert document["rootsCreated"] is False
    assert document["binaryBodyBytesAccepted"] == 0
    assert document["payloadBodyBytesAccepted"] == 0
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["runInvoked"] is False
    expected = derive_attempt_id(_PLAN_DIGEST, "ab" * 16)
    assert document["attemptId"] == expected
    assert document["identityDigest"] == _IDENTITY
    assert document["planDigest"] == _PLAN_DIGEST
    assert document["storage"]["promotion"]["sameDevice"] is True
    assert len(document["storage"]["proposedRoots"]) == 4
    assert (tmp_path / _PREFIX).exists() is False
    text = canonical_dumps(document)
    assert _SECRET not in text
    assert "?" not in text
    assert "X-Amz-" not in text


def test_revalidation_drift_issues_no_attempt(tmp_path: Path) -> None:
    document = _run(tmp_path, documents=_documents(object_sha="0" * 40))
    assert document["preflightStatus"] == "failed"
    assert document["currentState"] == "preflight-failed-before-approval"
    assert document["attemptId"] == "not-issued"
    assert document["rootsCreated"] is False
    assert "revalidation" in document["failureCodes"]
    assert document["storage"]["proposedRoots"] == []
    assert (tmp_path / _PREFIX).exists() is False
