"""Closed SmolLM3 acquisition plan tests. They do not transfer a payload."""

from __future__ import annotations

import json
import os
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.schemas import load_schema
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    DELIVERY_HOST,
    INITIAL_HOST,
    PLAN_STATUS,
    SCHEMA_NAME,
    PlanError,
    accept_content_length,
    assemble_plan,
    authorize_redirect,
    build_smollm3_acquisition_plan,
    canonical_source_url,
    create_external_root,
    creation_flags,
    delete_historical_artifact,
    judge_free_space,
    load_smollm3_acquisition_plan,
    plan_schema,
    redact_transient_url,
    reject_sensitive,
    require_canonical_url,
    required_files,
    serial_gate,
    transfer_payload,
)
from patchpilot_intelligence_evals.track12a_authority import REQUIRED_LOGICAL_BYTES
from patchpilot_intelligence_evals.track12d_review_cli import VALIDATION

_PLAN_DIGEST = "908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0"
_UPSTREAM = {
    "onnx/model_q4.onnx": "bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d",
    "onnx/model_q4.onnx_data": "0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488",
    "tokenizer.json": "900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2",
}
_TEMPLATE = "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec"


def test_inventory_is_exact_and_reproducible() -> None:
    document = load_smollm3_acquisition_plan()
    files = document["files"]
    assert document == build_smollm3_acquisition_plan()
    assert document["planDigest"] == _PLAN_DIGEST
    assert document["planDigest"] == assemble_plan()["planDigest"]
    assert len(files) == 8
    assert sum(item["expectedBytes"] for item in files) == REQUIRED_LOGICAL_BYTES
    assert document["requiredLogicalBytes"] == 2_854_440_223
    assert document["planStatus"] == PLAN_STATUS
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["payloadBytesTransferred"] == 0
    assert document["externalRootCreated"] is False
    for item in files:
        assert item["upstreamSha256"] == _UPSTREAM.get(item["path"])
        assert item["localSha256Required"] is True
        assert item["sourceUrl"] == canonical_source_url(item["path"])
        require_canonical_url(item["sourceUrl"], item["path"])
        assert urlsplit(item["sourceUrl"]).path.endswith(item["path"])
        assert document["candidateIdentity"]["revision"] in item["sourceUrl"]
    template = next(item for item in files if item["path"] == "chat_template.jinja")
    assert template["expectedLocalSha256"] == _TEMPLATE
    assert load_schema(SCHEMA_NAME) == plan_schema()


def test_digest_is_sensitive_and_excludes_entropy() -> None:
    document = assemble_plan()
    mutated = json.loads(canonical_dumps(document))
    mutated["files"][0]["expectedBytes"] = 1
    body = {key: value for key, value in mutated.items() if key != "planDigest"}
    assert sha256_text(canonical_dumps(body)) != document["planDigest"]
    mutated["files"][0]["expectedBytes"] = document["files"][0]["expectedBytes"]
    body = {key: value for key, value in mutated.items() if key != "planDigest"}
    assert sha256_text(canonical_dumps(body)) == document["planDigest"]
    with pytest.raises(PlanError) as caught:
        reject_sensitive({"hostPath": "/home/operator/cache"})
    assert caught.value.code == "identity"


def test_urls_redirects_and_signed_queries_fail_closed() -> None:
    graph = "onnx/model_q4.onnx"
    canonical = canonical_source_url(graph)
    with pytest.raises(PlanError) as scheme:
        require_canonical_url(canonical.replace("https://", "http://"), graph)
    assert scheme.value.code == "scheme"
    signed = f"https://{DELIVERY_HOST}/objects/model?X-Amz-Signature=abc"
    redacted = redact_transient_url(signed)
    assert "?" not in redacted
    assert urlsplit(redacted).hostname == DELIVERY_HOST
    with pytest.raises(PlanError):
        reject_sensitive({"url": signed})
    durable = authorize_redirect(canonical, signed, 1)
    assert "?" not in durable
    with pytest.raises(PlanError) as limited:
        authorize_redirect(canonical, signed, 2)
    assert limited.value.code == "redirect-limit"
    with pytest.raises(PlanError) as loop:
        authorize_redirect(canonical, canonical, 1)
    assert loop.value.code == "redirect-loop"
    with pytest.raises(PlanError) as unexpected:
        authorize_redirect(canonical, "https://example.test/model", 1)
    assert unexpected.value.code == "unexpected-host"
    mutable = canonical.replace(
        "583cadea149c60c0a737786f61ace5775e165d99",
        "main",
    )
    with pytest.raises(PlanError) as revision:
        require_canonical_url(mutable, graph)
    assert revision.value.code == "mutable-revision"
    credentialed = canonical.replace("https://", "https://user:secret@", 1)
    with pytest.raises(PlanError) as secret:
        require_canonical_url(credentialed, graph)
    assert secret.value.code == "url"


def test_timeouts_limits_and_free_space_use_committed_bounds() -> None:
    document = assemble_plan()
    transfer = document["transferPolicy"]
    assert transfer["connectTimeoutSeconds"] == 30
    assert transfer["headerTimeoutSeconds"] == 120
    assert transfer["idleTimeoutSeconds"] == 120
    assert transfer["wholeTransferTimeoutSeconds"] == 2700
    assert transfer["automaticRetries"] == 0
    assert transfer["track8aAutomaticRetryAdopted"] is False
    assert transfer["resume"] == "prohibited"
    assert transfer["overwrite"] == "prohibited"
    assert transfer["aggregateHardMaximumBytes"] == REQUIRED_LOGICAL_BYTES
    assert document["networkPolicy"]["maxRedirects"] == 1
    assert document["networkPolicy"]["allowedInitialHost"] == INITIAL_HOST
    assert document["storagePolicy"]["freeSpaceFloorBytes"] == 7_614_409_548
    assert document["storagePolicy"]["quarantinePeakBytes"] == 2_855_656_735
    assert document["storagePolicy"]["copyFallback"] == "prohibited"
    floor = int(document["storagePolicy"]["freeSpaceFloorBytes"])
    assert judge_free_space(None, floor=floor) == "pending"
    assert judge_free_space(floor - 1, floor=floor) == "below-floor"
    assert judge_free_space(floor, floor=floor) == "meets-floor"
    accept_content_length(None, 300_023)
    accept_content_length("300023", 300_023)
    with pytest.raises(PlanError) as mismatch:
        accept_content_length("1", 300_023)
    assert mismatch.value.code == "size-mismatch"
    gate = serial_gate()
    gate.start()
    with pytest.raises(PlanError) as serial:
        gate.start()
    assert serial.value.code == "serial"
    flags = creation_flags()
    assert flags & os.O_EXCL
    assert flags & os.O_NOFOLLOW
    with pytest.raises(PlanError) as transfer:
        transfer_payload(canonical_source_url("config.json"))
    assert transfer.value.code == "transfer-not-authorized"
    with pytest.raises(PlanError) as root:
        create_external_root(Path("/tmp/patchpilot-not-created"))
    assert root.value.code == "root-not-authorized"
    with pytest.raises(PlanError) as historical:
        delete_historical_artifact(Path("/tmp/patchpilot-retained"))
    assert historical.value.code == "historical-deletion-prohibited"


def test_validator_reports_the_sealed_plan() -> None:
    assert VALIDATION[0] == "smollm3-acquisition-plan-validation"
    assert main(["smollm3-acquisition-plan-validation"]) == 0
    assert len(required_files()) == 8
