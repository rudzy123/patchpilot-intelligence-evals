"""Principal Architect acceptance of the Track 12B template-authority analysis.

The review reads committed records and does not call Run. It does not create
an acquisition plan, a plan digest, or an operator approval.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_plan import reject_sensitive
from patchpilot_intelligence_evals.acquisition_planning_readiness import (
    load_acquisition_planning_readiness,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.deterministic_clock_policy import (
    load_deterministic_clock_policy,
)
from patchpilot_intelligence_evals.dual_template_rendering import (
    load_dual_template_render_results,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.jinja_subset_review import load_jinja_subset_review
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    EMBEDDED_SHA256,
    STANDALONE_SHA256,
    common_fields,
    load_pinned_template_evidence,
)
from patchpilot_intelligence_evals.protocol_rendering_identity import (
    load_protocol_rendering_identity,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.special_token_authority import load_special_token_authority
from patchpilot_intelligence_evals.template_authority_decision import (
    load_template_authority_decision,
)
from patchpilot_intelligence_evals.template_byte_difference import load_template_byte_difference
from patchpilot_intelligence_evals.template_readiness_decision import (
    load_template_readiness_decision,
)
from patchpilot_intelligence_evals.template_rendering_fixtures import (
    load_template_rendering_fixtures,
)
from patchpilot_intelligence_evals.track12a_authority import reject_track12a
from patchpilot_intelligence_evals.track12a_implementation_review import (
    build_track12a_implementation_review,
)

SCHEMA_NAME = "track12b-implementation-review"
_RECORD = Path("candidates/authorization/track12b-implementation-review.json")
VERDICT = "PROTOCOL OVERRIDE REVIEW REQUIRED"
REVIEW_DATE = "2026-12-04"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
_DISPOSITION = "protocol-override-review-required"
_FIXTURE_IDS = (
    "user-only",
    "system-and-user",
    "explicit-think",
    "explicit-no-think",
    "system-override",
    "tool-definition",
    "tool-call",
    "tool-response",
    "response-contract",
    "missing-system",
    "empty-tools",
    "date-sensitive-default",
)
_SCOPE = (
    "This acceptance records the Track 12B template-authority analysis. "
    "It does not authorize acquisition planning, an acquisition plan, a plan digest, "
    "an operator approval, payload transfer, a cache, a quarantine root, a verified root, "
    "a result root, runtime installation, conversion, quantization, empirical screening, "
    "execution, calibration, comparison, selection, or production use."
)
_BOUNDARY: tuple[tuple[str, str], ...] = (
    (
        "select-exact-template-bytes",
        "Decide one exact template byte string without normalization.",
    ),
    (
        "decide-library-precedence",
        "Decide whether standalone-file library precedence is adopted as a PatchPilot rule.",
    ),
    (
        "decide-fixed-clock",
        "Decide whether the fixed UTC and locale C clock policy is adopted.",
    ),
    (
        "decide-reasoning-mode",
        "Decide one reasoning mode. /no_think is a likely product-safe "
        "preference and is not predetermined.",
    ),
    (
        "bind-renderer-version",
        "Bind the exact bounded renderer version and undefined-variable behavior.",
    ),
    (
        "approve-custom-globals",
        "Approve the custom globals and format strings.",
    ),
    (
        "bound-batch-size-one-pad",
        "Decide pad behavior for batch-size-1 screening without inventing token mappings.",
    ),
    (
        "seal-protocol-identity",
        "Seal the complete protocol-rendering identity digest.",
    ),
    (
        "decide-acquisition-planning",
        "Decide whether those choices authorize acquisition planning in principle.",
    ),
)


def assemble_track12b_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    cited = _cited_records()
    _require_sources(cited)
    renders = _fixture_rows(cited["renders"])
    return {
        **common_fields(),
        "acquisitionPlanningAuthorized": False,
        "analysisRecordsChanged": False,
        "analysisReviewStatus": cited["readiness"]["reviewStatus"],
        "authorityDigest": cited["authority"]["identityDigest"],
        "authorizedReasoningMode": "not-fixed",
        "authorizedScope": _SCOPE,
        "byteDifference": _byte_difference(cited["difference"]),
        "byteDifferenceDigest": cited["difference"]["identityDigest"],
        "canonicalTemplateSelected": False,
        "clock": _clock(cited["clock"]),
        "clockDigest": cited["clock"]["identityDigest"],
        "evidenceDigest": cited["evidence"]["identityDigest"],
        "fixtureDigest": cited["fixtures"]["identityDigest"],
        "fixtureResults": _fixture_summary(renders),
        "frozenClock": _frozen_clock(cited["clock"]),
        "historicalArtifactsChanged": False,
        "jinjaBoundary": _jinja(cited["jinja"]),
        "jinjaDigest": cited["jinja"]["identityDigest"],
        "lineEndings": _line_endings(cited["difference"]),
        "mutableDrift": _drift(cited["protocol"]),
        "overrideRequired": True,
        "precedence": _precedence(cited["authority"], cited["protocol"]),
        "protocolDigest": cited["protocol"]["identityDigest"],
        "protocolIdentitySealed": False,
        "protocolOverrideBoundary": _boundary(),
        "readinessDigest": cited["readiness"]["identityDigest"],
        "readinessDisposition": _DISPOSITION,
        "reasoningMode": _reasoning(cited["protocol"]),
        "reasoningModeFixed": False,
        "renderDigest": cited["renders"]["identityDigest"],
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": "accepted-by-principal-systems-architect",
        "specialTokens": _tokens(cited["tokens"]),
        "templateIdentities": _identities(cited["evidence"]),
        "tokenDigest": cited["tokens"]["identityDigest"],
        "track12aRecordsChanged": False,
        "track12aReviewDigest": build_track12a_implementation_review()["reviewDigest"],
        "verdict": VERDICT,
    }


def build_track12b_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = assemble_track12b_review()
    require_track12b_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    try:
        reject_track12a(document)
    except ValueError as exc:
        raise MeasurementError("identity") from exc
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise MeasurementError("schema") from exc
    require_track12b_review(document)
    return document


def load_track12b_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12b_implementation_review_uncached, root)


def _load_track12b_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12b_implementation_review():
        raise MeasurementError("record-drift")
    return loaded


def require_track12b_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted fail-closed review and the cited sealed records."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12b_review():
        raise MeasurementError("review-drift")
    _require_authority(document)
    _require_cited(document)
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise MeasurementError("review-digest")


def _cited_records() -> dict[str, dict[str, Any]]:
    return {
        "authority": load_template_authority_decision(),
        "clock": load_deterministic_clock_policy(),
        "difference": load_template_byte_difference(),
        "evidence": load_pinned_template_evidence(),
        "fixtures": load_template_rendering_fixtures(),
        "jinja": load_jinja_subset_review(),
        "protocol": load_protocol_rendering_identity(),
        "readiness": load_template_readiness_decision(),
        "renders": load_dual_template_render_results(),
        "tokens": load_special_token_authority(),
    }


def _identities(evidence: dict[str, Any]) -> dict[str, Any]:
    return {
        "embeddedBytes": evidence["embeddedTemplateBytes"],
        "embeddedSha256": evidence["embeddedTemplateSha256"],
        "standaloneBytes": evidence["standaloneTemplateBytes"],
        "standaloneSha256": evidence["standaloneTemplateSha256"],
    }


def _byte_difference(difference: dict[str, Any]) -> dict[str, Any]:
    return {
        "byteValues": difference["byteValues"],
        "classification": difference["differenceClass"],
        "column": difference["column"],
        "line": difference["line"],
        "normalized": False,
        "offset": difference["embeddedOffset"],
        "operation": difference["operation"],
        "renderedBytesAffected": difference["renderedBytesAffected"],
        "semanticDifferenceDeclared": False,
    }


def _line_endings(difference: dict[str, Any]) -> dict[str, Any]:
    return {
        "bom": "absent",
        "carriageReturnCount": difference["carriageReturnCount"],
        "crlfCount": 0,
        "finalNewline": "absent",
        "lineFeedCount": difference["embeddedLineFeedCount"],
        "nfcMakesEqual": difference["nfcEqual"],
        "standaloneLineFeedCount": difference["standaloneLineFeedCount"],
        "unicodeNormalization": "NFC",
    }


def _precedence(authority: dict[str, Any], protocol: dict[str, Any]) -> dict[str, Any]:
    return {
        "exportTransformersVersion": authority["exportTransformersVersion"],
        "libraryOnProposedRuntimePath": authority["libraryOnProposedRuntimePath"],
        "libraryPrecedenceAdopted": False,
        "libraryPrecedenceObserved": True,
        "mutableMainAuthoritative": protocol["mutableMainAuthoritative"],
        "publisherPrecedence": authority["publisherPrecedence"],
        "readmeSelectsRepresentation": False,
        "runtimePrecedence": authority["runtimePrecedence"],
        "runtimeVersionConfirmed": authority["runtimeVersionConfirmed"],
        "runtimeVersionIntroduced": authority["runtimeVersionIntroduced"],
    }


def _clock(clock: dict[str, Any]) -> dict[str, Any]:
    reached = [row for row in clock["fixturePaths"] if row["clockInvoked"] is True]
    override = next(row for row in clock["fixturePaths"] if row["fixtureId"] == "system-override")
    return {
        "absentFunctionResult": "clock-denied",
        "approvedFormat": clock["approvedFormat"],
        "call": 'strftime_now("%d %B %Y")',
        "hostClockUsed": False,
        "hostLocaleUsed": False,
        "hostTimezoneUsed": False,
        "pathsReachingCall": len(reached),
        "systemOverrideReachesCall": override["clockInvoked"],
    }


def _frozen_clock(clock: dict[str, Any]) -> dict[str, Any]:
    return {
        "adopted": clock["adopted"],
        "approvedFormat": clock["approvedFormat"],
        "deterministicRenderingDemonstrated": True,
        "fixedInstant": clock["fixedInstant"],
        "locale": clock["locale"],
        "output": clock["expectedOutput"],
        "protocolOverrideRequired": True,
        "publisherSemanticsPreserved": "not-established",
        "timezone": clock["timezone"],
        "unapprovedFormatsRejected": clock["unapprovedFormatRejected"],
    }


def _reasoning(protocol: dict[str, Any]) -> dict[str, Any]:
    return {
        "authorizedReasoningMode": protocol["authorizedReasoningMode"],
        "likelyProductSafePreference": "/no_think",
        "likelyProductSafePreferenceStatus": "pending-separate-protocol-override-decision",
        "noThinkSupported": protocol["noThinkPublisherSupported"],
        "publisherDefaultWhenEnableThinkingOmitted": protocol["publisherDefaultMode"],
        "readmeSampleMandatory": protocol["readmeSampleIsMandatory"],
        "readmeSampleMode": protocol["readmeSampleMode"],
        "reasoningModeFixed": protocol["reasoningModeFixed"],
        "systemOverrideSelected": protocol["systemOverrideSelected"],
    }


def _fixture_rows(renders: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row in renders["results"]:
        embedded = row["embedded"]
        standalone = row["standalone"]
        rows.append(
            {
                "differenceCategory": row["differenceCategory"],
                "fixtureId": row["fixtureId"],
                "firstDifferingOffset": row["firstDifferingOffset"],
                "outputBytes": embedded["outputBytes"],
                "outputSha256": embedded["outputSha256"],
                "outputsByteIdentical": row["outputsByteIdentical"],
                "renderedTwiceIdentical": row["renderedTwiceIdentical"],
                "standaloneOutputSha256": standalone["outputSha256"],
            }
        )
    return rows


def _fixture_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "allRepeatedRendersDeterministic": all(
            row["renderedTwiceIdentical"] is True for row in rows
        ),
        "bothTemplatesRendered": True,
        "fixtureCount": len(rows),
        "fixtures": rows,
        "hiddenNormalization": False,
        "outputsByteIdentical": all(row["outputsByteIdentical"] is True for row in rows),
        "repetitionsPerTemplate": 2,
        "tokenLevelEquivalenceClaimed": False,
    }


def _jinja(review: dict[str, Any]) -> dict[str, Any]:
    return {
        "boundedInterpreterUsed": True,
        "environmentAccess": False,
        "equivalenceClaim": "diagnostic-renderer-boundary",
        "failClosedOnUnsupported": review["failClosedOnUnsupported"],
        "filesystemAccess": False,
        "futureOverrideBindsRenderer": True,
        "hostClockFallback": False,
        "importOrReflectionAccess": False,
        "interpolationOfUndefinedValues": "prohibited",
        "jinja2Dependency": False,
        "networkAccess": False,
        "subprocessAccess": False,
        "undefinedNamesInConditionals": "falsy",
    }


def _tokens(tokens: dict[str, Any]) -> dict[str, Any]:
    return {
        "batchSizeOneRequiresWritingPadId": tokens["batchSizeOneRequiresPadding"],
        "bosAddedToken": tokens["addedToken128000"],
        "bosClassification": tokens["bosClassification"],
        "bosPrependBehavior": "unresolved",
        "bosTokenId": tokens["bosTokenId"],
        "eosClassification": tokens["eosClassification"],
        "eosToken": tokens["eosToken"],
        "eosTokenId": tokens["eosTokenId"],
        "padAddedToken": tokens["addedToken128004"],
        "padClassification": tokens["padClassification"],
        "padOverrideRequired": tokens["padOverrideRequired"],
        "padTokenId": tokens["padTokenId"],
        "paddingSide": "absent",
        "specialTokensMapPadToken": tokens["tokenizerPadToken"],
        "tokenLevelEquivalence": "not-established",
        "tokenizerBosToken": tokens["tokenizerBosToken"],
        "tokenizerJsonDownloaded": tokens["tokenizerJsonDownloaded"],
        "tokenizerPadToken": tokens["tokenizerPadToken"],
    }


def _drift(protocol: dict[str, Any]) -> dict[str, Any]:
    return {
        "currentMainMatchesPin": protocol["mutableMainMatchesPinnedTemplates"],
        "laterResponseTemplateImportsIntoPinnedProtocol": False,
        "mutableMainAuthoritative": protocol["mutableMainAuthoritative"],
        "responseTemplateAtPin": protocol["responseTemplateAtPin"],
        "responseTemplateEstablishesSchema": protocol["responseTemplateEstablishesSchema"],
    }


def _boundary() -> dict[str, Any]:
    return {
        "acquisitionPlanningAuthorized": False,
        "laterOverrideClass": "patchpilot-controlled-protocol-identity",
        "prerequisites": [
            {"prerequisiteId": item_id, "satisfied": False, "statement": statement}
            for item_id, statement in _BOUNDARY
        ],
        "publisherTemplateAuthorityClaimed": False,
    }


def _require_sources(cited: dict[str, dict[str, Any]]) -> None:
    evidence = cited["evidence"]
    difference = cited["difference"]
    authority = cited["authority"]
    clock = cited["clock"]
    renders = cited["renders"]
    protocol = cited["protocol"]
    tokens = cited["tokens"]
    readiness = cited["readiness"]
    historical = load_acquisition_planning_readiness()
    if evidence["embeddedTemplateSha256"] != EMBEDDED_SHA256:
        raise MeasurementError("template")
    if evidence["standaloneTemplateSha256"] != STANDALONE_SHA256:
        raise MeasurementError("template")
    if evidence["embeddedTemplateBytes"] != 5_573 or evidence["standaloneTemplateBytes"] != 5_575:
        raise MeasurementError("template")
    if evidence["payloadBytesSaved"] != 0 or evidence["tokenizerPayloadDownloaded"] is not False:
        raise MeasurementError("payload")
    if difference["embeddedOffset"] != 1_229 or difference["byteValues"] != [32, 32]:
        raise MeasurementError("difference")
    if difference["line"] != 35 or difference["column"] != 1:
        raise MeasurementError("difference")
    if difference["renderedBytesAffected"] is not False or difference["nfcEqual"] is not False:
        raise MeasurementError("difference")
    if difference["embeddedLineFeedCount"] != 91 or difference["standaloneLineFeedCount"] != 91:
        raise MeasurementError("line-endings")
    if difference["carriageReturnCount"] != 0 or difference["bomPresent"] is not False:
        raise MeasurementError("line-endings")
    if (
        authority["disposition"] != _DISPOSITION
        or authority["canonicalTemplateSelected"] is not False
    ):
        raise MeasurementError("authority")
    if authority["publisherPrecedence"] != "not-established":
        raise MeasurementError("precedence")
    if (
        authority["runtimeVersionIntroduced"] != "4.47.0"
        or authority["runtimeVersionConfirmed"] != "4.53.3"
    ):
        raise MeasurementError("precedence")
    if clock["adopted"] is not False or clock["expectedOutput"] != "01 January 2026":
        raise MeasurementError("clock")
    if (
        clock["hostClockPermitted"] is not False
        or clock["preservesPublisherSemantics"] is not False
    ):
        raise MeasurementError("clock")
    reached = [row for row in clock["fixturePaths"] if row["clockInvoked"] is True]
    if len(reached) != 11:
        raise MeasurementError("clock")
    if any(row["absentFunctionCode"] != "clock-denied" for row in reached):
        raise MeasurementError("clock")
    if renders["resultCount"] != 12 or renders["whitespaceNormalizationUsed"] is not False:
        raise MeasurementError("render")
    if renders["tokenLevelEquivalenceClaimed"] is not False:
        raise MeasurementError("render")
    ids = tuple(row["fixtureId"] for row in renders["results"])
    if ids != _FIXTURE_IDS:
        raise MeasurementError("fixtures")
    if protocol["protocolIdentitySealed"] is not False or protocol["overrideRequired"] is not True:
        raise MeasurementError("protocol")
    if (
        protocol["reasoningModeFixed"] is not False
        or protocol["authorizedReasoningMode"] != "not-fixed"
    ):
        raise MeasurementError("mode")
    if tokens["eosTokenId"] != 128_012 or tokens["padClassification"] != "unresolved":
        raise MeasurementError("tokens")
    if tokens["bosTokenId"] != 128_000 or tokens["tokenizerBosToken"] is not None:
        raise MeasurementError("tokens")
    if tokens["padOverrideRequired"] is not False or tokens["tokenizerJsonDownloaded"] is not False:
        raise MeasurementError("tokens")
    if (
        readiness["disposition"] != _DISPOSITION
        or readiness["acquisitionPlanningAuthorized"] is not False
    ):
        raise MeasurementError("readiness")
    if readiness["reviewStatus"] != "pending-principal-architect-review":
        raise MeasurementError("history")
    if historical["disposition"] != "further-official-evidence-required":
        raise MeasurementError("history")
    if historical["decidingGate"] != "template-conflict-and-unsupported-render":
        raise MeasurementError("history")


def _require_authority(document: dict[str, Any]) -> None:
    if document["verdict"] != VERDICT or document["reviewDate"] != REVIEW_DATE:
        raise MeasurementError("authority")
    if document["reviewAuthority"] != REVIEW_AUTHORITY:
        raise MeasurementError("authority")
    if document["reviewStatus"] != "accepted-by-principal-systems-architect":
        raise MeasurementError("authority")
    if document["readinessDisposition"] != _DISPOSITION:
        raise MeasurementError("authority")
    if (
        document["canonicalTemplateSelected"] is not False
        or document["protocolIdentitySealed"] is not False
    ):
        raise MeasurementError("protocol")
    if document["overrideRequired"] is not True or document["reasoningModeFixed"] is not False:
        raise MeasurementError("protocol")
    if document["authorizedReasoningMode"] != "not-fixed":
        raise MeasurementError("mode")
    if (
        document["acquisitionPlanningAuthorized"] is not False
        or document["acquisitionAuthorized"] is not False
    ):
        raise MeasurementError("authority")
    if (
        document["payloadTransferAuthorized"] is not False
        or document["empiricalScreenPassed"] is not False
    ):
        raise MeasurementError("authority")
    if document["weightedScore"] is not None or document["comparisonWinner"] is not None:
        raise MeasurementError("authority")
    if (
        document["selectionOutcome"] != "no-selection"
        or document["calibrationStatus"] != "not-approved"
    ):
        raise MeasurementError("authority")
    if document["productionReady"] is not False or document["planDigest"] != "not-issued":
        raise MeasurementError("authority")
    if (
        document["operatorApproval"] != "not-issued"
        or document["acquisitionPlanCreated"] is not False
    ):
        raise MeasurementError("authority")
    if document["repository"] != "HuggingFaceTB/SmolLM3-3B-ONNX":
        raise MeasurementError("identity")
    if document["revision"] != "583cadea149c60c0a737786f61ace5775e165d99":
        raise MeasurementError("identity")
    if document["precision"] != "q4" or document["artifactFormat"] != "onnx":
        raise MeasurementError("identity")
    identities = document["templateIdentities"]
    if identities["embeddedSha256"] != EMBEDDED_SHA256 or identities["embeddedBytes"] != 5_573:
        raise MeasurementError("template")
    if (
        identities["standaloneSha256"] != STANDALONE_SHA256
        or identities["standaloneBytes"] != 5_575
    ):
        raise MeasurementError("template")
    difference = document["byteDifference"]
    if difference["offset"] != 1_229 or difference["byteValues"] != [32, 32]:
        raise MeasurementError("difference")
    if difference["classification"] != "identity-significant-not-rendering-significant":
        raise MeasurementError("difference")
    if (
        difference["semanticDifferenceDeclared"] is not False
        or difference["normalized"] is not False
    ):
        raise MeasurementError("difference")
    if document["lineEndings"]["lineFeedCount"] != 91 or document["lineEndings"]["crlfCount"] != 0:
        raise MeasurementError("line-endings")
    if (
        document["lineEndings"]["nfcMakesEqual"] is not False
        or document["lineEndings"]["bom"] != "absent"
    ):
        raise MeasurementError("line-endings")
    if document["precedence"]["libraryPrecedenceAdopted"] is not False:
        raise MeasurementError("precedence")
    if document["precedence"]["publisherPrecedence"] != "not-established":
        raise MeasurementError("precedence")
    if (
        document["clock"]["pathsReachingCall"] != 11
        or document["clock"]["hostClockUsed"] is not False
    ):
        raise MeasurementError("clock")
    if document["clock"]["systemOverrideReachesCall"] is not False:
        raise MeasurementError("clock")
    if (
        document["frozenClock"]["adopted"] is not False
        or document["frozenClock"]["output"] != "01 January 2026"
    ):
        raise MeasurementError("clock")
    if document["frozenClock"]["publisherSemanticsPreserved"] != "not-established":
        raise MeasurementError("clock")
    results = document["fixtureResults"]
    if results["fixtureCount"] != 12 or results["outputsByteIdentical"] is not True:
        raise MeasurementError("render")
    if (
        results["hiddenNormalization"] is not False
        or results["tokenLevelEquivalenceClaimed"] is not False
    ):
        raise MeasurementError("render")
    if (
        results["repetitionsPerTemplate"] != 2
        or results["allRepeatedRendersDeterministic"] is not True
    ):
        raise MeasurementError("render")
    if any(row["firstDifferingOffset"] is not None for row in results["fixtures"]):
        raise MeasurementError("render")
    if document["jinjaBoundary"]["jinja2Dependency"] is not False:
        raise MeasurementError("jinja")
    if document["jinjaBoundary"]["hostClockFallback"] is not False:
        raise MeasurementError("jinja")
    if document["specialTokens"]["padClassification"] != "unresolved":
        raise MeasurementError("tokens")
    if document["specialTokens"]["eosClassification"] != "sources-agree":
        raise MeasurementError("tokens")
    if document["specialTokens"]["tokenLevelEquivalence"] != "not-established":
        raise MeasurementError("tokens")
    if document["mutableDrift"]["mutableMainAuthoritative"] is not False:
        raise MeasurementError("drift")
    if document["mutableDrift"]["responseTemplateEstablishesSchema"] is not False:
        raise MeasurementError("drift")
    boundary = document["protocolOverrideBoundary"]
    if boundary["acquisitionPlanningAuthorized"] is not False:
        raise MeasurementError("boundary")
    if boundary["publisherTemplateAuthorityClaimed"] is not False:
        raise MeasurementError("boundary")
    if boundary["laterOverrideClass"] != "patchpilot-controlled-protocol-identity":
        raise MeasurementError("boundary")
    if len(boundary["prerequisites"]) != 9:
        raise MeasurementError("boundary")
    if any(item["satisfied"] is not False for item in boundary["prerequisites"]):
        raise MeasurementError("boundary")
    if (
        document["analysisRecordsChanged"] is not False
        or document["track12aRecordsChanged"] is not False
    ):
        raise MeasurementError("history")
    if document["analysisReviewStatus"] != "pending-principal-architect-review":
        raise MeasurementError("history")


def _require_cited(document: dict[str, Any]) -> None:
    cited = _cited_records()
    pairs = (
        ("authorityDigest", "authority"),
        ("byteDifferenceDigest", "difference"),
        ("clockDigest", "clock"),
        ("evidenceDigest", "evidence"),
        ("fixtureDigest", "fixtures"),
        ("jinjaDigest", "jinja"),
        ("protocolDigest", "protocol"),
        ("readinessDigest", "readiness"),
        ("renderDigest", "renders"),
        ("tokenDigest", "tokens"),
    )
    for field, key in pairs:
        loaded = cited[key]
        unsigned = {item: value for item, value in loaded.items() if item != "identityDigest"}
        if document[field] != loaded["identityDigest"]:
            raise MeasurementError("cited-drift")
        if sha256_text(canonical_dumps(unsigned)) != loaded["identityDigest"]:
            raise MeasurementError("cited-drift")
    track12a = build_track12a_implementation_review()
    if document["track12aReviewDigest"] != track12a["reviewDigest"]:
        raise MeasurementError("historical-authority")
    if document["track12aReviewDigest"] != review_digest(track12a):
        raise MeasurementError("historical-authority")
