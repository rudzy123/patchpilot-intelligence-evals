"""Principal Architect acceptance of the Track 12I runtime-path decision.

The review reads sealed records. It does not contact a network, transfer a
payload, create a root, issue an attempt, acquire a runtime, load a graph,
create a session, or call Run. Criterion scores are copied from the sealed
comparison record.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_path_decision import load_decision, load_landscape
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)
from patchpilot_intelligence_evals.track12h_implementation_review import (
    load_track12h_implementation_review,
)

SCHEMA_NAME = "track12i-implementation-review"
_RECORD = Path("candidates/authorization/track12i-implementation-review.json")
REVIEW_DATE = "2026-12-08"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
EVIDENCE_REVIEW_STATUS = "pending-principal-architect-review"
SESSION_ID = "intelligence-track-12i"
DECISION = "wait-for-exact-runtime-restoration"
VERDICT = "WAIT FOR EXACT RUNTIME RESTORATION"
NEXT_SESSION = "future-v1311-source-authority-confirmation"
PRESERVED_RUNTIME = "v1.31.1"
REPLACEMENT_RUNTIME = "v1.32.0"
PREDECESSOR_RUNTIME = "v1.31.0"
PIN_COMMIT = "6af1a932e2286d5c58166085d24c68783033edee"
PIN_RELEASE_ID = 424667771
PIN_ASSET_ID = 679207935
PIN_ARCHIVE = "onnxruntime-linux-x64-1.31.1.tgz"
PIN_BYTES = 11_413_655
PIN_DIGEST = "sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9"
REPLACEMENT_COMMIT = "fab30a46491a40f5e4c968b80e8a59acbbb91b53"
REPLACEMENT_RELEASE_ID = 443959689
REPLACEMENT_ASSET_ID = 743056229
REPLACEMENT_ARCHIVE = "onnxruntime-linux-x64-1.32.0.tgz"
REPLACEMENT_BYTES = 13_425_244
REPLACEMENT_DIGEST = "sha256:bb169b7e374731730d2ae406fb39de7be4b315f413a9132efe896261c31bb503"
PREDECESSOR_COMMIT = "402979ac1bef89dcd55add41eaa7277c407599eb"
PREDECESSOR_RELEASE_ID = 407504198
PREDECESSOR_ASSET_ID = 623887596
PREDECESSOR_ARCHIVE = "onnxruntime-linux-x64-1.31.0.tgz"
PREDECESSOR_BYTES = 11_408_003
LANDSCAPE_DIGEST = "41275af2e2cb334ede33371841f63385ebb4dd8ecde04c62d652b2d7eb9700b1"
COMPARISON_DIGEST = "dbba30fd7ab81d8651cbfb9f4f364677f90be9d25b92f23718b209dcb758a01e"
DECISION_DIGEST = "82e6997a287ff181c39fe08bc2dfbadc5f4c01b7d4b8065c823cb94af9e75090"
METADATA_DIGEST = "12410631c3db72f26c393ca55ee9efab58c182d5deec54c45e472293982dcf39"
ROUTE_POLICY_DIGEST = "643c0f3e9f6ee3a01c9f0b5bd02bca0827d8698ac1dc06a5f506f236b5630f75"
SOURCE_AUTHORITY_DIGEST = "18b83182066ab756c428043960c6eeaadc37339cfd0a7932d9fde154a11347ca"
DISPOSITION_DIGEST = "ba4124e07cd85b40614508117bb860c39ac8e29f43cca6c78deb90e7e911413b"
TRACK12H_REVIEW_DIGEST = "eadc58878d7bdbc1580a32d4f7d7088377010bcacc958c3637b7caa18ef502fd"
HISTORICAL_VERDICT = "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
TIE_RULE = (
    "Higher total wins. Equal totals break on official-artifact-availability, "
    "then compatibility-confidence, then preserved-exact before new-runtime "
    "before discovery. A mandatory failure removes a path before scoring."
)
_PATHS: tuple[str, ...] = (
    "wait-for-exact-runtime-restoration",
    "qualify-new-runtime-for-smollm3",
    "reopen-candidate-discovery",
)
_CRITERION_ORDER: tuple[str, ...] = (
    "time-to-six-run-schema-evidence",
    "official-artifact-availability",
    "compatibility-confidence",
    "reuse-of-smollm3-evidence",
    "security-boundary-stability",
    "qualification-cost",
)
_EXPECTED_WEIGHTS: dict[str, int] = {
    "compatibility-confidence": 20,
    "official-artifact-availability": 20,
    "qualification-cost": 10,
    "reuse-of-smollm3-evidence": 15,
    "security-boundary-stability": 10,
    "time-to-six-run-schema-evidence": 25,
}
_TIE_BREAKERS: tuple[str, ...] = (
    "higher-total",
    "official-artifact-availability",
    "compatibility-confidence",
    "preserved-exact-runtime",
    "new-runtime",
    "discovery",
)
_EXPECTED_TOTALS: dict[str, int] = {
    "qualify-new-runtime-for-smollm3": 54,
    "reopen-candidate-discovery": 16,
    "wait-for-exact-runtime-restoration": 85,
}
_EXPECTED_SCORES: dict[str, dict[str, int]] = {
    "qualify-new-runtime-for-smollm3": {
        "compatibility-confidence": 8,
        "official-artifact-availability": 16,
        "qualification-cost": 4,
        "reuse-of-smollm3-evidence": 11,
        "security-boundary-stability": 4,
        "time-to-six-run-schema-evidence": 11,
    },
    "reopen-candidate-discovery": {
        "compatibility-confidence": 3,
        "official-artifact-availability": 2,
        "qualification-cost": 1,
        "reuse-of-smollm3-evidence": 4,
        "security-boundary-stability": 2,
        "time-to-six-run-schema-evidence": 4,
    },
    "wait-for-exact-runtime-restoration": {
        "compatibility-confidence": 14,
        "official-artifact-availability": 20,
        "qualification-cost": 8,
        "reuse-of-smollm3-evidence": 15,
        "security-boundary-stability": 10,
        "time-to-six-run-schema-evidence": 18,
    },
}
_REQUIRED_BEFORE_SCREEN: tuple[str, ...] = (
    "restored-v1.31.1-source-authority-confirmation",
    "replacement-acquisition-plan-update-or-source-authority-binding",
    "operator-checkpoint-and-approval",
    "attempt-id",
    "fresh-runtime-and-candidate-transfer",
    "byte-verification",
    "graph-inspection",
    "no-run-load-proof",
    "sealing-and-promotion",
    "candidate-neutral-screen-readiness",
    "mandatory-six-run-screen",
)
_DEFERRED_UNTIL_SCREEN_PASSES: tuple[str, ...] = (
    "weighted-candidate-scoring",
    "full-semantic-evaluation",
    "calibration-changes",
    "comparison-selection",
    "integration",
    "shadow-mode",
    "production-use",
)
_ACCEPTANCE: tuple[str, ...] = (
    "release-by-tag-returns-200",
    "tag-commit-matches",
    "asset-name-asset-id-size-state-and-official-digest-match",
    "release-is-not-draft-or-prerelease",
    "exact-cpu-asset-is-unique",
    "accepted-payload-bytes-remain-zero",
    "no-bounded-range-request",
    "track-12h-remains-unchanged",
    "failed-checkpoints-remain-non-approvable",
)
_TOKEN_STATEMENT = (
    "WAIT FOR EXACT RUNTIME RESTORATION is the sealed decision-token name. "
    "Restoration has been observed, so furtherWaitingRequired is false. "
    "The next step is official source-authority confirmation, not passive waiting."
)
_HISTORICAL_STATEMENT = (
    "The 2026-12-08 restoration observation is new prospective evidence. "
    "It does not make the 2026-12-05 observation incorrect."
)
_REVALIDATION_STATEMENT = (
    "The release immutable flag is false. The next Session must revalidate "
    "the exact release, asset, size, state, and digest before sealing source authority."
)
_COMPATIBILITY_STATEMENT = (
    "Official archive availability does not establish graph compatibility. "
    "Graph inspection and no-Run load proof remain mandatory."
)
_SCOPE = (
    "This acceptance records the sealed decision token "
    "wait-for-exact-runtime-restoration. The verdict WAIT FOR EXACT RUNTIME "
    "RESTORATION is that decision-token name. Restoration has been observed, "
    "so furtherWaitingRequired is false. The next step is official "
    "source-authority confirmation, not passive waiting. This acceptance does "
    "not authorize operator approval, an attempt id, payload transfer, an "
    "acquisition plan, an external root, runtime qualification, a graph load, "
    "a model session, Run, candidate selection, calibration, or production use."
)


class ReviewError(ValueError):
    """A Track 12I review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_track12i_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    landscape = load_landscape()
    decision = load_decision()
    historical = load_track12h_implementation_review()
    _require_sources(landscape, decision, historical)
    document: dict[str, Any] = {
        "acquisitionAuthorized": False,
        "acquisitionPlanCreated": False,
        "archiveBodyBytesAccepted": 0,
        "attemptId": "not-issued",
        "authorizedScope": _SCOPE,
        "boundedRangeRequestPerformed": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "candidatePayloadBytesAccepted": 0,
        "comparison": _comparison(decision),
        "comparisonDigest": decision["comparisonDigest"],
        "comparisonWinner": None,
        "compatibility": _compatibility(landscape),
        "decisionDigest": decision["decisionDigest"],
        "decisionToken": _decision_token(decision),
        "deferredWork": _deferred_work(),
        "empiricalScreenPassed": False,
        "evidenceRecordsRewritten": False,
        "evidenceReviewStatus": EVIDENCE_REVIEW_STATUS,
        "furtherWaitingRequired": False,
        "graphLoaded": False,
        "historicalRecordsModified": False,
        "historicalTrack12h": _historical(decision, historical),
        "landscape": _landscape_summary(landscape),
        "landscapeDigest": landscape["landscapeDigest"],
        "modelSessionCreated": False,
        "nextSession": _next_session(decision),
        "operatorApproval": "not-issued",
        "payloadBytesTransferred": 0,
        "payloadTransferAuthorized": False,
        "preservedRuntime": PRESERVED_RUNTIME,
        "productionReady": False,
        "restorationObserved": True,
        "restoredRuntime": _restored_runtime(landscape),
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": REVIEW_STATUS,
        "runInvoked": False,
        "runtimePathDecision": DECISION,
        "runtimeQualificationAuthorized": False,
        "schemaVersion": "1.0.0",
        "selectedReplacementRuntime": "not-selected",
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "verdict": VERDICT,
        "weightedScore": None,
    }
    _require_frozen(document, decision)
    reject_sensitive(document)
    return document


def build_track12i_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12i_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12i_review(document)
    return document


def seal_track12i_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12i_implementation_review())
    require_track12i_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12i_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12i_implementation_review_uncached, root)


def _load_track12i_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12i_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12i_review(document: Mapping[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12i_implementation_review():
        raise ReviewError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(dict(document)):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12I implementation review",
        seal_track12i_implementation_review(),
    )


def _expect(condition: bool, code: str) -> None:
    if not condition:
        raise ReviewError(code)


def _require_sources(
    landscape: Mapping[str, Any],
    decision: Mapping[str, Any],
    historical: Mapping[str, Any],
) -> None:
    _expect(landscape["landscapeDigest"] == LANDSCAPE_DIGEST, "landscape-digest")
    _expect(decision["landscapeDigest"] == LANDSCAPE_DIGEST, "landscape-digest")
    _expect(decision["comparisonDigest"] == COMPARISON_DIGEST, "comparison-digest")
    _expect(decision["decisionDigest"] == DECISION_DIGEST, "decision-digest")
    _expect(decision["decision"] == DECISION, "decision")
    _expect(decision["verdict"] == VERDICT, "decision")
    _expect(decision["reviewStatus"] == EVIDENCE_REVIEW_STATUS, "evidence-status")
    _expect(landscape["reviewStatus"] == EVIDENCE_REVIEW_STATUS, "evidence-status")
    _expect(historical["reviewStatus"] == REVIEW_STATUS, "track12h")
    _expect(historical["reviewDigest"] == TRACK12H_REVIEW_DIGEST, "track12h")
    _expect(review_digest(dict(historical)) == TRACK12H_REVIEW_DIGEST, "track12h")
    _expect(landscape["sessionId"] == SESSION_ID, "session")
    _expect(decision["sessionId"] == SESSION_ID, "session")
    _expect(landscape["payloadBytesAccepted"] == 0, "payload")
    _expect(decision["payloadBytesAccepted"] == 0, "payload")
    _expect(landscape["boundedRangeRequestPerformed"] is False, "payload")
    _expect(decision["boundedRangeRequestPerformed"] is False, "payload")
    _expect(landscape["responseBodiesRetained"] is False, "payload")
    _expect(decision["responseBodiesRetained"] is False, "payload")
    _expect(landscape["historicalRecordsModified"] is False, "historical")
    _expect(decision["historicalRecordsModified"] is False, "historical")
    _expect(decision["acquisitionPlanCreated"] is False, "authority")
    _expect(decision["graphLoaded"] is False, "payload")
    _expect(decision["modelSessionCreated"] is False, "payload")
    _expect(decision["runInvoked"] is False, "payload")
    _expect(decision["runtimeQualificationAuthorized"] is False, "authority")
    _expect(decision["selectedRuntime"] == "not-selected", "runtime")
    _expect(decision["preservedRuntime"] == PRESERVED_RUNTIME, "runtime")
    _expect(decision["replacementRuntimes"] == [REPLACEMENT_RUNTIME], "runtime")
    _expect(decision["restorationObserved"] is True, "restoration")
    _expect(decision["furtherWaitingRequired"] is False, "restoration")


def _release(landscape: Mapping[str, Any], tag: str) -> Mapping[str, Any]:
    releases = landscape["releases"]
    if not isinstance(releases, list):
        raise ReviewError("landscape")
    matches = [item for item in releases if isinstance(item, dict) and item.get("tag") == tag]
    if len(matches) != 1:
        raise ReviewError("landscape")
    release = matches[0]
    if not isinstance(release, Mapping):
        raise ReviewError("landscape")
    return release


def _score_map(value: object) -> dict[str, int]:
    if not isinstance(value, dict):
        raise ReviewError("score")
    copied: dict[str, int] = {}
    for key, item in value.items():
        if not isinstance(key, str) or type(item) is not int:
            raise ReviewError("score")
        copied[key] = item
    return copied


def _comparison(decision: Mapping[str, Any]) -> dict[str, Any]:
    """Copy path scores from the sealed comparison. Do not rebuild them."""
    comparison = decision["comparison"]
    paths = decision["paths"]
    if not isinstance(comparison, Mapping) or not isinstance(paths, Mapping):
        raise ReviewError("comparison")
    _expect(comparison["tieRule"] == TIE_RULE, "tie")
    _expect(comparison["mandatoryFailureOverride"] is False, "mandatory")
    _expect(list(comparison["criterionOrder"]) == list(_CRITERION_ORDER), "score")
    _expect(_score_map(comparison["weights"]) == _EXPECTED_WEIGHTS, "score")
    scores = comparison["scores"]
    totals = comparison["totals"]
    if not isinstance(scores, Mapping) or not isinstance(totals, Mapping):
        raise ReviewError("score")
    recorded: list[dict[str, Any]] = []
    seen: list[int] = []
    for name in _PATHS:
        path = paths[name]
        if not isinstance(path, Mapping):
            raise ReviewError("score")
        copied = _score_map(scores[name])
        _expect(copied == _EXPECTED_SCORES[name], "score")
        _expect(path["criterionScores"] == copied, "score")
        _expect(totals[name] == _EXPECTED_TOTALS[name], "score")
        _expect(path["pathScore"] == totals[name], "score")
        _expect(sum(copied.values()) == totals[name], "score")
        _expect(path["eligible"] is True, "mandatory")
        _expect(path["mandatoryFailures"] == [], "mandatory")
        seen.append(int(totals[name]))
        recorded.append(
            {
                "criterionScores": copied,
                "decision": name,
                "eligible": True,
                "mandatoryFailures": [],
                "pathScore": totals[name],
                "selected": name == DECISION,
            }
        )
    _expect(len(set(seen)) == len(seen), "tie")
    return {
        "criterionOrder": list(comparison["criterionOrder"]),
        "mandatoryFailureOverride": False,
        "paths": recorded,
        "tieBreakers": list(_TIE_BREAKERS),
        "tieOccurred": False,
        "tieRule": comparison["tieRule"],
        "weights": _score_map(comparison["weights"]),
    }


def _landscape_summary(landscape: Mapping[str, Any]) -> dict[str, Any]:
    pin = _release(landscape, PRESERVED_RUNTIME)
    replacement = _release(landscape, REPLACEMENT_RUNTIME)
    predecessor = _release(landscape, PREDECESSOR_RUNTIME)
    _expect(landscape["releasesAnalyzed"] == 3, "landscape")
    _expect(landscape["maximumReleases"] == 5, "landscape")
    _expect(len(landscape["releases"]) == 3, "landscape")
    _expect(pin["role"] == "preserved-contract", "landscape")
    _expect(replacement["role"] == "replacement-candidate", "landscape")
    _expect(predecessor["role"] == "predecessor-baseline", "landscape")
    _expect(predecessor["asset"]["digest"] != pin["asset"]["digest"], "identity")
    _expect(predecessor["asset"]["officialDigestStatus"] == "official-digest-present", "identity")
    return {
        "maximumAllowed": 5,
        "payloadBytesAccepted": 0,
        "releases": [
            _release_row(pin, "preserved-exact-runtime", include_digest=True),
            _release_row(replacement, False, include_digest=True),
            _release_row(predecessor, False, include_digest=False),
        ],
        "releasesAnalyzed": 3,
        "responseBodiesRetained": False,
    }


def _release_row(
    release: Mapping[str, Any],
    selected: bool | str,
    *,
    include_digest: bool,
) -> dict[str, Any]:
    asset = release["asset"]
    if not isinstance(asset, Mapping):
        raise ReviewError("landscape")
    expected = _RELEASE_IDENTITY[str(release["tag"])]
    _expect(release["releaseId"] == expected["releaseId"], "identity")
    _expect(release["tagCommitSha"] == expected["tagCommit"], "identity")
    _expect(asset["id"] == expected["assetId"], "identity")
    _expect(asset["name"] == expected["archive"], "identity")
    _expect(asset["size"] == expected["size"], "identity")
    _expect(asset["state"] == "uploaded", "identity")
    _expect(release["draft"] is False, "identity")
    _expect(release["prerelease"] is False, "identity")
    _expect(release["immutable"] is False, "identity")
    row: dict[str, Any] = {
        "archive": asset["name"],
        "assetId": asset["id"],
        "releaseId": release["releaseId"],
        "role": release["role"],
        "selected": selected,
        "size": asset["size"],
        "tag": release["tag"],
        "tagCommit": release["tagCommitSha"],
    }
    if include_digest:
        _expect(asset["digest"] == expected["digest"], "identity")
        row["officialDigest"] = asset["digest"]
    return row


_RELEASE_IDENTITY: dict[str, dict[str, Any]] = {
    PRESERVED_RUNTIME: {
        "archive": PIN_ARCHIVE,
        "assetId": PIN_ASSET_ID,
        "digest": PIN_DIGEST,
        "releaseId": PIN_RELEASE_ID,
        "size": PIN_BYTES,
        "tagCommit": PIN_COMMIT,
    },
    REPLACEMENT_RUNTIME: {
        "archive": REPLACEMENT_ARCHIVE,
        "assetId": REPLACEMENT_ASSET_ID,
        "digest": REPLACEMENT_DIGEST,
        "releaseId": REPLACEMENT_RELEASE_ID,
        "size": REPLACEMENT_BYTES,
        "tagCommit": REPLACEMENT_COMMIT,
    },
    PREDECESSOR_RUNTIME: {
        "archive": PREDECESSOR_ARCHIVE,
        "assetId": PREDECESSOR_ASSET_ID,
        "digest": None,
        "releaseId": PREDECESSOR_RELEASE_ID,
        "size": PREDECESSOR_BYTES,
        "tagCommit": PREDECESSOR_COMMIT,
    },
}


def _restored_runtime(landscape: Mapping[str, Any]) -> dict[str, Any]:
    pin = _release(landscape, PRESERVED_RUNTIME)
    asset = pin["asset"]
    if not isinstance(asset, Mapping):
        raise ReviewError("identity")
    repository = f"{landscape['owner']}/{landscape['repository']}"
    _expect(repository == "microsoft/onnxruntime", "identity")
    _expect(asset["officialDigestStatus"] == "matches-sealed-archive", "digest-status")
    _expect(str(pin["releaseByTagRetrievedAt"]).startswith(REVIEW_DATE), "restoration")
    _expect(pin["releaseByTagHttpStatus"] == 200, "restoration")
    return {
        "asset": asset["name"],
        "assetId": asset["id"],
        "boundedRangeRequest": False,
        "digestStatus": asset["officialDigestStatus"],
        "draft": False,
        "officialDigest": asset["digest"],
        "payloadBodyBytesAccepted": 0,
        "prerelease": False,
        "releaseId": pin["releaseId"],
        "releaseImmutable": False,
        "repository": repository,
        "restorationObservationDate": REVIEW_DATE,
        "revalidationBeforeSourceAuthority": {
            "fields": ["release", "asset", "size", "state", "digest"],
            "reason": "release-immutable-is-false",
            "required": True,
            "statement": _REVALIDATION_STATEMENT,
        },
        "size": asset["size"],
        "state": "uploaded",
        "tag": PRESERVED_RUNTIME,
        "tagCommit": pin["tagCommitSha"],
    }


def _historical(
    decision: Mapping[str, Any],
    historical: Mapping[str, Any],
) -> dict[str, Any]:
    baseline = decision["baseline"]
    if not isinstance(baseline, Mapping):
        raise ReviewError("track12h")
    _expect(baseline["verdict"] == HISTORICAL_VERDICT, "track12h")
    _expect(historical["verdict"] == HISTORICAL_VERDICT, "track12h")
    _expect(historical["reviewDate"] == "2026-12-05", "track12h")
    _expect(str(historical["releaseRequest"]["observedAt"]).startswith("2026-12-05"), "track12h")
    _expect(baseline["metadataDigest"] == METADATA_DIGEST, "track12h")
    _expect(historical["releaseMetadata"]["metadataDigest"] == METADATA_DIGEST, "track12h")
    _expect(baseline["routePolicyDigest"] == ROUTE_POLICY_DIGEST, "track12h")
    _expect(baseline["sourceAuthorityDigest"] == SOURCE_AUTHORITY_DIGEST, "track12h")
    _expect(baseline["dispositionDigest"] == DISPOSITION_DIGEST, "track12h")
    _expect(baseline["reviewDigest"] == TRACK12H_REVIEW_DIGEST, "track12h")
    _expect(baseline["runtimeSourceAuthoritySealed"] is False, "track12h")
    _expect(baseline["checkpointApprovable"] is False, "track12h")
    _expect(baseline["checkpointReusable"] is False, "track12h")
    _expect(baseline["track12hRecordRecomputed"] is True, "track12h")
    return {
        "checkpointDispositionDigest": baseline["dispositionDigest"],
        "historicalObservationDate": "2026-12-05",
        "historicalObservationRemainsCorrect": True,
        "historicalRecordsModified": False,
        "historicalVerdict": HISTORICAL_VERDICT,
        "releaseMetadataDigest": baseline["metadataDigest"],
        "restorationIsNewProspectiveEvidence": True,
        "routePolicyDigest": baseline["routePolicyDigest"],
        "runtimeSourceAuthoritySealed": False,
        "sourceAuthorityDigest": baseline["sourceAuthorityDigest"],
        "statement": _HISTORICAL_STATEMENT,
        "track12hReviewDigest": baseline["reviewDigest"],
    }


def _compatibility(landscape: Mapping[str, Any]) -> dict[str, Any]:
    evidence = landscape["candidateEvidence"]
    if not isinstance(evidence, Mapping):
        raise ReviewError("compatibility")
    _expect(evidence["opsetStatus"] == "unresolved", "compatibility")
    _expect(evidence["quantizationOperatorStatus"] == "unresolved", "compatibility")
    _expect(evidence["externalDataPathStatus"] == "unresolved", "compatibility")
    _expect(evidence["runtimeClass"] == "plausible-requires-load-proof", "compatibility")
    _expect(evidence["graphLoaded"] is False, "compatibility")
    for tag in (PRESERVED_RUNTIME, REPLACEMENT_RUNTIME, PREDECESSOR_RUNTIME):
        release = _release(landscape, tag)
        compatibility = release["compatibility"]
        if not isinstance(compatibility, Mapping):
            raise ReviewError("compatibility")
        _expect(compatibility["backwardPolicy"] == "stated-antecedent-unmet", "compatibility")
        _expect(compatibility["loadProof"] == "unobserved", "compatibility")
        _expect(compatibility["classification"] != "load-verified", "compatibility")
        provider = compatibility["cpuProvider"]
        _expect(provider == "default-cpu-named-composition-unobserved", "compatibility")
    return {
        "antecedentGraphPreviouslyWorked": "unmet",
        "availabilityEstablishesCompatibility": False,
        "exactCpuPackageComposition": "uninspected",
        "externalDataBehavior": "unresolved",
        "graphInspectionAndNoRunLoadProof": "still-mandatory",
        "graphOpset": "unresolved",
        "graphQuantizationOperators": "unresolved",
        "matMulNBitsPresence": "unobserved",
        "officialBackwardCompatibilityPolicy": "evidence-in-principle",
        "runtimeClassification": "plausible-requires-load-proof",
        "sessionLoad": "unobserved",
        "statement": _COMPATIBILITY_STATEMENT,
    }


def _decision_token(decision: Mapping[str, Any]) -> dict[str, Any]:
    _expect(decision["decision"] == DECISION, "decision")
    _expect(decision["verdict"] == VERDICT, "decision")
    return {
        "furtherWaitingRequired": False,
        "name": DECISION,
        "nextStep": "official-source-authority-confirmation",
        "passiveWaiting": False,
        "restorationObserved": True,
        "statement": _TOKEN_STATEMENT,
        "verdict": VERDICT,
    }


def _deferred_work() -> dict[str, Any]:
    return {
        "acquisitionAndNoRunProofArePrerequisites": True,
        "deferredUntilTheScreenPasses": list(_DEFERRED_UNTIL_SCREEN_PASSES),
        "requiredBeforeTheSixRunScreen": list(_REQUIRED_BEFORE_SCREEN),
        "sealedDecisionFieldPreserved": True,
    }


def _next_session(decision: Mapping[str, Any]) -> dict[str, Any]:
    session = decision["nextSession"]
    if not isinstance(session, Mapping):
        raise ReviewError("next-session")
    boundary = "metadata-confirmation-only-no-plan-no-transfer-no-load-no-run"
    _expect(session["sessionId"] == NEXT_SESSION, "next-session")
    _expect(session["authorityBoundary"] == boundary, "next-session")
    _expect(
        session["mission"]
        == (
            "Confirm the restored ONNX Runtime v1.31.1 release identity "
            "and seal source authority without transfer."
        ),
        "next-session",
    )
    _expect(
        session["operatorCheckpoints"]
        == [
            "no-operator-approval-in-the-confirmation",
            "stop-if-any-identity-field-diverges",
            "stop-if-the-cpu-archive-is-absent-or-duplicated",
        ],
        "next-session",
    )
    return {
        "acceptance": list(_ACCEPTANCE),
        "authority": "metadata-confirmation-only",
        "mission": (
            "confirm the restored v1.31.1 release identity and seal source "
            "authority without transfer"
        ),
        "qualifiesReplacementRuntime": False,
        "sessionId": NEXT_SESSION,
        "stopOn": ["identity-divergence", "duplicate-or-missing-cpu-asset"],
    }


def _require_frozen(document: Mapping[str, Any], decision: Mapping[str, Any]) -> None:
    for key in (
        "acquisitionAuthorized",
        "attemptId",
        "calibrationStatus",
        "candidateExecuted",
        "comparisonWinner",
        "empiricalScreenPassed",
        "operatorApproval",
        "payloadTransferAuthorized",
        "productionReady",
        "selectionOutcome",
        "weightedScore",
    ):
        _expect(document[key] == decision[key], "frozen")
    _expect(document["weightedScore"] is None, "frozen")
    _expect(document["selectionOutcome"] == "no-selection", "frozen")
    _expect(document["selectedReplacementRuntime"] == "not-selected", "runtime")
    _expect(document["comparisonWinner"] is None, "frozen")
