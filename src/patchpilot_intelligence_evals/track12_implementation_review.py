"""Principal Architect acceptance of the Track 12 discovery recommendation.

The review reads committed records and does not call Run. It does not rewrite
the Track 11A future-discovery record.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_plan import reject_sensitive
from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP
from patchpilot_intelligence_evals.candidate_discovery import DENIED_FAMILIES, LFM_MODEL_ID
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import (
    SMOL_ONNX_REVISION,
    SMOL_REPOSITORY,
    authority_fields,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.track11a_implementation_review import (
    FUTURE_DISCOVERY_PREREQUISITES_DIGEST,
)

SCHEMA_NAME = "track12-implementation-review"
_RECORD = Path("candidates/authorization/track12-implementation-review.json")
VERDICT = "ONE FINALIST RECOMMENDED FOR ACQUISITION REVIEW"
DISCOVERY_DISPOSITION = "one-finalist-recommended-for-acquisition-review"
REVIEW_DATE = "2026-12-03"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
SOURCE_RETRIEVAL_DATE = "2026-12-02"
FINALIST_ID = "smollm3-3b-onnx-q4"
SECOND_ID = "smollm3-3b-onnx-fp16"
FP32_GRAPH_PLUS_EXTERNAL_DATA_BYTES = 12_334_174_552
SOURCE_REGISTER_DIGEST = "91236607f6ed8c445ea45a1c0a331f545c0bd1c3dc3fe8da02de2e7b5c1ce7ca"
LANDSCAPE_DIGEST = "df08f583c3e8a6c5a4d49e6327c6621e81fbb16754113ecbbe3e0193078cae63"
STRUCTURED_OUTPUT_DIGEST = "2b803e49661f666d1583ccbefd9b725febe5795d497d742817c8a9720d9686f9"
RESOURCE_ESTIMATE_DIGEST = "77e8f3de77327d1acb0fa121dce73bb8d9b9c6db34858f6ba114dc5594b9a74d"
EXCLUSION_DIGEST = "2ed487ce3aa001bb87ade32c78f7e1a5c55fa1fc3530afc07998ae8530f07728"
SHORTLIST_DIGEST = "149343d0624a9318bb801f71ccec3ee11395f263515613c3c19e15913541276b"
FINALIST_RECOMMENDATION_DIGEST = "82e3c02d6b6f6b49f53e95c0ffee0d6bca8f933103c54c6cfbf6e9b1c14cf23b"
ACQUISITION_PREREQUISITES_DIGEST = (
    "1856fafcb4656409a5242402afaf741bf58ff9b319a41326a80551caca150452"
)
TRACK11A_REVIEW_DIGEST = "b56791901f77a4d7504afd5d9dce5c4c296872695c82ec29f80b36f27f8bbb5e"
_Q4_IDENTITY = (
    "HuggingFaceTB / HuggingFaceTB/SmolLM3-3B-ONNX / "
    "583cadea149c60c0a737786f61ace5775e165d99 / q4 / onnx"
)
_FP16_IDENTITY = (
    "HuggingFaceTB / HuggingFaceTB/SmolLM3-3B-ONNX / "
    "583cadea149c60c0a737786f61ace5775e165d99 / fp16 / onnx"
)
_SCOPE = (
    "This acceptance records the Track 12 discovery recommendation. "
    "It authorizes only a later Principal Architect acquisition review. "
    "It does not authorize payload transfer, runtime installation, conversion, "
    "quantization, empirical screening, execution, calibration, comparison, "
    "selection, or production use."
)
_PREREQUISITES: tuple[tuple[str, str], ...] = (
    (
        "verify-revision-inventory",
        "Verify the approved immutable revision and complete file inventory.",
    ),
    (
        "exact-sizes-and-digests",
        "Obtain exact published file sizes and SHA-256 identities.",
    ),
    (
        "license-and-notice",
        "Verify license and notice files at the pinned revision.",
    ),
    (
        "tokenizer-template-co-revision",
        "Verify tokenizer, template, configuration, and special-token co-revision.",
    ),
    (
        "graph-metadata",
        "Verify graph opset, input and output metadata, external-data references, "
        "and KV-cache tensor behavior.",
    ),
    (
        "cpu-execution-provider",
        "Verify CPU execution-provider compatibility.",
    ),
    (
        "runtime-reuse",
        "Verify whether the existing ONNX Runtime v1.31.1 can be reused.",
    ),
    (
        "no-remote-dependency",
        "Verify that no provider library, custom operator, remote code, network "
        "load, or runtime download is required.",
    ),
    (
        "replace-estimates",
        "Replace estimated artifact and memory values only with observed values "
        "after controlled acquisition.",
    ),
    (
        "later-acquisition-plan",
        "Require a later Principal Architect-controlled acquisition plan and "
        "operator checkpoint before any payload transfer.",
    ),
)
_EXCLUSIONS: tuple[tuple[str, str], ...] = (
    (LFM_MODEL_ID, "historical-closed-candidate"),
    ("prior-family/gemma-3", "prior-checkpoint"),
    ("prior-family/olmo-2", "prior-checkpoint"),
    ("prior-family/qwen2.5", "prior-checkpoint"),
    ("prior-family/smollm2", "prior-checkpoint"),
    (SMOL_REPOSITORY, "artifact-ceiling"),
    ("Qwen/Qwen3-1.7B", "official-onnx-not-found"),
    ("ibm-granite/granite-3.3-2b-instruct", "official-onnx-not-found"),
    ("microsoft/Phi-4-mini-instruct", "unreviewed-remote-code"),
    ("LiquidAI/LFM3-1.7B", "conditional-license-and-remote-code"),
    ("LiquidAI/LFM3-1.7B-ONNX", "conditional-license-and-remote-code"),
)
_CITED: tuple[tuple[str, str, str], ...] = (
    ("candidates/discovery/source-register.json", "sourceRegisterDigest", SOURCE_REGISTER_DIGEST),
    ("candidates/discovery/landscape.json", "landscapeDigest", LANDSCAPE_DIGEST),
    (
        "candidates/discovery/structured-output-evidence.json",
        "structuredOutputEvidenceDigest",
        STRUCTURED_OUTPUT_DIGEST,
    ),
    (
        "candidates/discovery/resource-estimates.json",
        "resourceEstimateDigest",
        RESOURCE_ESTIMATE_DIGEST,
    ),
    ("candidates/discovery/exclusions.json", "exclusionDigest", EXCLUSION_DIGEST),
    ("candidates/discovery/shortlist.json", "shortlistDigest", SHORTLIST_DIGEST),
    (
        "candidates/discovery/finalist-recommendation.json",
        "finalistRecommendationDigest",
        FINALIST_RECOMMENDATION_DIGEST,
    ),
    (
        "candidates/authorization/acquisition-review-prerequisites.json",
        "acquisitionReviewPrerequisitesDigest",
        ACQUISITION_PREREQUISITES_DIGEST,
    ),
)


def assemble_track12_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    return {
        **authority_fields(),
        "acquisitionAttempt": "not-created",
        "acquisitionReviewPrerequisitesDigest": ACQUISITION_PREREQUISITES_DIGEST,
        "authorizedScope": _SCOPE,
        "candidateExecuted": False,
        "conversionPerformed": False,
        "discoveryBegunOnFutureDiscoveryRecord": False,
        "discoveryDisposition": DISCOVERY_DISPOSITION,
        "empiricalScreenPassed": False,
        "estimatesAreObserved": False,
        "exclusionDigest": EXCLUSION_DIGEST,
        "exclusionsPreserved": True,
        "externalCacheMutation": False,
        "finalistRecommendationDigest": FINALIST_RECOMMENDATION_DIGEST,
        "fp32Exclusion": _fp32_exclusion(),
        "futureDiscoveryPrerequisitesDigest": FUTURE_DISCOVERY_PREREQUISITES_DIGEST,
        "futureDiscoveryRecordChanged": False,
        "landscapeCandidateCount": 2,
        "landscapeDigest": LANDSCAPE_DIGEST,
        "majorExclusions": _major_exclusions(),
        "maximumFinalists": 1,
        "maximumLandscapeCandidates": 8,
        "maximumShortlistEntries": 3,
        "modelPayloadDownloaded": False,
        "pinnedRuntimeVersionVerified": False,
        "quantizationPerformed": False,
        "recommendedFinalist": _finalist(),
        "recommendedFinalistCount": 1,
        "resourceEstimateDigest": RESOURCE_ESTIMATE_DIGEST,
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": "accepted-by-principal-systems-architect",
        "runtimePayloadDownloaded": False,
        "schemaVersion": "1.0.0",
        "secondShortlistIdentity": _second(),
        "selected": False,
        "shortlistCount": 2,
        "shortlistDigest": SHORTLIST_DIGEST,
        "sourceRegisterDigest": SOURCE_REGISTER_DIGEST,
        "sourceRetrievalDate": SOURCE_RETRIEVAL_DATE,
        "structuredOutputEvidenceDigest": STRUCTURED_OUTPUT_DIGEST,
        "structuredOutputInterpretation": _screen(),
        "track11aRecordChanged": False,
        "track11aReviewDigest": TRACK11A_REVIEW_DIGEST,
        "unresolvedPrerequisites": _prerequisites(),
        "verdict": VERDICT,
    }


def build_track12_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = assemble_track12_review()
    require_track12_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    _reject_review_text(document)
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise MeasurementError("schema") from exc
    require_track12_review(document)
    return document


def load_track12_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12_implementation_review_uncached, root)


def _load_track12_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12_implementation_review():
        raise MeasurementError("record-drift")
    return loaded


def require_track12_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted discovery review and the cited sealed records."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12_review():
        raise MeasurementError("review-drift")
    _require_authority(document)
    _require_identities(document)
    _require_cited(document)
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise MeasurementError("review-digest")


def _finalist() -> dict[str, Any]:
    return {
        "acquisitionAuthorized": False,
        "artifactCeilingStatus": "within-ceiling",
        "artifactFormat": "onnx",
        "artifactSupport": "official-ready",
        "conversionRequired": False,
        "discoveryScore": 94,
        "externalDataPath": "onnx/model_q4.onnx_data",
        "graphPath": "onnx/model_q4.onnx",
        "hostedInferenceRequired": False,
        "licenseOutcome": "compatible",
        "memoryClass": "plausibly-within-ceiling",
        "normalizedIdentity": _Q4_IDENTITY,
        "preAcquisitionOutcome": "requires-empirical-screening",
        "precision": "q4",
        "publisher": "HuggingFaceTB",
        "remoteCode": "not-required",
        "remoteCodeStatement": "none identified for the approved artifact path",
        "repository": SMOL_REPOSITORY,
        "revision": SMOL_ONNX_REVISION,
        "selected": False,
    }


def _second() -> dict[str, Any]:
    return {
        "artifactFormat": "onnx",
        "discoveryScore": 93,
        "distinctFromRecommendedFinalist": True,
        "normalizedIdentity": _FP16_IDENTITY,
        "precision": "fp16",
        "repository": SMOL_REPOSITORY,
        "revision": SMOL_ONNX_REVISION,
        "selected": False,
    }


def _fp32_exclusion() -> dict[str, Any]:
    return {
        "artifactFormat": "onnx",
        "exclusionReason": "artifact-ceiling",
        "graphPlusExternalDataBytes": FP32_GRAPH_PLUS_EXTERNAL_DATA_BYTES,
        "logicalArtifactCeilingBytes": ARTIFACT_CAP,
        "precision": "fp32",
        "repository": SMOL_REPOSITORY,
        "revision": SMOL_ONNX_REVISION,
    }


def _major_exclusions() -> list[dict[str, str]]:
    return [{"reason": reason, "repository": repository} for repository, reason in _EXCLUSIONS]


def _screen() -> dict[str, Any]:
    return {
        "empiricalScreenPassed": False,
        "establishesModelNativeCompliance": False,
        "evidenceClass": "official-function-or-tool-calling-evidence",
        "officialToolCallingIsPositivePreAcquisitionEvidence": True,
        "oneCandidateOutputSchemaFailureIsMandatoryFailure": True,
        "passRequiresSchemaValidResponses": 6,
        "passThreshold": "six-of-six",
        "preAcquisitionOutcome": "requires-empirical-screening",
        "providerOrRuntimeConstraintEqualsModelCompliance": False,
        "screenRunCount": 6,
        "screenStillRequired": True,
    }


def _prerequisites() -> list[dict[str, Any]]:
    return [
        {
            "prerequisiteId": prerequisite_id,
            "satisfied": False,
            "sequence": index,
            "statement": statement,
        }
        for index, (prerequisite_id, statement) in enumerate(_PREREQUISITES, start=1)
    ]


def _require_authority(document: dict[str, Any]) -> None:
    if document["verdict"] != VERDICT or document["reviewDate"] != REVIEW_DATE:
        raise MeasurementError("authority")
    if document["reviewAuthority"] != REVIEW_AUTHORITY:
        raise MeasurementError("authority")
    if document["discoveryDisposition"] != DISCOVERY_DISPOSITION:
        raise MeasurementError("authority")
    if document["acquisitionAuthorized"] is not False or document["selected"] is not False:
        raise MeasurementError("authority")
    if document["empiricalScreenPassed"] is not False or document["weightedScore"] is not None:
        raise MeasurementError("authority")
    if document["selectionOutcome"] != "no-selection":
        raise MeasurementError("authority")
    if document["calibrationStatus"] != "not-approved" or document["comparisonWinner"] is not None:
        raise MeasurementError("authority")
    if document["productionReady"] is not False or document["planDigest"] != "not-issued":
        raise MeasurementError("authority")
    if document["operatorApproval"] != "not-issued":
        raise MeasurementError("authority")
    if document["pinnedRuntimeVersionVerified"] is not False:
        raise MeasurementError("authority")
    if document["acquisitionAttempt"] != "not-created":
        raise MeasurementError("authority")
    for field in (
        "candidateExecuted",
        "conversionPerformed",
        "externalCacheMutation",
        "modelPayloadDownloaded",
        "quantizationPerformed",
        "runtimePayloadDownloaded",
    ):
        if document[field] is not False:
            raise MeasurementError("authority")
    if document["futureDiscoveryRecordChanged"] is not False:
        raise MeasurementError("authority")
    if document["discoveryBegunOnFutureDiscoveryRecord"] is not False:
        raise MeasurementError("authority")
    if document["track11aRecordChanged"] is not False:
        raise MeasurementError("authority")
    if document["recommendedFinalistCount"] != 1 or document["shortlistCount"] != 2:
        raise MeasurementError("authority")
    if document["landscapeCandidateCount"] != 2 or document["exclusionsPreserved"] is not True:
        raise MeasurementError("authority")
    if any(item["satisfied"] is not False for item in document["unresolvedPrerequisites"]):
        raise MeasurementError("authority")


def _require_identities(document: dict[str, Any]) -> None:
    finalist = document["recommendedFinalist"]
    second = document["secondShortlistIdentity"]
    fp32 = document["fp32Exclusion"]
    if finalist["normalizedIdentity"] == second["normalizedIdentity"]:
        raise MeasurementError("identity")
    if finalist["precision"] == second["precision"] or finalist["precision"] == fp32["precision"]:
        raise MeasurementError("identity")
    if second["precision"] == fp32["precision"]:
        raise MeasurementError("identity")
    if finalist["selected"] is not False or second["selected"] is not False:
        raise MeasurementError("identity")
    if second["distinctFromRecommendedFinalist"] is not True:
        raise MeasurementError("identity")
    if fp32["graphPlusExternalDataBytes"] <= fp32["logicalArtifactCeilingBytes"]:
        raise MeasurementError("exclusion")
    if fp32["logicalArtifactCeilingBytes"] != ARTIFACT_CAP:
        raise MeasurementError("exclusion")
    if document["structuredOutputInterpretation"]["empiricalScreenPassed"] is not False:
        raise MeasurementError("screen")
    if document["structuredOutputInterpretation"]["establishesModelNativeCompliance"] is not False:
        raise MeasurementError("screen")
    if document["estimatesAreObserved"] is not False:
        raise MeasurementError("estimate")


def _require_cited(document: dict[str, Any]) -> None:
    root = repo_root()
    for relative, field, digest in _CITED:
        loaded = json.loads((root / relative).read_text(encoding="utf-8"))
        if not isinstance(loaded, dict) or document[field] != digest:
            raise MeasurementError("cited-drift")
        if loaded.get("identityDigest") != digest or _identity_digest(loaded) != digest:
            raise MeasurementError("cited-drift")
    _require_landscape(document)
    _require_recommendation(document)
    _require_estimates()
    _require_exclusions(document)
    _require_screen()
    _require_shortlist()
    _require_prerequisites()
    _require_historical_authority(document)


def _require_landscape(document: dict[str, Any]) -> None:
    landscape = _load("candidates/discovery/landscape.json")
    if landscape["candidateCount"] != 2 or landscape["researchBegun"] is not True:
        raise MeasurementError("cited-drift")
    if landscape["weightedScore"] is not None or landscape["selectionOutcome"] != "no-selection":
        raise MeasurementError("cited-drift")
    by_id = {item["candidateId"]: item for item in landscape["candidates"]}
    q4 = by_id[FINALIST_ID]
    fp16 = by_id[SECOND_ID]
    finalist = document["recommendedFinalist"]
    if q4["normalizedIdentity"] != finalist["normalizedIdentity"]:
        raise MeasurementError("identity")
    if q4["discoveryScore"] != 94 or fp16["discoveryScore"] != 93:
        raise MeasurementError("identity")
    if q4["licenseOutcome"] != "compatible":
        raise MeasurementError("identity")
    if q4["preAcquisitionOutcome"] != "requires-empirical-screening":
        raise MeasurementError("screen")
    if q4["artifactSupport"] != "official-ready" or q4["remoteCode"] != "not-required":
        raise MeasurementError("identity")
    if q4["memoryClass"] != "plausibly-within-ceiling":
        raise MeasurementError("estimate")
    if fp16["normalizedIdentity"] == q4["normalizedIdentity"]:
        raise MeasurementError("identity")
    eligible = list(by_id.values())
    if any(
        item["rankingEligible"] is not True or item["discoveryScore"] is None for item in eligible
    ):
        raise MeasurementError("ranking")


def _require_recommendation(document: dict[str, Any]) -> None:
    recommendation = _load("candidates/discovery/finalist-recommendation.json")
    finalist = recommendation["finalist"]
    if recommendation["discoveryDisposition"] != DISCOVERY_DISPOSITION:
        raise MeasurementError("cited-drift")
    if recommendation["finalistCount"] != 1 or finalist["candidateId"] != FINALIST_ID:
        raise MeasurementError("identity")
    if finalist["selected"] is not False or finalist["acquired"] is not False:
        raise MeasurementError("authority")
    if finalist["weightedScore"] is not None or finalist["empiricalScreenPassed"] is not False:
        raise MeasurementError("authority")
    if finalist["artifactPaths"] != ["onnx/model_q4.onnx", "onnx/model_q4.onnx_data"]:
        raise MeasurementError("identity")
    if recommendation["shortlistCandidateIds"] != [FINALIST_ID, SECOND_ID]:
        raise MeasurementError("ranking")
    if recommendation["planDigest"] != "not-issued":
        raise MeasurementError("authority")
    if document["recommendedFinalist"]["repository"] != finalist["repository"]:
        raise MeasurementError("identity")
    if document["recommendedFinalist"]["revision"] != finalist["revision"]:
        raise MeasurementError("identity")


def _require_estimates() -> None:
    estimates = _load("candidates/discovery/resource-estimates.json")
    by_id = {item["candidateId"]: item for item in estimates["estimates"]}
    for candidate_id in (FINALIST_ID, SECOND_ID):
        row = by_id[candidate_id]
        if row["locallyObserved"] is not False or row["valueKind"] != "upstream-listing":
            raise MeasurementError("estimate")
        if row["nominalWeightIsArtifactSize"] is not False:
            raise MeasurementError("estimate")
        if row["artifactCeilingStatus"] != "within-ceiling":
            raise MeasurementError("estimate")
        if row["memoryClass"] != "plausibly-within-ceiling":
            raise MeasurementError("estimate")


def _require_exclusions(document: dict[str, Any]) -> None:
    exclusions = _load("candidates/discovery/exclusions.json")
    rows = exclusions["exclusions"]
    if exclusions["scored"] is not False:
        raise MeasurementError("exclusion")
    found = {(item["repository"], item["reason"]) for item in rows}
    if set(_EXCLUSIONS) != found:
        raise MeasurementError("exclusion")
    unscored = all(
        item["discoveryScore"] is None and item["rankingEligible"] is False for item in rows
    )
    if not unscored:
        raise MeasurementError("ranking")
    fp32 = [item for item in rows if item["reason"] == "artifact-ceiling"]
    if len(fp32) != 1 or "fp32 / onnx" not in fp32[0]["normalizedIdentity"]:
        raise MeasurementError("exclusion")
    detail = fp32[0]["detail"]
    if str(FP32_GRAPH_PLUS_EXTERNAL_DATA_BYTES) not in detail:
        raise MeasurementError("exclusion")
    if str(ARTIFACT_CAP) not in detail:
        raise MeasurementError("exclusion")
    historical = [item for item in rows if item["reason"] == "historical-closed-candidate"]
    if len(historical) != 1 or LFM_MODEL_ID not in historical[0]["normalizedIdentity"]:
        raise MeasurementError("exclusion")
    families = {
        item["repository"].split("/")[-1] for item in rows if item["reason"] == "prior-checkpoint"
    }
    if families != set(DENIED_FAMILIES):
        raise MeasurementError("exclusion")
    recorded = {(item["repository"], item["reason"]) for item in document["majorExclusions"]}
    if recorded != found:
        raise MeasurementError("exclusion")
    identities = {item["normalizedIdentity"] for item in rows}
    if _Q4_IDENTITY in identities or _FP16_IDENTITY in identities:
        raise MeasurementError("identity")


def _require_screen() -> None:
    evidence = _load("candidates/discovery/structured-output-evidence.json")
    if evidence["empiricalScreenPassed"] is not False or evidence["passThreshold"] != "six-of-six":
        raise MeasurementError("screen")
    if evidence["officialEvidenceEstablishesObservedSchemaCompatibility"] is not False:
        raise MeasurementError("screen")
    if evidence["screenRunCount"] != 6:
        raise MeasurementError("screen")
    for row in evidence["classifications"]:
        if row["empiricalScreenPassed"] is not False or row["screenStillRequired"] is not True:
            raise MeasurementError("screen")
        if row["preAcquisitionOutcome"] != "requires-empirical-screening":
            raise MeasurementError("screen")
        if row["evidenceClasses"] != ["official-function-or-tool-calling-evidence"]:
            raise MeasurementError("screen")


def _require_shortlist() -> None:
    shortlist = _load("candidates/discovery/shortlist.json")
    if shortlist["candidateIds"] != [FINALIST_ID, SECOND_ID]:
        raise MeasurementError("ranking")
    if (
        shortlist["shortlistCount"] != 2
        or shortlist["shortlistCount"] > shortlist["maximumShortlist"]
    ):
        raise MeasurementError("ranking")
    if shortlist["weightedScore"] is not None:
        raise MeasurementError("authority")


def _require_prerequisites() -> None:
    prerequisites = _load("candidates/authorization/acquisition-review-prerequisites.json")
    if prerequisites["acquisitionAuthorized"] is not False:
        raise MeasurementError("authority")
    if prerequisites["pinnedRuntimeVersionVerified"] is not False:
        raise MeasurementError("authority")
    if (
        prerequisites["containsTransferUrls"] is not False
        or prerequisites["planDigest"] != "not-issued"
    ):
        raise MeasurementError("authority")


def _require_historical_authority(document: dict[str, Any]) -> None:
    future = _load("candidates/authorization/future-discovery-prerequisites.json")
    if future["discoveryBegun"] is not False or future["namedSuccessorCandidate"] is not False:
        raise MeasurementError("historical-authority")
    if future["thisSessionAuthorizesDiscovery"] is not False:
        raise MeasurementError("historical-authority")
    if future["sessionId"] != "intelligence-track-11a":
        raise MeasurementError("historical-authority")
    if _identity_digest(future) != FUTURE_DISCOVERY_PREREQUISITES_DIGEST:
        raise MeasurementError("historical-authority")
    if document["futureDiscoveryPrerequisitesDigest"] != FUTURE_DISCOVERY_PREREQUISITES_DIGEST:
        raise MeasurementError("historical-authority")
    review = _load("candidates/authorization/track11a-implementation-review.json")
    if review.get("reviewDigest") != TRACK11A_REVIEW_DIGEST:
        raise MeasurementError("historical-authority")
    if review_digest(review) != TRACK11A_REVIEW_DIGEST:
        raise MeasurementError("historical-authority")
    if review["discoveryBegun"] is not False or review["verdict"] != (
        "PROSPECTIVE RESPONSE-CONTRACT CRITERION ADOPTED"
    ):
        raise MeasurementError("historical-authority")


def _identity_digest(document: dict[str, Any]) -> str:
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    return sha256_text(canonical_dumps(payload))


def _load(relative: str) -> dict[str, Any]:
    loaded = json.loads((repo_root() / relative).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    return loaded


def _reject_review_text(document: dict[str, Any]) -> None:
    text = json.dumps(document)
    if "https://" in text or "http://" in text or "onnxruntime" in text:
        raise MeasurementError("identity")
