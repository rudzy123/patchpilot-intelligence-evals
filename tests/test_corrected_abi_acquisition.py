"""Corrected-ABI plan, zero-body preflight, and one unconsumed attempt."""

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
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.corpus import canonical_dumps
from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    CONTRACT_DIGEST,
    DISPOSITION,
    PLAN_SCHEMA,
    RESTORED_PLAN_DIGEST,
    SOURCE_AUTHORITY_DIGEST,
    load_plan,
    plan_schema,
)
from patchpilot_intelligence_evals.corrected_abi_preflight import (
    _PREFIX,
    HOST_COMMAND,
    SCHEMA_NAME,
    CorrectedAbiError,
    load_canonical_preflight,
    observe_isolation,
    preflight_schema,
    run_host_preflight,
)
from patchpilot_intelligence_evals.corrected_abi_preflight import (
    _promotion_proof as promotion_proof,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import HeaderExchange
from patchpilot_intelligence_evals.cpu_provider_abi import CONSUMED_ATTEMPT_ID
from patchpilot_intelligence_evals.restored_source_preflight import JsonExchange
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
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12i_implementation_review import (
    PIN_ARCHIVE,
    PIN_ASSET_ID,
    PIN_BYTES,
    PIN_COMMIT,
    PIN_DIGEST,
    PIN_RELEASE_ID,
)

_PLAN_DIGEST = "bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1"
_IDENTITY = "e28fad238542ab0204b7faac0db44b64235f5a492170f4cd7662d90c95886500"
_INVENTORY = "b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f"
_PROTOCOL = "0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd"
_SECRET = "track12n-test-secret"
_STAMP = "2026-01-01T00:00:00Z"
_MODULES = (
    "src/patchpilot_intelligence_evals/corrected_abi_acquisition.py",
    "src/patchpilot_intelligence_evals/corrected_abi_preflight.py",
)
_HOST_MARKERS = (
    "/var/tmp",
    "/home/",
    "huggingface.co",
    "github.com",
    "us.aws.cdn.hf.co",
    "release-assets.githubusercontent.com",
)


def test_plan_binds_corrected_abi_and_excludes_host_evidence() -> None:
    plan = load_plan()
    abi = plan["cpuProviderAbi"]
    runtime = plan["runtimeSource"]
    assert plan["planDigest"] == _PLAN_DIGEST
    assert plan["disposition"] == DISPOSITION
    assert plan["recordKind"] == PLAN_SCHEMA
    assert plan["sessionId"] == "intelligence-track-12n"
    assert plan["planStatus"] == "awaiting-operator-approval"
    assert abi["contractDigest"] == CONTRACT_DIGEST
    assert abi["mechanism"] == "global-c-export"
    assert abi["versionedSymbol"] == ("OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1")
    assert abi["signature"] == "OrtStatus* (OrtSessionOptions*, int)"
    assert abi["useArena"] == 1
    assert abi["cpuTableMemberPresent"] is False
    assert abi["dynamicVerificationPerformed"] is False
    assert abi["provider"] == "CPUExecutionProvider"
    assert plan["providerBindingDynamicallyVerified"] is False
    assert runtime["sourceAuthorityDigest"] == SOURCE_AUTHORITY_DIGEST
    assert runtime["commit"] == "6af1a932e2286d5c58166085d24c68783033edee"
    assert plan["inventoryDigest"] == _INVENTORY
    assert plan["protocol"]["protocolDigest"] == _PROTOCOL
    assert plan["operatorApproval"] == "not-issued"
    assert plan["attemptId"] == "not-issued"
    assert plan["payloadTransferAuthorized"] is False
    assert plan["acquisitionAuthorized"] is False
    assert plan["rootsCreated"] is False
    assert plan["runInvoked"] is False
    assert plan["candidateExecuted"] is False
    assert plan["empiricalScreenPassed"] is False
    assert plan["weightedScore"] is None
    assert plan["selectionOutcome"] == "no-selection"
    assert plan["productionReady"] is False
    historical = plan["historicalPlans"]["track12l"]
    assert historical["attemptId"] == CONSUMED_ATTEMPT_ID
    assert historical["attemptReusable"] is False
    assert historical["planDigest"] == RESTORED_PLAN_DIGEST
    assert historical["recordModified"] is False
    assert plan["historicalPlans"]["track12m"]["newAcquisitionPlanCreated"] is False
    assert plan["loadProofPolicy"]["run"] == "mechanically-prohibited"
    assert plan["loadProofPolicy"]["ortApiCpuMemberRequired"] is False
    assert plan["loadProofPolicy"]["seccompClaimed"] is False
    assert load_schema(PLAN_SCHEMA) == plan_schema()
    text = (repo_root() / "candidates/authorization" / f"{PLAN_SCHEMA}.json").read_text(
        encoding="utf-8"
    )
    assert "actualFreeBytes" not in text
    assert "Signature=" not in text
    assert "?" not in text


def test_plan_modules_have_no_host_constants() -> None:
    root = repo_root()
    for relative in _MODULES:
        text = (root / relative).read_text(encoding="utf-8")
        for marker in _HOST_MARKERS:
            assert marker not in text


def test_canonical_preflight_excludes_host_evidence() -> None:
    document = load_canonical_preflight()
    assert document["planDigest"] == _PLAN_DIGEST
    assert document["identityDigest"] == _IDENTITY
    assert document["abiContractDigest"] == CONTRACT_DIGEST
    assert document["attemptId"] == "not-issued"
    assert document["consumedAttemptReusable"] is False
    assert document["requiredFreeBytes"] == 7_655_573_384
    assert document["rootsCreated"] is False
    assert document["sandboxLaunched"] is False
    assert document["seccompClaimed"] is False
    assert document["hostEvidenceCommitted"] is False
    assert load_schema(SCHEMA_NAME) == preflight_schema()
    text = canonical_dumps(document)
    assert "actualFreeBytes" not in text
    assert "deviceId" not in text
    assert "?" not in text


def test_isolation_observation_does_not_launch_a_sandbox() -> None:
    plan = load_plan()
    observed = observe_isolation(plan["loadProofPolicy"])
    assert observed["sandboxLaunched"] is False
    assert observed["seccompClaimed"] is False
    assert observed["runMechanicallyProhibited"] is True
    assert observed["gpuProviderAuthorized"] is False
    assert observed["providerPluginsAuthorized"] is False
    assert observed["provider"] == "CPUExecutionProvider"
    assert "seccomp" not in canonical_dumps(observed).replace("seccompClaimed", "")


def test_passing_preflight_issues_one_unconsumed_attempt(tmp_path: Path) -> None:
    document = _run(tmp_path, documents=_documents())
    assert document["preflightStatus"] == "passed", document["failureCodes"]
    assert document["currentState"] == "awaiting-operator-approval"
    assert document["attemptConsumed"] is False
    assert document["rootsCreated"] is False
    assert document["binaryBodyBytesAccepted"] == 0
    assert document["operatorApproval"] == "not-issued"
    assert document["runInvoked"] is False
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    expected = derive_attempt_id(_PLAN_DIGEST, "ab" * 16)
    assert document["attemptId"] == expected
    assert document["attemptId"] != CONSUMED_ATTEMPT_ID
    assert document["planDigest"] == _PLAN_DIGEST
    assert document["identityDigest"] == _IDENTITY
    assert document["abiContractDigest"] == CONTRACT_DIGEST
    assert document["storage"]["promotion"]["sameDevice"] is True
    assert len(document["storage"]["proposedRoots"]) == 4
    assert (tmp_path / _PREFIX).exists() is False
    for row in document["storage"]["proposedRoots"]:
        assert _PREFIX in str(row["path"])
        assert "patchpilot-evals-track12l" not in str(row["path"])
        assert Path(str(row["path"])).exists() is False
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


def test_wrong_prefix_is_rejected(tmp_path: Path) -> None:
    runtime = tmp_path / "runtime"
    model = tmp_path / "model"
    runtime.mkdir()
    model.mkdir()
    try:
        run_host_preflight(
            json_transport=_json_transport(_documents()),
            head_transport=_head_transport(),
            parent=tmp_path,
            runtime_root=runtime,
            model_root=model,
            prefix="patchpilot-evals-track12l",
            write=False,
        )
    except CorrectedAbiError as exc:
        assert exc.code == "storage"
    else:
        raise AssertionError("storage")


def test_storage_roots_are_absent(tmp_path: Path) -> None:
    document = _run(tmp_path, documents=_documents())
    proof = promotion_proof(tmp_path, document["storage"]["proposedRoots"])
    assert proof["sameDevice"] is True
    assert {row["sourceClass"] for row in proof["pairs"]} == {
        "runtime-staging",
        "candidate-quarantine",
    }


def test_plan_validator_stays_closed() -> None:
    from contextlib import redirect_stdout
    from io import StringIO

    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["corrected-abi-acquisition-plan-validation"])
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["status"] == "ok"
    assert summary["planDigest"] == _PLAN_DIGEST
    assert summary["abiContractDigest"] == CONTRACT_DIGEST
    assert summary["operatorApproval"] == "not-issued"
    assert summary["payloadTransferAuthorized"] is False
    assert summary["attemptId"] == "not-issued"
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["corrected-abi-preflight-validation"])
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["status"] == "ok"
    assert summary["identityDigest"] == _IDENTITY
    assert summary["hostEvidenceCommitted"] is False
    assert HOST_COMMAND == "corrected-abi-host-preflight"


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


def _isolation() -> dict[str, Any]:
    return {
        "gpuProviderAuthorized": False,
        "providerPluginsAuthorized": False,
        "sandboxLaunched": False,
        "seccompClaimed": False,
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
        isolation=_isolation(),
        write=False,
    )
