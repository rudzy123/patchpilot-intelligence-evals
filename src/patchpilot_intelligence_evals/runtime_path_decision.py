"""Track 12I runtime-path decision.

Validators read sealed records. They do not contact a network, transfer a
payload, create a root, issue an attempt, load a graph, create a session, or
call Run. Official response bodies were not retained. The sealed digests are
the retrieval observations.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.graph_metadata_review import load_graph_metadata_review
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_compatibility_review import (
    load_runtime_compatibility_review,
)
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_BYTES,
    ARCHIVE_NAME,
    ARCHIVE_SHA256,
    CHECKPOINT_DIGEST,
    TAG,
    load_checkpoint_disposition,
    load_release_metadata,
    load_source_authority,
)
from patchpilot_intelligence_evals.schemas import repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import closed_const_schema
from patchpilot_intelligence_evals.track12h_implementation_review import (
    DISPOSITION_DIGEST,
    METADATA_DIGEST,
    ROUTE_POLICY_DIGEST,
    SOURCE_AUTHORITY_DIGEST,
    load_track12h_implementation_review,
)

LANDSCAPE_SCHEMA = "runtime-landscape"
DECISION_SCHEMA = "runtime-path-decision"
SESSION_ID = "intelligence-track-12i"
REVIEW_STATUS = "pending-principal-architect-review"
DECISION = "wait-for-exact-runtime-restoration"
VERDICT = "WAIT FOR EXACT RUNTIME RESTORATION"
REPLACEMENT_RUNTIME = "v1.32.0"
PRESERVED_RUNTIME = TAG
REVIEW_DIGEST = "eadc58878d7bdbc1580a32d4f7d7088377010bcacc958c3637b7caa18ef502fd"
PIN_COMMIT = "6af1a932e2286d5c58166085d24c68783033edee"
MAXIMUM_RELEASES = 5
VALIDATION = (
    "runtime-landscape-validation",
    "runtime-path-decision-validation",
)
_LANDSCAPE_RECORD = Path("candidates/authorization/smollm3-runtime-landscape.json")
_DECISION_RECORD = Path("candidates/authorization/smollm3-runtime-path-decision.json")
_CRITERIA: tuple[tuple[str, int], ...] = (
    ("time-to-six-run-schema-evidence", 25),
    ("official-artifact-availability", 20),
    ("compatibility-confidence", 20),
    ("reuse-of-smollm3-evidence", 15),
    ("security-boundary-stability", 10),
    ("qualification-cost", 10),
)
WEIGHTS: dict[str, int] = dict(_CRITERIA)
_POINTS: dict[str, dict[str, int]] = {
    "time-to-six-run-schema-evidence": {
        "qualify-different-official-runtime": 11,
        "reopen-discovery": 4,
        "restored-exact-contract": 18,
    },
    "official-artifact-availability": {
        "exact-digest-match-uploaded": 20,
        "no-current-artifact": 2,
        "official-digest-present-uploaded": 16,
    },
    "compatibility-confidence": {
        "newer-policy-only-load-unobserved": 8,
        "no-pairing": 3,
        "same-pin-plausible-load-unobserved": 14,
    },
    "reuse-of-smollm3-evidence": {
        "candidate-and-runtime-contract": 15,
        "candidate-without-runtime-contract": 11,
        "infrastructure-only": 4,
    },
    "security-boundary-stability": {
        "new-runtime-boundary": 4,
        "same-archive-digest": 10,
        "unknown-future-pairing": 2,
    },
    "qualification-cost": {
        "full-discovery": 1,
        "new-runtime-qualification": 4,
        "reseal-existing-contract": 8,
    },
}
_CHECK_KEYS: tuple[str, ...] = (
    "artifactUnidentified",
    "providerOutsideCpu",
    "replacesCandidateWithoutDiscovery",
    "requiresMutableArtifact",
    "requiresUnsupportedCustomOperators",
    "reusesFailedCheckpoint",
    "reusesHistoricalRuntime",
    "skipsGraphInspectionOrNoRun",
    "transfersPayloadDuringSession",
    "unboundedBuildFromSource",
    "usesUnofficialMirror",
)
_CHECK_CODES: dict[str, str] = {
    "artifactUnidentified": "mutable-or-unidentified-artifact",
    "providerOutsideCpu": "execution-provider-outside-cpu",
    "replacesCandidateWithoutDiscovery": "candidate-replacement-without-discovery",
    "requiresMutableArtifact": "mutable-or-unidentified-artifact",
    "requiresUnsupportedCustomOperators": "unsupported-custom-operators",
    "reusesFailedCheckpoint": "failed-checkpoint-reuse",
    "reusesHistoricalRuntime": "historical-runtime-reuse",
    "skipsGraphInspectionOrNoRun": "skipped-graph-inspection-or-no-run-qualification",
    "transfersPayloadDuringSession": "payload-transfer-during-track-12i",
    "unboundedBuildFromSource": "unbounded-build-from-source",
    "usesUnofficialMirror": "unofficial-mirror",
}
PATH_ORDER: tuple[str, ...] = (
    "wait-for-exact-runtime-restoration",
    "qualify-new-runtime-for-smollm3",
    "reopen-candidate-discovery",
)
_VERDICTS: dict[str, str] = {
    "blocked-by-insufficient-evidence": "BLOCKED BY INSUFFICIENT EVIDENCE",
    "pause-intelligence-program": "PAUSE INTELLIGENCE PROGRAM",
    "qualify-new-runtime-for-smollm3": "QUALIFY NEW RUNTIME FOR SMOLLM3",
    "reopen-candidate-discovery": "REOPEN CANDIDATE DISCOVERY",
    "wait-for-exact-runtime-restoration": "WAIT FOR EXACT RUNTIME RESTORATION",
}
TIE_RULE = (
    "Higher total wins. Equal totals break on official-artifact-availability, "
    "then compatibility-confidence, then preserved-exact before new-runtime "
    "before discovery. A mandatory failure removes a path before scoring."
)


class DecisionError(ValueError):
    """A path decision failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def frozen_authority() -> dict[str, Any]:
    """Return the authority fields this Session cannot grant."""
    return {
        "acquisitionAuthorized": False,
        "attemptId": "not-issued",
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "empiricalScreenPassed": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "weightedScore": None,
    }


def digest_of(document: Mapping[str, Any], field: str) -> str:
    """SHA-256 of the canonical document with one digest field removed."""
    body = {key: value for key, value in document.items() if key != field}
    return sha256_text(canonical_dumps(body))


def classify_compatibility(
    *,
    newer_than_pin: bool,
    predecessor: bool,
    load_observed: bool,
    graph_specific: bool,
) -> str:
    """Separate policy, a newer release, and unobserved graph load."""
    if newer_than_pin and predecessor:
        raise DecisionError("classification")
    if load_observed:
        if graph_specific is not True:
            raise DecisionError("load-without-graph")
        return "load-verified"
    if newer_than_pin:
        return "newer-policy-only-load-unobserved"
    if predecessor:
        return "predecessor-not-selected"
    return "same-pin-plausible-load-unobserved"


def mandatory_failure_codes(checks: Mapping[str, bool]) -> list[str]:
    """Return the ordered failure codes for a path. Empty means eligible."""
    if set(checks) != set(_CHECK_KEYS):
        raise DecisionError("checks")
    codes: list[str] = []
    for key in _CHECK_KEYS:
        if checks[key] is not False and checks[key] is not True:
            raise DecisionError("checks")
        code = _CHECK_CODES[key]
        if checks[key] is True and code not in codes:
            codes.append(code)
    return codes


def clear_checks() -> dict[str, bool]:
    """Return the observed checks. None of the three paths trips a failure."""
    return {key: False for key in _CHECK_KEYS}


def score_path(
    decision: str,
    enums: Mapping[str, str],
    checks: Mapping[str, bool],
) -> dict[str, Any]:
    """Score one path. A mandatory failure yields a null score."""
    if set(enums) != set(WEIGHTS):
        raise DecisionError("enum")
    codes = mandatory_failure_codes(checks)
    sealed_checks = {key: checks[key] for key in _CHECK_KEYS}
    sealed_enums = {key: enums[key] for key in WEIGHTS}
    if codes:
        return {
            "checks": sealed_checks,
            "criterionEnums": sealed_enums,
            "criterionScores": None,
            "decision": decision,
            "eligible": False,
            "mandatoryFailures": codes,
            "pathScore": None,
        }
    scores: dict[str, int] = {}
    for criterion, weight in _CRITERIA:
        points = _POINTS[criterion][enums[criterion]]
        if points < 0 or points > weight:
            raise DecisionError("score-range")
        scores[criterion] = points
    return {
        "checks": sealed_checks,
        "criterionEnums": sealed_enums,
        "criterionScores": scores,
        "decision": decision,
        "eligible": True,
        "mandatoryFailures": codes,
        "pathScore": sum(scores[criterion] for criterion, _weight in _CRITERIA),
    }


def path_rank(path: Mapping[str, Any]) -> tuple[int, int, int, int]:
    """Order eligible paths. Higher tuples win."""
    score = path["pathScore"]
    scores = path["criterionScores"]
    if not isinstance(score, int) or not isinstance(scores, dict):
        raise DecisionError("score")
    availability = scores["official-artifact-availability"]
    compatibility = scores["compatibility-confidence"]
    if not isinstance(availability, int) or not isinstance(compatibility, int):
        raise DecisionError("score")
    return (
        score,
        availability,
        compatibility,
        -PATH_ORDER.index(str(path["decision"])),
    )


def choose_path(paths: Sequence[Mapping[str, Any]]) -> str:
    """Select the eligible path. No eligible path blocks the decision."""
    eligible = [path for path in paths if path["eligible"] is True]
    if not eligible:
        return "blocked-by-insufficient-evidence"
    return str(max(eligible, key=path_rank)["decision"])


def require_one_replacement(tags: Sequence[str]) -> str:
    """Path B may name one exact runtime and no second alternative."""
    if len(tags) != 1 or not tags[0]:
        raise DecisionError("runtime-count")
    return tags[0]


def _cpu_asset(
    *,
    asset_id: int,
    name: str,
    size: int,
    digest: str,
    status: str,
    created_at: str,
    updated_at: str,
    browser_url: str,
    api_url: str,
) -> dict[str, Any]:
    return {
        "apiUrl": api_url,
        "architecture": "linux-x64",
        "browserDownloadUrl": browser_url,
        "contentType": "application/x-compressed",
        "createdAt": created_at,
        "digest": digest,
        "digestAlgorithm": "sha256",
        "id": asset_id,
        "name": name,
        "officialDigestStatus": status,
        "packageClass": "cpu-named-archive",
        "size": size,
        "state": "uploaded",
        "transferAuthorized": False,
        "updatedAt": updated_at,
    }


def _gpu_asset(asset_id: int, name: str) -> dict[str, Any]:
    return {"id": asset_id, "name": name, "selected": False}


def _release_rows() -> list[dict[str, Any]]:
    """Return the three exact releases. Bodies of those responses are not stored."""
    pin_digest = f"sha256:{ARCHIVE_SHA256}"
    return [
        {
            "asset": _cpu_asset(
                asset_id=679207935,
                name=ARCHIVE_NAME,
                size=ARCHIVE_BYTES,
                digest=pin_digest,
                status="matches-sealed-archive",
                created_at="2026-10-26T19:24:20Z",
                updated_at="2026-10-26T19:24:21Z",
                browser_url=(
                    "https://github.com/microsoft/onnxruntime/releases/download/"
                    "v1.31.1/onnxruntime-linux-x64-1.31.1.tgz"
                ),
                api_url=(
                    "https://api.github.com/repos/microsoft/onnxruntime/releases/assets/679207935"
                ),
            ),
            "compatibility": _compatibility(
                newer_than_pin=False,
                predecessor=False,
                opset_ir="table-omits-release-floor-opset-7",
                operator_family="patch-preserves-1.31.0-cpu-qmoe-notes",
            ),
            "createdAt": "2026-10-23T12:10:25Z",
            "draft": False,
            "htmlUrl": "https://github.com/microsoft/onnxruntime/releases/tag/v1.31.1",
            "immutable": False,
            "name": "ONNX Runtime v1.31.1",
            "prerelease": False,
            "publishedAt": "2026-10-26T19:29:51Z",
            "releaseApiUrl": (
                "https://api.github.com/repos/microsoft/onnxruntime/releases/tags/v1.31.1"
            ),
            "releaseByTagBytes": 18112,
            "releaseByTagHttpStatus": 200,
            "releaseByTagRetrievedAt": "2026-12-08T10:48:56Z",
            "releaseByTagSha256": (
                "c3f634f3931ecc7fbc1a75eae93321e42908bf767787713d8cbdbff332b39ecd"
            ),
            "releaseId": 424667771,
            "releaseTargetCommitish": "rel-1.31.1",
            "releaseTargetIsCommitSha": False,
            "role": "preserved-contract",
            "tag": PRESERVED_RUNTIME,
            "tagCommitSha": PIN_COMMIT,
            "tagObjectType": "commit",
            "tagRefBytes": 353,
            "tagRefHttpStatus": 200,
            "tagRefRetrievedAt": "2026-12-08T10:51:51Z",
            "tagRefSha256": "30dc3a2935a870df8635b628a7cbdf3f9f06a49b14ebb33c7d701545985a2d87",
            "unselectedGpuAssets": [
                _gpu_asset(679207977, "onnxruntime-linux-x64-gpu_cuda12-1.31.1.tgz"),
                _gpu_asset(679208494, "onnxruntime-linux-x64-gpu_cuda13-1.31.1.tgz"),
            ],
            "updatedAt": "2026-10-26T19:29:51Z",
        },
        {
            "asset": _cpu_asset(
                asset_id=743056229,
                name="onnxruntime-linux-x64-1.32.0.tgz",
                size=13425244,
                digest="sha256:bb169b7e374731730d2ae406fb39de7be4b315f413a9132efe896261c31bb503",
                status="official-digest-present",
                created_at="2026-11-13T09:27:08Z",
                updated_at="2026-11-13T09:27:09Z",
                browser_url=(
                    "https://github.com/microsoft/onnxruntime/releases/download/"
                    "v1.32.0/onnxruntime-linux-x64-1.32.0.tgz"
                ),
                api_url=(
                    "https://api.github.com/repos/microsoft/onnxruntime/releases/assets/743056229"
                ),
            ),
            "compatibility": _compatibility(
                newer_than_pin=True,
                predecessor=False,
                opset_ir="note-states-onnx-1.23.2-opset-28-named-operators-ir-unlisted",
                operator_family="release-note-cpu-qmoe-not-graph-operators",
            ),
            "createdAt": "2026-11-13T06:12:11Z",
            "draft": False,
            "htmlUrl": "https://github.com/microsoft/onnxruntime/releases/tag/v1.32.0",
            "immutable": False,
            "name": "ONNX Runtime v1.32.0",
            "prerelease": False,
            "publishedAt": "2026-11-13T09:36:22Z",
            "releaseApiUrl": (
                "https://api.github.com/repos/microsoft/onnxruntime/releases/tags/v1.32.0"
            ),
            "releaseByTagBytes": 56338,
            "releaseByTagHttpStatus": 200,
            "releaseByTagRetrievedAt": "2026-12-08T10:55:20Z",
            "releaseByTagSha256": (
                "8c8d359698bfb10ada132fb98686d8ecb1ecdccad523589291f32aaba398722e"
            ),
            "releaseId": 443959689,
            "releaseTargetCommitish": "rel-1.32.0",
            "releaseTargetIsCommitSha": False,
            "role": "replacement-candidate",
            "tag": REPLACEMENT_RUNTIME,
            "tagCommitSha": "fab30a46491a40f5e4c968b80e8a59acbbb91b53",
            "tagObjectType": "commit",
            "tagRefBytes": 353,
            "tagRefHttpStatus": 200,
            "tagRefRetrievedAt": "2026-12-08T10:51:51Z",
            "tagRefSha256": "d3d4126dc05c6fc61dd975f66f5e9d303c47cf5fad64ee7eecfbfaee3edd42bd",
            "unselectedGpuAssets": [
                _gpu_asset(743056310, "onnxruntime-linux-x64-gpu_cuda12-1.32.0.tgz"),
                _gpu_asset(743069281, "onnxruntime-linux-x64-gpu_cuda13-1.32.0.tgz"),
            ],
            "updatedAt": "2026-11-13T17:49:35Z",
        },
        {
            "asset": _cpu_asset(
                asset_id=623887596,
                name="onnxruntime-linux-x64-1.31.0.tgz",
                size=11408003,
                digest="sha256:cc5c72baf5ae5c8238a6841f0897227be2d02826b9cf98eaf02fdefaeeb03a57",
                status="official-digest-present",
                created_at="2026-10-09T04:29:03Z",
                updated_at="2026-10-09T04:29:05Z",
                browser_url=(
                    "https://github.com/microsoft/onnxruntime/releases/download/"
                    "v1.31.0/onnxruntime-linux-x64-1.31.0.tgz"
                ),
                api_url=(
                    "https://api.github.com/repos/microsoft/onnxruntime/releases/assets/623887596"
                ),
            ),
            "compatibility": _compatibility(
                newer_than_pin=False,
                predecessor=True,
                opset_ir="table-omits-release-floor-opset-7",
                operator_family="cpu-qmoe-qbit-notes-not-graph-operators",
            ),
            "createdAt": "2026-10-08T21:06:05Z",
            "draft": False,
            "htmlUrl": "https://github.com/microsoft/onnxruntime/releases/tag/v1.31.0",
            "immutable": False,
            "name": "ONNX Runtime v1.31.0",
            "prerelease": False,
            "publishedAt": "2026-10-09T04:51:32Z",
            "releaseApiUrl": (
                "https://api.github.com/repos/microsoft/onnxruntime/releases/tags/v1.31.0"
            ),
            "releaseByTagBytes": 44963,
            "releaseByTagHttpStatus": 200,
            "releaseByTagRetrievedAt": "2026-12-08T10:55:21Z",
            "releaseByTagSha256": (
                "d44b1da83e40ded118077c54598fe7b381c1d0d903b790f2c25de5f3d115916b"
            ),
            "releaseId": 407504198,
            "releaseTargetCommitish": "rel-1.31.0",
            "releaseTargetIsCommitSha": False,
            "role": "predecessor-baseline",
            "tag": "v1.31.0",
            "tagCommitSha": "402979ac1bef89dcd55add41eaa7277c407599eb",
            "tagObjectType": "commit",
            "tagRefBytes": 353,
            "tagRefHttpStatus": 200,
            "tagRefRetrievedAt": "2026-12-08T10:51:52Z",
            "tagRefSha256": "9d0c21b823feca12972f43c1ca9d0bec981043916a6b672b494480f19222318a",
            "unselectedGpuAssets": [
                _gpu_asset(623887975, "onnxruntime-linux-x64-gpu_cuda12-1.31.0.tgz"),
                _gpu_asset(623887024, "onnxruntime-linux-x64-gpu_cuda13-1.31.0.tgz"),
            ],
            "updatedAt": "2026-10-09T04:53:23Z",
        },
    ]


def _compatibility(
    *,
    newer_than_pin: bool,
    predecessor: bool,
    opset_ir: str,
    operator_family: str,
) -> dict[str, Any]:
    classification = classify_compatibility(
        newer_than_pin=newer_than_pin,
        predecessor=predecessor,
        load_observed=False,
        graph_specific=False,
    )
    return {
        "backwardPolicy": "stated-antecedent-unmet",
        "classification": classification,
        "cpuProvider": "default-cpu-named-composition-unobserved",
        "graphSpecific": "unresolved-opset-and-operators",
        "loadProof": "unobserved",
        "newerThanPin": newer_than_pin,
        "opsetIr": opset_ir,
        "operatorFamily": operator_family,
        "predecessor": predecessor,
    }


def _documents() -> list[dict[str, Any]]:
    return [
        {
            "httpStatus": 200,
            "responseBytes": 6729,
            "responseSha256": "12d849554872ff6e6e65a471d8f000c6aff6148c5af12beb06516c0aced88d97",
            "retrievedAt": "2026-12-08T10:48:56Z",
            "role": "github-repository",
            "url": "https://api.github.com/repos/microsoft/onnxruntime",
        },
        {
            "httpStatus": 200,
            "responseBytes": 517837,
            "responseSha256": "072c36029cd7c4680255f88f8b590f88f785ca738f56ea1bad6da8b61cbd488c",
            "retrievedAt": "2026-12-08T10:48:57Z",
            "role": "github-releases-list",
            "url": "https://api.github.com/repos/microsoft/onnxruntime/releases?per_page=20",
        },
        {
            "backwardPolicy": (
                "Newer versions of ONNX Runtime support all models that worked "
                "with prior versions, so updates should not break integrations."
            ),
            "httpStatus": 200,
            "opsetFloor": (
                "All versions of ONNX Runtime support ONNX opsets from ONNX "
                "v1.2.1+ (opset version 7 and higher)."
            ),
            "responseBytes": 45522,
            "responseSha256": "f51ef3def402ee64ed398c4243999e134c03e95975d5067c170d1610d0f90b8a",
            "retrievedAt": "2026-12-08T10:51:52Z",
            "role": "compatibility",
            "tableNewestIr": 10,
            "tableNewestOnnx": "1.16.1",
            "tableNewestOpset": 21,
            "tableNewestRuntime": "1.20",
            "url": "https://onnxruntime.ai/docs/reference/compatibility.html",
        },
        {
            "establishesProvider": False,
            "httpStatus": 404,
            "responseBytes": 9379,
            "responseSha256": "b620507312c5e97566a3c6cfaf99144fefc18a0da7d941401dfa0f5f58fb0368",
            "retrievedAt": "2026-12-08T10:51:53Z",
            "role": "cpu-execution-provider-page",
            "url": "https://onnxruntime.ai/docs/execution-providers/CPU-ExecutionProvider.html",
        },
        {
            "cpuHeading": "Install ONNX Runtime CPU",
            "cpuExecutionProviderStringPresent": False,
            "gpuRequiresCudaAndCudnn": True,
            "httpStatus": 200,
            "responseBytes": 75656,
            "responseSha256": "b596f41f0df38e24a389234ca367882377f7b2a36f30e3606259d415a534fb96",
            "retrievedAt": "2026-12-08T10:51:53Z",
            "role": "install",
            "url": "https://onnxruntime.ai/docs/install/",
        },
        {
            "httpStatus": 200,
            "mutableMainUsedAsAuthority": False,
            "newestPinnedKernelRelease": "1.20",
            "responseBytes": 40212,
            "responseSha256": "7bff71c9fc02680779bd84e82e44b89dbbc8c4f58608b21c6ca2f97b40c41038",
            "retrievedAt": "2026-12-08T10:55:22Z",
            "role": "operator-kernels",
            "trackedReleasesListed": False,
            "url": "https://onnxruntime.ai/docs/reference/operators/OperatorKernels.html",
        },
        {
            "httpStatus": 200,
            "namesCpuExecutionProvider": True,
            "responseBytes": 50168,
            "responseSha256": "5cb672db8ae55e31a670bf195c590f59a65f87932e593377dd82613534243bdc",
            "retrievedAt": "2026-12-08T10:55:22Z",
            "role": "contrib-operators",
            "url": "https://onnxruntime.ai/docs/reference/operators/ContribOperators.html",
        },
        {
            "graphUsesMatMulNBits": "unobserved",
            "httpStatus": 200,
            "matmulNBitsIsQuantizerOutput": True,
            "responseBytes": 67813,
            "responseSha256": "104a6b995ac0a5c33ef399adb79294e8c123ca0099e0be43909a3339ff3ae206",
            "retrievedAt": "2026-12-08T10:55:23Z",
            "role": "quantization",
            "url": "https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html",
        },
        {
            "defaultCpuSentence": True,
            "httpStatus": 200,
            "namesCpuExecutionProvider": True,
            "responseBytes": 48866,
            "responseSha256": "d191570d0442db07d247dcf636826370dad49906d2253cdc39434441bee15fc6",
            "retrievedAt": "2026-12-08T10:55:23Z",
            "role": "execution-providers",
            "url": "https://onnxruntime.ai/docs/execution-providers/",
        },
    ]


def _candidate_evidence() -> dict[str, Any]:
    graph = load_graph_metadata_review()
    runtime = load_runtime_compatibility_review()
    properties = {item["property"]: item["status"] for item in graph["properties"]}
    return {
        "customOperatorIdentified": graph["customOperatorIdentified"],
        "externalDataPath": graph["externalDataPath"],
        "externalDataPathStatus": properties["external-data-path-behavior"],
        "externalDataSiblingPresent": graph["externalDataSiblingPresent"],
        "graphIdentityDigest": graph["identityDigest"],
        "graphLoaded": graph["graphLoaded"],
        "graphPath": graph["graphPath"],
        "opsetStatus": properties["onnx-opset"],
        "pinnedRuntimeVersionVerified": runtime["pinnedRuntimeVersionVerified"],
        "precision": graph["precision"],
        "publisher": graph["publisher"],
        "quantizationOperatorStatus": properties["quantization-operators"],
        "repository": graph["repository"],
        "revision": graph["revision"],
        "runtimeClass": runtime["runtimeClass"],
        "runtimeIdentityDigest": runtime["identityDigest"],
        "runtimeVersionTag": runtime["runtimeVersionTag"],
        "useExternalDataFormat": graph["useExternalDataFormat"],
    }


def _assemble_landscape() -> dict[str, Any]:
    releases = _release_rows()
    return {
        **frozen_authority(),
        "apiVersion": "2026-03-10",
        "boundedRangeRequestPerformed": False,
        "candidateEvidence": _candidate_evidence(),
        "documents": _documents(),
        "graphLoaded": False,
        "historicalRecordsModified": False,
        "maximumReleases": MAXIMUM_RELEASES,
        "modelSessionCreated": False,
        "owner": "microsoft",
        "payloadBytesAccepted": 0,
        "recordKind": "runtime-landscape",
        "releases": releases,
        "releasesAnalyzed": len(releases),
        "repository": "onnxruntime",
        "repositoryId": 156939672,
        "repositoryPrivate": False,
        "responseBodiesRetained": False,
        "reviewStatus": REVIEW_STATUS,
        "runInvoked": False,
        "schemaVersion": "1.0.0",
        "sessionId": SESSION_ID,
    }


def landscape_document() -> dict[str, Any]:
    """Return the sealed landscape without reading its schema file."""
    document = _assemble_landscape()
    document["landscapeDigest"] = digest_of(document, "landscapeDigest")
    _require_landscape(document)
    return document


def landscape_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed landscape."""
    return closed_const_schema(LANDSCAPE_SCHEMA, "SmolLM3 runtime landscape", landscape_document())


def seal_landscape() -> dict[str, Any]:
    """Validate the sealed landscape against its closed schema."""
    document = landscape_document()
    validate(LANDSCAPE_SCHEMA, document)
    return document


def load_landscape(root: Path | None = None) -> dict[str, Any]:
    """Load the committed landscape and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _LANDSCAPE_RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != seal_landscape():
        raise DecisionError("record-drift")
    return loaded


def _path_enums() -> dict[str, dict[str, str]]:
    return {
        "qualify-new-runtime-for-smollm3": {
            "compatibility-confidence": "newer-policy-only-load-unobserved",
            "official-artifact-availability": "official-digest-present-uploaded",
            "qualification-cost": "new-runtime-qualification",
            "reuse-of-smollm3-evidence": "candidate-without-runtime-contract",
            "security-boundary-stability": "new-runtime-boundary",
            "time-to-six-run-schema-evidence": "qualify-different-official-runtime",
        },
        "reopen-candidate-discovery": {
            "compatibility-confidence": "no-pairing",
            "official-artifact-availability": "no-current-artifact",
            "qualification-cost": "full-discovery",
            "reuse-of-smollm3-evidence": "infrastructure-only",
            "security-boundary-stability": "unknown-future-pairing",
            "time-to-six-run-schema-evidence": "reopen-discovery",
        },
        "wait-for-exact-runtime-restoration": {
            "compatibility-confidence": "same-pin-plausible-load-unobserved",
            "official-artifact-availability": "exact-digest-match-uploaded",
            "qualification-cost": "reseal-existing-contract",
            "reuse-of-smollm3-evidence": "candidate-and-runtime-contract",
            "security-boundary-stability": "same-archive-digest",
            "time-to-six-run-schema-evidence": "restored-exact-contract",
        },
    }


def _scored_paths() -> dict[str, dict[str, Any]]:
    enums = _path_enums()
    checks = clear_checks()
    paths = {decision: score_path(decision, enums[decision], checks) for decision in PATH_ORDER}
    paths["wait-for-exact-runtime-restoration"].update(
        {
            "delayRisk": "release-mutable-but-asset-present",
            "furtherWaitingRequired": False,
            "identityStability": "commit-name-size-digest-match",
            "recheckTrigger": "stop-unless-tag-commit-name-size-and-digest-match",
            "restorationObserved": True,
        }
    )
    paths["qualify-new-runtime-for-smollm3"].update(
        {
            "assetAvailableNow": True,
            "compatibilityClassification": "newer-policy-only-load-unobserved",
            "proposedRuntime": require_one_replacement((REPLACEMENT_RUNTIME,)),
            "qualificationScope": "new-contract-graph-inspection-and-no-run-load",
            "securityBoundaryChange": "adapter-soname-and-dependency-closure",
        }
    )
    paths["reopen-candidate-discovery"].update(
        {
            "discardedEvidence": "smollm3-inventory-template-protocol-and-plans",
            "discoveryPerformed": False,
            "discoveryScope": "new-session-no-named-successor-no-download",
            "reusableInfrastructure": "harness-contract-isolation-and-corpus",
            "timeToCandidateEvidence": "discovery-before-any-acquisition",
        }
    )
    return paths


def _baseline() -> dict[str, Any]:
    metadata = load_release_metadata()
    authority = load_source_authority()
    checkpoint = load_checkpoint_disposition()
    review = load_track12h_implementation_review()
    return {
        "checkpointApprovable": checkpoint["approvable"],
        "checkpointDigest": checkpoint["checkpointDigest"],
        "checkpointReusable": checkpoint["reusable"],
        "dispositionDigest": checkpoint["dispositionDigest"],
        "metadataDigest": metadata["metadataDigest"],
        "reviewDigest": review["reviewDigest"],
        "routePolicyDigest": authority["routePolicyDigest"],
        "runtimeSourceAuthoritySealed": authority["runtimeSourceAuthoritySealed"],
        "sourceAuthorityDigest": authority["sourceAuthorityDigest"],
        "track12hRecordRecomputed": review_digest(review) == review["reviewDigest"],
        "verdict": review["verdict"],
    }


def _assemble_decision(landscape: Mapping[str, Any]) -> dict[str, Any]:
    paths = _scored_paths()
    ordered = [paths[decision] for decision in PATH_ORDER]
    decision = choose_path(ordered)
    comparison = {
        "criterionOrder": [criterion for criterion, _weight in _CRITERIA],
        "mandatoryFailureOverride": False,
        "scores": {item["decision"]: item["criterionScores"] for item in ordered},
        "tieRule": TIE_RULE,
        "totals": {item["decision"]: item["pathScore"] for item in ordered},
        "weights": WEIGHTS,
    }
    return {
        **frozen_authority(),
        "acquisitionPlanCreated": False,
        "baseline": _baseline(),
        "boundedRangeRequestPerformed": False,
        "candidateEvidence": landscape["candidateEvidence"],
        "comparison": comparison,
        "comparisonDigest": sha256_text(canonical_dumps(comparison)),
        "decision": decision,
        "furtherWaitingRequired": False,
        "graphLoaded": False,
        "historicalRecordsModified": False,
        "landscapeDigest": landscape["landscapeDigest"],
        "modelSessionCreated": False,
        "mutabilityDisposition": (
            "release-object-is-not-marked-immutable-path-requires-digest-match"
        ),
        "nextSession": {
            "acceptanceCriteria": [
                "release-by-tag-200",
                "tag-commit-6af1a932e2286d5c58166085d24c68783033edee",
                "cpu-archive-name-size-and-digest-match",
                "asset-uploaded-not-draft-not-prerelease",
                "zero-payload-and-no-range-request",
                "track-12h-records-unchanged",
                "failed-checkpoint-remains-non-approvable",
            ],
            "authorityBoundary": ("metadata-confirmation-only-no-plan-no-transfer-no-load-no-run"),
            "deferredUntilSixRunScreen": [
                "replacement-acquisition-plan",
                "operator-approval",
                "attempt-id",
                "payload-transfer",
                "graph-inspection",
                "no-run-load-proof",
                "six-run-response-contract-screen",
                "candidate-selection",
                "calibration",
                "production-use",
            ],
            "mission": (
                "Confirm the restored ONNX Runtime v1.31.1 release identity "
                "and seal source authority without transfer."
            ),
            "operatorCheckpoints": [
                "no-operator-approval-in-the-confirmation",
                "stop-if-any-identity-field-diverges",
                "stop-if-the-cpu-archive-is-absent-or-duplicated",
            ],
            "sessionId": "future-v1311-source-authority-confirmation",
        },
        "payloadBytesAccepted": 0,
        "preservedRuntime": PRESERVED_RUNTIME,
        "rationale": (
            "The 2026-12-08 release-by-tag response for v1.31.1 is HTTP 200. "
            "The git tag points at commit "
            "6af1a932e2286d5c58166085d24c68783033edee. Asset "
            "onnxruntime-linux-x64-1.31.1.tgz is uploaded, 11413655 bytes, "
            "and its official digest matches the sealed archive digest. "
            "Track 12H remains the 404 observation and is not rewritten. "
            "Preserving that exact runtime is the shortest safe path. "
            "v1.32.0 is an exact official alternative, and its newer opset "
            "note is not graph-specific load proof. Reopening discovery "
            "discards the pinned SmolLM3 evidence. The restoration trigger "
            "has fired, so the next session confirms source authority "
            "instead of opening another wait."
        ),
        "recordKind": "runtime-path-decision",
        "replacementRuntimes": [REPLACEMENT_RUNTIME],
        "responseBodiesRetained": False,
        "restorationObserved": True,
        "reviewStatus": REVIEW_STATUS,
        "runInvoked": False,
        "runtimeQualificationAuthorized": False,
        "schemaVersion": "1.0.0",
        "selectedRuntime": "not-selected",
        "sessionId": SESSION_ID,
        "statedCriteria": {
            "acquisitionDeadEndRisk": "route-preflight-can-still-fail-identity-matches",
            "evidenceReuse": "candidate-and-runtime-contract-retained",
            "officialSourceDurability": "asset-digest-matches-release-not-immutable",
            "qualificationEffort": "reseal-then-existing-no-run-sequence",
            "securityBoundaryChange": "none-for-selected-path",
            "shortestSafePathToSixRunScreen": "preserve-v1.31.1",
            "timeToCandidateEvidence": "restored-exact-runtime-is-shortest",
        },
        "paths": paths,
        "verdict": _VERDICTS[decision],
    }


def decision_document() -> dict[str, Any]:
    """Return the sealed decision without reading its schema file."""
    document = _assemble_decision(landscape_document())
    document["decisionDigest"] = digest_of(document, "decisionDigest")
    _require_decision(document)
    return document


def decision_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed decision."""
    return closed_const_schema(
        DECISION_SCHEMA,
        "SmolLM3 runtime path decision",
        decision_document(),
    )


def seal_decision() -> dict[str, Any]:
    """Validate the sealed decision against its closed schema."""
    document = decision_document()
    validate(DECISION_SCHEMA, document)
    return document


def load_decision(root: Path | None = None) -> dict[str, Any]:
    """Load the committed decision and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _DECISION_RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != seal_decision():
        raise DecisionError("record-drift")
    return loaded


def _require_landscape(document: Mapping[str, Any]) -> None:
    releases = document["releases"]
    if not isinstance(releases, list) or len(releases) > MAXIMUM_RELEASES:
        raise DecisionError("release-count")
    if document["releasesAnalyzed"] != len(releases) or len(releases) != 3:
        raise DecisionError("release-count")
    if document["landscapeDigest"] != digest_of(document, "landscapeDigest"):
        raise DecisionError("digest")
    roles = [item["role"] for item in releases]
    if roles != ["preserved-contract", "replacement-candidate", "predecessor-baseline"]:
        raise DecisionError("roles")
    pin = releases[0]
    asset = pin["asset"]
    if pin["tag"] != PRESERVED_RUNTIME or pin["tagCommitSha"] != PIN_COMMIT:
        raise DecisionError("identity")
    if asset["name"] != ARCHIVE_NAME or asset["size"] != ARCHIVE_BYTES:
        raise DecisionError("identity")
    if asset["digest"] != f"sha256:{ARCHIVE_SHA256}":
        raise DecisionError("digest-status")
    if asset["officialDigestStatus"] != "matches-sealed-archive":
        raise DecisionError("digest-status")
    for item in releases[1:]:
        if item["asset"]["officialDigestStatus"] != "official-digest-present":
            raise DecisionError("digest-status")
        if item["asset"]["digest"] == f"sha256:{ARCHIVE_SHA256}":
            raise DecisionError("digest-status")
    for item in releases:
        if item["compatibility"]["loadProof"] != "unobserved":
            raise DecisionError("load-proof")
        if item["compatibility"]["classification"] == "load-verified":
            raise DecisionError("load-proof")
        if item["draft"] is not False or item["prerelease"] is not False:
            raise DecisionError("release-state")
        if item["asset"]["state"] != "uploaded":
            raise DecisionError("asset-state")
    evidence = document["candidateEvidence"]
    if evidence["opsetStatus"] != "unresolved":
        raise DecisionError("graph")
    if evidence["quantizationOperatorStatus"] != "unresolved":
        raise DecisionError("graph")
    if evidence["graphLoaded"] is not False or evidence["runtimeClass"] != (
        "plausible-requires-load-proof"
    ):
        raise DecisionError("graph")
    if evidence["runtimeVersionTag"] != PRESERVED_RUNTIME:
        raise DecisionError("graph")
    if document["payloadBytesAccepted"] != 0 or document["boundedRangeRequestPerformed"] is True:
        raise DecisionError("payload")
    _require_frozen(document)


def _require_decision(document: Mapping[str, Any]) -> None:
    if document["decisionDigest"] != digest_of(document, "decisionDigest"):
        raise DecisionError("digest")
    paths = document["paths"]
    ordered = [paths[decision] for decision in PATH_ORDER]
    if choose_path(ordered) != document["decision"] or document["decision"] != DECISION:
        raise DecisionError("decision")
    if document["verdict"] != VERDICT or document["selectedRuntime"] != "not-selected":
        raise DecisionError("decision")
    if document["replacementRuntimes"] != [REPLACEMENT_RUNTIME]:
        raise DecisionError("runtime-count")
    if document["runtimeQualificationAuthorized"] is not False:
        raise DecisionError("authority")
    waiting = document["furtherWaitingRequired"]
    observed = document["restorationObserved"]
    if waiting is not False or observed is not True:
        raise DecisionError("restoration")
    if any(path["eligible"] is not True or path["mandatoryFailures"] for path in ordered):
        raise DecisionError("mandatory")
    totals = document["comparison"]["totals"]
    if totals["wait-for-exact-runtime-restoration"] != 85:
        raise DecisionError("score")
    if totals["qualify-new-runtime-for-smollm3"] != 54:
        raise DecisionError("score")
    if totals["reopen-candidate-discovery"] != 16:
        raise DecisionError("score")
    if document["comparisonDigest"] != sha256_text(canonical_dumps(document["comparison"])):
        raise DecisionError("digest")
    baseline = document["baseline"]
    if baseline["metadataDigest"] != METADATA_DIGEST:
        raise DecisionError("baseline")
    if baseline["sourceAuthorityDigest"] != SOURCE_AUTHORITY_DIGEST:
        raise DecisionError("baseline")
    if baseline["routePolicyDigest"] != ROUTE_POLICY_DIGEST:
        raise DecisionError("baseline")
    if baseline["dispositionDigest"] != DISPOSITION_DIGEST:
        raise DecisionError("baseline")
    if baseline["checkpointDigest"] != CHECKPOINT_DIGEST:
        raise DecisionError("baseline")
    recomputed = baseline["track12hRecordRecomputed"]
    if baseline["reviewDigest"] != REVIEW_DIGEST or recomputed is not True:
        raise DecisionError("baseline")
    if baseline["runtimeSourceAuthoritySealed"] is not False:
        raise DecisionError("baseline")
    if baseline["checkpointApprovable"] is not False or baseline["checkpointReusable"] is not False:
        raise DecisionError("baseline")
    if baseline["verdict"] != "RUNTIME ASSET OFFICIALLY UNAVAILABLE":
        raise DecisionError("baseline")
    if document["weightedScore"] is not None or document["selectionOutcome"] != "no-selection":
        raise DecisionError("frozen")
    if document["payloadBytesAccepted"] != 0 or document["graphLoaded"] is not False:
        raise DecisionError("payload")
    if document["runInvoked"] is not False or document["modelSessionCreated"] is not False:
        raise DecisionError("payload")
    _require_frozen(document)


def _require_frozen(document: Mapping[str, Any]) -> None:
    expected = frozen_authority()
    for key, value in expected.items():
        if document[key] != value:
            raise DecisionError("frozen")


def register(commands: Any) -> None:
    """Add the Track 12I validators. They do not contact a network or call Run."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: Any) -> dict[str, Any]:
    """Validate one sealed Track 12I record and return its frozen summary."""
    if command == "runtime-landscape-validation":
        document = load_landscape()
        return {
            "landscapeDigest": document["landscapeDigest"],
            "payloadBytesAccepted": document["payloadBytesAccepted"],
            "releasesAnalyzed": document["releasesAnalyzed"],
            "status": "ok",
        }
    if command == "runtime-path-decision-validation":
        document = load_decision()
        return {
            "acquisitionAuthorized": False,
            "attemptId": "not-issued",
            "decision": document["decision"],
            "decisionDigest": document["decisionDigest"],
            "payloadTransferAuthorized": False,
            "productionReady": False,
            "selectedRuntime": document["selectedRuntime"],
            "selectionOutcome": "no-selection",
            "status": "ok",
            "verdict": document["verdict"],
        }
    raise KeyError(command)
