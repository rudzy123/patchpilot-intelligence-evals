"""Principal Architect acceptance of the Track 12C rendering protocol.

The review reads sealed records and does not call Run. It does not create an
acquisition plan, a plan digest, or an operator approval.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_plan import reject_sensitive
from patchpilot_intelligence_evals.batch_one_padding_policy import load_batch_one_padding_policy
from patchpilot_intelligence_evals.bounded_renderer_contract import load_bounded_renderer_contract
from patchpilot_intelligence_evals.bounded_template_renderer import (
    APPROVED_CLOCK_FORMAT,
    APPROVED_CLOCK_OUTPUT,
    BoundedTemplateError,
    ClockPolicy,
    render_bounded,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.dual_template_rendering import load_dual_template_render_results
from patchpilot_intelligence_evals.fixed_render_clock import (
    load_fixed_render_clock,
    require_adopted_clock,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.mandatory_schema_screen import load_mandatory_schema_screen
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import (
    load_patchpilot_protocol_rendering_identity,
    output_schema_digest,
    protocol_digest,
)
from patchpilot_intelligence_evals.pinned_template_evidence import (
    EMBEDDED_SHA256,
    STANDALONE_SHA256,
)
from patchpilot_intelligence_evals.protocol_rendering_identity import (
    load_protocol_rendering_identity,
)
from patchpilot_intelligence_evals.reasoning_mode_policy import (
    load_reasoning_mode_policy,
    reject_unfixed_mode,
    render_finding_prompt,
)
from patchpilot_intelligence_evals.rendering_protocol_override import (
    load_rendering_protocol_override,
)
from patchpilot_intelligence_evals.rendering_protocol_readiness import (
    load_rendering_protocol_readiness,
)
from patchpilot_intelligence_evals.response_contract_governance import (
    load_response_contract_governance,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_builder, cached_sealed_document
from patchpilot_intelligence_evals.template_readiness_decision import (
    load_template_readiness_decision,
)
from patchpilot_intelligence_evals.track12a_authority import reject_track12a
from patchpilot_intelligence_evals.track12b_implementation_review import (
    build_track12b_implementation_review,
)
from patchpilot_intelligence_evals.track12c_authority import (
    CANONICAL_TEMPLATE_PATH,
    DISPOSITION,
    EXPECTED_OUTPUT_DIGESTS,
    FIXED_INSTANT,
    PROTOCOL_VERSION,
    READINESS,
    RENDERER_CONTRACT_VERSION,
    RENDERER_MODULE,
    Track12CError,
    require_frozen,
    track12c_fields,
)

SCHEMA_NAME = "track12c-implementation-review"
_RECORD = Path("candidates/authorization/track12c-implementation-review.json")
_EXECUTION_RECORD = Path("docs/execution-records/intelligence-track-12c.md")
VERDICT = "PATCHPILOT RENDERING PROTOCOL ADOPTED"
REVIEW_DATE = "2026-12-04"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
_RESIDUALS = (
    "bos-prepend",
    "general-padding",
    "graph-interface-load-proof",
    "token-level-equivalence",
)
_GLOBALS = (
    "add_generation_prompt",
    "enable_thinking",
    "messages",
    "namespace",
    "strftime_now",
    "tools",
)
_SCOPE = (
    "This acceptance records the Track 12C PatchPilot rendering protocol. "
    "It authorizes preparation of a later acquisition-plan Session in principle only. "
    "It does not authorize acquisition planning in this Session, an acquisition plan, "
    "a plan digest, an operator approval, payload transfer, a cache, a quarantine root, "
    "a verified root, a result root, graph load, a model session, inference, "
    "candidate selection, calibration, or production use."
)
_DIFFERENCE = "standalone inserts 0x20 0x20 at offset 1229"


def assemble_track12c_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    cited = _cited_records()
    _require_sources(cited)
    text = (repo_root() / _EXECUTION_RECORD).read_text(encoding="utf-8")
    document = {
        **track12c_fields(),
        "acquisitionBoundary": _acquisition_boundary(),
        "acquisitionPlanningAuthorized": False,
        "acquisitionPlanningReadiness": READINESS,
        "adoptedClock": _clock(cited["clock"], _clock_denials()),
        "analysisReviewStatus": cited["readiness"]["reviewStatus"],
        "authorizedScope": _SCOPE,
        "boundedCorrections": "none",
        "canonicalTemplate": _template(cited["override"]),
        "clockIdentityDigest": cited["clock"]["identityDigest"],
        "decisionRecordsChanged": False,
        "embeddedTemplate": _embedded(cited["override"]),
        "fixtureEvidence": _fixtures(cited["identity"], cited["renders"], text),
        "overrideIdentityDigest": cited["override"]["identityDigest"],
        "paddingIdentityDigest": cited["padding"]["identityDigest"],
        "protocolDigest": cited["identity"]["protocolDigest"],
        "protocolIdentityDigest": cited["identity"]["identityDigest"],
        "protocolIdentitySealed": True,
        "readinessIdentityDigest": cited["readiness"]["identityDigest"],
        "reasoningMode": _reasoning(cited["mode"], _mode_denials()),
        "reasoningModeIdentityDigest": cited["mode"]["identityDigest"],
        "rendererContract": _renderer(cited["renderer"], _renderer_denials()),
        "rendererContractIdentityDigest": cited["renderer"]["identityDigest"],
        "renderingProtocolDisposition": DISPOSITION,
        "residuals": _residuals(cited["padding"]),
        "responseContract": _response_contract(cited["governance"], cited["screen"]),
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": "accepted-by-principal-systems-architect",
        "tokenAndPadding": _tokens(cited["padding"], cited["readiness"]),
        "track12bReviewDigest": cited["track12b"]["reviewDigest"],
        "verdict": VERDICT,
    }
    try:
        require_frozen(document)
    except Track12CError as exc:
        raise MeasurementError(exc.code) from exc
    return document


def build_track12c_implementation_review() -> dict[str, Any]:
    """Return the sealed document."""
    return cached_sealed_builder(_build_track12c_implementation_review_uncached)


def _build_track12c_implementation_review_uncached() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = assemble_track12c_implementation_review()
    require_track12c_review(document, sealed=False)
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
    require_track12c_review(document)
    return document


def load_track12c_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12c_implementation_review_uncached, root)


def _load_track12c_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12c_implementation_review():
        raise MeasurementError("record-drift")
    return loaded


def require_track12c_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted fail-closed review and the cited sealed records."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12c_implementation_review():
        raise MeasurementError("review-drift")
    _require_authority(document)
    _require_cited(document)
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise MeasurementError("review-digest")


def _cited_records() -> dict[str, Any]:
    return {
        "clock": load_fixed_render_clock(),
        "governance": load_response_contract_governance(),
        "historical": load_protocol_rendering_identity(),
        "historicalReadiness": load_template_readiness_decision(),
        "identity": load_patchpilot_protocol_rendering_identity(),
        "mode": load_reasoning_mode_policy(),
        "override": load_rendering_protocol_override(),
        "padding": load_batch_one_padding_policy(),
        "readiness": load_rendering_protocol_readiness(),
        "renderer": load_bounded_renderer_contract(),
        "renders": load_dual_template_render_results(),
        "screen": load_mandatory_schema_screen(),
        "track12b": build_track12b_implementation_review(),
    }


def _clock_denials() -> dict[str, str]:
    absent = _track_code(lambda: require_adopted_clock(None))
    local_zone = ClockPolicy(
        adopted=True,
        instant=FIXED_INSTANT,
        timezone="local",
        locale="C",
        approved_format=APPROVED_CLOCK_FORMAT,
        output=APPROVED_CLOCK_OUTPUT,
    )
    local_locale = ClockPolicy(
        adopted=True,
        instant=FIXED_INSTANT,
        timezone="UTC",
        locale="en_US",
        approved_format=APPROVED_CLOCK_FORMAT,
        output=APPROVED_CLOCK_OUTPUT,
    )
    unapproved = ClockPolicy(
        adopted=True,
        instant=FIXED_INSTANT,
        timezone="UTC",
        locale="C",
        approved_format="%Y-%m-%d",
        output=APPROVED_CLOCK_OUTPUT,
    )
    return {
        "absentClock": absent,
        "nonCLocale": _track_code(lambda: require_adopted_clock(local_locale)),
        "nonUtcTimezone": _track_code(lambda: require_adopted_clock(local_zone)),
        "unapprovedFormat": _track_code(lambda: require_adopted_clock(unapproved)),
    }


def _mode_denials() -> dict[str, str]:
    user = [{"role": "user", "content": "Explain synthetic item SYN-1."}]
    think = [
        {"role": "system", "content": "synthetic /think"},
        {"role": "user", "content": "Explain synthetic item SYN-3."},
    ]
    override = [
        {"role": "system", "content": "/system_override synthetic"},
        {"role": "user", "content": "Explain synthetic item SYN-5."},
    ]
    return {
        "omittedOrUnfixedMode": _track_code(lambda: reject_unfixed_mode(user)),
        "systemOverride": _track_code(lambda: render_finding_prompt(override)),
        "thinkRequest": _track_code(lambda: render_finding_prompt(think)),
    }


def _renderer_denials() -> dict[str, str]:
    messages = [{"role": "user", "content": "Explain synthetic item SYN-1."}]
    conditional = render_bounded("{% if missing %}yes{% else %}no{% endif %}", messages)
    if conditional["outputText"] != "no":
        raise MeasurementError("undefined")
    return {
        "undefinedInterpolation": _renderer_code(lambda: render_bounded("{{ missing }}", messages)),
        "unsupportedInclude": _renderer_code(lambda: render_bounded("{% include 'x' %}", messages)),
    }


def _template(override: dict[str, Any]) -> dict[str, Any]:
    return {
        "adoptedAsUnmodifiedPublisherProtocol": override["adoptedAsPublisherProtocol"],
        "bytes": override["canonicalTemplateBytes"],
        "crlfConversion": "prohibited",
        "normalizationPerformed": override["normalizationPerformed"],
        "path": override["canonicalTemplatePath"],
        "precedence": override["precedenceRule"],
        "precedenceAuthority": "PatchPilot policy",
        "publisherIntentClaimed": override["publisherIntentClaimed"],
        "publisherPrecedenceEstablished": False,
        "sha256": override["canonicalTemplateSha256"],
        "source": "pinned standalone chat_template.jinja",
        "whitespaceCollapse": "prohibited",
    }


def _embedded(override: dict[str, Any]) -> dict[str, Any]:
    return {
        "bytes": override["embeddedTemplateBytes"],
        "difference": _DIFFERENCE,
        "renderedDifference": "none",
        "sha256": EMBEDDED_SHA256,
        "track12bCanonicalTemplateSelected": False,
        "track12bProtocolIdentitySealed": False,
    }


def _clock(clock: dict[str, Any], denials: dict[str, str]) -> dict[str, Any]:
    if denials["nonUtcTimezone"] != "host-clock" or denials["nonCLocale"] != "host-clock":
        raise MeasurementError("clock")
    return {
        "absentClock": denials["absentClock"],
        "approvedFormat": clock["approvedFormat"],
        "fixedInstant": clock["fixedInstant"],
        "hostClockFallback": False,
        "hostLocaleFallback": False,
        "hostTimezoneFallback": False,
        "locale": clock["locale"],
        "nonUtcOrNonCLocale": "host-clock",
        "patchpilotControlledProtocol": True,
        "policy": clock["policyVersion"],
        "preservesUnmodifiedPublisherSemantics": False,
        "renderedValue": clock["expectedClockOutput"],
        "timezone": clock["timezone"],
        "unapprovedFormat": denials["unapprovedFormat"],
    }


def _reasoning(mode: dict[str, Any], denials: dict[str, str]) -> dict[str, Any]:
    return {
        "authorizedMode": mode["authorizedReasoningMode"],
        "enableThinking": mode["enableThinkingValue"],
        "omittedOrUnfixedMode": denials["omittedOrUnfixedMode"],
        "ordinarySystemOverride": mode["systemOverrideOrdinaryPrompts"],
        "productRationale": mode["productRationale"],
        "publisherDefault": mode["publisherDefaultMode"],
        "publisherDefaultRemainsRecordedFact": True,
        "systemOverride": denials["systemOverride"],
        "systemOverrideFixture": "rendering-regression-only",
        "thinkRequest": denials["thinkRequest"],
    }


def _renderer(renderer: dict[str, Any], denials: dict[str, str]) -> dict[str, Any]:
    return {
        "approvedFilter": "tojson",
        "approvedGlobals": renderer["approvedGlobals"],
        "arbitraryJinjaEquivalence": False,
        "contractVersion": renderer["contractVersion"],
        "environmentAccess": False,
        "filesystemAccess": False,
        "hostClockAccess": False,
        "importAccess": False,
        "module": renderer["rendererModule"],
        "networkAccess": False,
        "reflectionAccess": False,
        "sourceSha256": renderer["rendererSourceDigest"],
        "subprocessAccess": False,
        "supportedSubsetIdentity": renderer["jinjaSubsetIdentity"],
        "transformersEquivalence": False,
        "undefinedInterpolation": denials["undefinedInterpolation"],
        "undefinedNamesInConditionals": False,
        "unsupportedInclude": denials["unsupportedInclude"],
    }


def _tokens(padding: dict[str, Any], readiness: dict[str, Any]) -> dict[str, Any]:
    return {
        "attentionMask": padding["attentionMask"],
        "batchSize": padding["batchSize"],
        "bosId": padding["bosTokenId"],
        "bosInjected": False,
        "bosPrependBehavior": "unresolved",
        "bosToken": padding["bosToken"],
        "eosAsPad": "not-adopted",
        "eosAuthority": "authoritative",
        "eosId": padding["eosTokenId"],
        "eosToken": padding["eosToken"],
        "generalPaddingAuthority": padding["generalPaddingAuthority"],
        "graphInterfaceConfirmed": padding["graphInterfaceConfirmed"],
        "inventedMapping": False,
        "padIdWritten": False,
        "padPositions": "none",
        "paddingSide": padding["paddingSide"],
        "runtimeVerification": readiness["runtimeVerificationClaimed"],
        "tokenLevelProof": padding["tokenLevelProof"],
    }


def _residuals(padding: dict[str, Any]) -> dict[str, Any]:
    return {
        "blockBatchSizeOnePlanPreparation": False,
        "blockBroaderBatching": True,
        "blockProductionClaims": True,
        "explicit": True,
        "ids": padding["unresolvedResiduals"],
    }


def _fixtures(
    identity: dict[str, Any], renders: dict[str, Any], execution_record: str
) -> dict[str, Any]:
    rendered = identity["protocolInputs"]["renderedOutputDigests"]
    expected = [(fixture_id, digest) for fixture_id, digest in EXPECTED_OUTPUT_DIGESTS]
    observed = [(row["fixtureId"], row["outputSha256"]) for row in rendered]
    if observed != expected:
        raise MeasurementError("fixture")
    by_id = {row["fixtureId"]: row for row in renders["results"]}
    rows: list[dict[str, Any]] = []
    for item in rendered:
        source = by_id[item["fixtureId"]]
        digest = item["outputSha256"]
        if source["standalone"]["outputSha256"] != digest:
            raise MeasurementError("fixture")
        if source["embedded"]["outputSha256"] != digest:
            raise MeasurementError("fixture")
        if (
            source["outputsByteIdentical"] is not True
            or item["role"] != "rendering-regression-only"
        ):
            raise MeasurementError("fixture")
        needle = f"| {item['fixtureId']} | `{digest}` | `{digest}` | passed |"
        if needle not in execution_record:
            raise MeasurementError("fixture")
        rows.append(
            {
                "fixtureId": item["fixtureId"],
                "outputBytes": source["standalone"]["outputBytes"],
                "outputSha256": digest,
                "outputsByteIdentical": True,
                "role": "rendering-regression-only",
            }
        )
    if identity["protocolDigest"] not in execution_record:
        raise MeasurementError("digest")
    return {
        "allTrack12bDigestsReproduced": True,
        "embeddedAndStandaloneByteIdentical": True,
        "fixtureCount": len(rows),
        "fixtures": rows,
        "modelBehaviorEstablished": False,
        "responseSchemaComplianceEstablished": False,
        "role": "rendering-regression-only",
        "tokenLevelEquivalenceEstablished": False,
    }


def _response_contract(governance: dict[str, Any], screen: dict[str, Any]) -> dict[str, Any]:
    return {
        "empiricalScreenStillRequired": screen["screenExecuted"] is False,
        "governanceDigest": governance["identityDigest"],
        "oneAttributedCandidateOutputFailure": "mandatory-failure",
        "outputSchemaDigest": output_schema_digest(),
        "sixOfSixPassRule": "unchanged",
    }


def _acquisition_boundary() -> dict[str, Any]:
    return {
        "acquisitionPlanCreated": False,
        "acquisitionPlanningAuthorized": False,
        "candidateSelection": False,
        "graphLoad": "unauthorized",
        "inference": "unauthorized",
        "laterAcquisitionPlanSession": "authorized-in-principle",
        "modelSession": "unauthorized",
        "operatorApproval": "not-issued",
        "payloadTransfer": "unauthorized",
        "planDigest": "not-issued",
        "productionUse": False,
    }


def _require_sources(cited: dict[str, Any]) -> None:
    override = cited["override"]
    clock = cited["clock"]
    mode = cited["mode"]
    renderer = cited["renderer"]
    padding = cited["padding"]
    identity = cited["identity"]
    readiness = cited["readiness"]
    historical = cited["historical"]
    historical_readiness = cited["historicalReadiness"]
    governance = cited["governance"]
    screen = cited["screen"]
    track12b = cited["track12b"]
    if override["disposition"] != DISPOSITION or override["selectedTemplate"] != "standalone":
        raise MeasurementError("template")
    if (
        override["normalizationPerformed"] is not False
        or override["publisherIntentClaimed"] is not False
    ):
        raise MeasurementError("template")
    if override["differenceOffset"] != 1_229 or override["insertedByteValues"] != [32, 32]:
        raise MeasurementError("template")
    if override["embeddedTemplateBytes"] != 5_573 or override["standaloneTemplateBytes"] != 5_575:
        raise MeasurementError("template")
    if override["embeddedTemplateSha256"] != EMBEDDED_SHA256:
        raise MeasurementError("template")
    if override["canonicalTemplateSha256"] != STANDALONE_SHA256:
        raise MeasurementError("template")
    if override["canonicalTemplatePath"] != CANONICAL_TEMPLATE_PATH:
        raise MeasurementError("template")
    if override["precedenceRule"] != "patchpilot-standalone-first":
        raise MeasurementError("precedence")
    if override["publisherPrecedence"] != "not-established":
        raise MeasurementError("precedence")
    if override["adoptedAsPublisherProtocol"] is not False:
        raise MeasurementError("precedence")
    if clock["adopted"] is not True or clock["policyVersion"] != "fixed-render-clock-1.0.0":
        raise MeasurementError("clock")
    if (
        clock["fixedInstant"] != FIXED_INSTANT
        or clock["expectedClockOutput"] != APPROVED_CLOCK_OUTPUT
    ):
        raise MeasurementError("clock")
    if clock["timezone"] != "UTC" or clock["locale"] != "C":
        raise MeasurementError("clock")
    if (
        clock["approvedFormat"] != APPROVED_CLOCK_FORMAT
        or clock["hostFallbackPermitted"] is not False
    ):
        raise MeasurementError("clock")
    if clock["preservesPublisherSemantics"] is not False:
        raise MeasurementError("clock")
    if mode["authorizedReasoningMode"] != "/no_think" or mode["enableThinkingValue"] is not False:
        raise MeasurementError("mode")
    if mode["publisherDefaultMode"] != "/think" or mode["templateBytesRewritten"] is not False:
        raise MeasurementError("mode")
    if mode["systemOverrideOrdinaryPrompts"] != "prohibited":
        raise MeasurementError("mode")
    if renderer["rendererModule"] != RENDERER_MODULE:
        raise MeasurementError("renderer")
    if renderer["contractVersion"] != RENDERER_CONTRACT_VERSION:
        raise MeasurementError("renderer")
    if renderer["approvedGlobals"] != list(_GLOBALS) or renderer["approvedFilters"] != ["tojson"]:
        raise MeasurementError("renderer")
    if renderer["undefinedConditionalValue"] is not False:
        raise MeasurementError("undefined")
    if renderer["arbitraryJinjaClaimed"] is not False:
        raise MeasurementError("renderer")
    if renderer["transformersEquivalenceClaimed"] is not False:
        raise MeasurementError("renderer")
    for key in (
        "environmentAccess",
        "filesystemAccess",
        "hostClockAccess",
        "importAccess",
        "networkAccess",
        "reflectionAccess",
        "subprocessAccess",
    ):
        if renderer[key] is not False:
            raise MeasurementError("renderer")
    if padding["eosTokenId"] != 128_012 or padding["eosToken"] != "<|im_end|>":
        raise MeasurementError("eos")
    if padding["bosTokenId"] != 128_000 or padding["bosToken"] != "<|begin_of_text|>":
        raise MeasurementError("bos")
    if padding["bosInjected"] is not False or padding["bosClassification"] != "unresolved":
        raise MeasurementError("bos")
    if padding["batchSize"] != 1 or padding["attentionMask"] != "all-ones":
        raise MeasurementError("padding")
    if (
        padding["padPositionEmitted"] is not False
        or padding["padIdWrittenForBatchSizeOne"] is not False
    ):
        raise MeasurementError("padding")
    if padding["generalPaddingAuthority"] != "unresolved" or padding["paddingSide"] != "unresolved":
        raise MeasurementError("padding")
    if padding["generalEosAsPadAdopted"] is not False or padding["inventedMapping"] is not False:
        raise MeasurementError("padding")
    if padding["graphInterfaceConfirmed"] is not False or padding["tokenLevelProof"] is not False:
        raise MeasurementError("tokenizer")
    if padding["unresolvedResiduals"] != list(_RESIDUALS):
        raise MeasurementError("pad")
    if padding["unresolvedResidualsBlockPlanning"] is not False:
        raise MeasurementError("pad")
    if padding["sufficientForBatchSizeOnePlanning"] is not True:
        raise MeasurementError("pad")
    if (
        identity["protocolIdentitySealed"] is not True
        or identity["protocolVersion"] != PROTOCOL_VERSION
    ):
        raise MeasurementError("protocol")
    if identity["track12bProtocolIdentitySealed"] is not False:
        raise MeasurementError("history")
    _require_protocol_mutation(identity)
    if readiness["renderingProtocolDisposition"] != DISPOSITION:
        raise MeasurementError("readiness")
    if readiness["acquisitionPlanningReadiness"] != READINESS:
        raise MeasurementError("readiness")
    if readiness["acquisitionPlanningAuthorized"] is not False:
        raise MeasurementError("plan")
    if readiness["reviewStatus"] != "pending-principal-architect-review":
        raise MeasurementError("review")
    if readiness["runtimeVerificationClaimed"] is not False:
        raise MeasurementError("tokenizer")
    if historical["canonicalTemplateSelected"] is not False:
        raise MeasurementError("history")
    if (
        historical["protocolIdentitySealed"] is not False
        or historical["reasoningModeFixed"] is not False
    ):
        raise MeasurementError("history")
    if (
        historical["clockAdopted"] is not False
        or historical["authorizedReasoningMode"] != "not-fixed"
    ):
        raise MeasurementError("history")
    if historical_readiness["disposition"] != "protocol-override-review-required":
        raise MeasurementError("history")
    if historical_readiness["acquisitionPlanningAuthorized"] is not False:
        raise MeasurementError("history")
    if screen["passThreshold"] != "six-of-six" or screen["screenExecuted"] is not False:
        raise MeasurementError("screen")
    if screen["oneFailureDisqualifying"] is not True:
        raise MeasurementError("screen")
    if screen["onlyCandidateOutputEstablishesMandatoryFailure"] is not True:
        raise MeasurementError("screen")
    if track12b["canonicalTemplateSelected"] is not False:
        raise MeasurementError("history")
    if track12b["protocolIdentitySealed"] is not False or track12b["verdict"] != (
        "PROTOCOL OVERRIDE REVIEW REQUIRED"
    ):
        raise MeasurementError("history")
    if governance["governanceVersion"] != "response-contract-governance-1.0.0":
        raise MeasurementError("governance")


def _require_protocol_mutation(identity: dict[str, Any]) -> None:
    digest = identity["protocolDigest"]
    if protocol_digest(identity["protocolInputs"]) != digest:
        raise MeasurementError("digest")
    mutated = json.loads(canonical_dumps(identity["protocolInputs"]))
    mutated["template"]["bytes"] = 5_573
    if protocol_digest(mutated) == digest:
        raise MeasurementError("digest")


def _require_authority(document: dict[str, Any]) -> None:
    if document["verdict"] != VERDICT or document["reviewDate"] != REVIEW_DATE:
        raise MeasurementError("authority")
    if document["reviewAuthority"] != REVIEW_AUTHORITY:
        raise MeasurementError("authority")
    if document["reviewStatus"] != "accepted-by-principal-systems-architect":
        raise MeasurementError("authority")
    if document["renderingProtocolDisposition"] != DISPOSITION:
        raise MeasurementError("protocol")
    if (
        document["protocolVersion"] != PROTOCOL_VERSION
        or document["protocolIdentitySealed"] is not True
    ):
        raise MeasurementError("protocol")
    if (
        document["canonicalTemplateSelected"] is not True
        or document["clockPolicyAdopted"] is not True
    ):
        raise MeasurementError("protocol")
    if (
        document["reasoningModeFixed"] is not True
        or document["authorizedReasoningMode"] != "/no_think"
    ):
        raise MeasurementError("mode")
    if document["acquisitionPlanningReadiness"] != READINESS:
        raise MeasurementError("readiness")
    if (
        document["acquisitionPlanningAuthorized"] is not False
        or document["acquisitionPlanCreated"] is not False
    ):
        raise MeasurementError("plan")
    if document["planDigest"] != "not-issued" or document["operatorApproval"] != "not-issued":
        raise MeasurementError("plan")
    if (
        document["acquisitionAuthorized"] is not False
        or document["payloadTransferAuthorized"] is not False
    ):
        raise MeasurementError("authority")
    if document["empiricalScreenPassed"] is not False or document["weightedScore"] is not None:
        raise MeasurementError("authority")
    if (
        document["selectionOutcome"] != "no-selection"
        or document["calibrationStatus"] != "not-approved"
    ):
        raise MeasurementError("authority")
    if document["comparisonWinner"] is not None or document["productionReady"] is not False:
        raise MeasurementError("authority")
    if document["repository"] != "HuggingFaceTB/SmolLM3-3B-ONNX":
        raise MeasurementError("identity")
    if document["revision"] != "583cadea149c60c0a737786f61ace5775e165d99":
        raise MeasurementError("identity")
    if document["precision"] != "q4" or document["artifactFormat"] != "onnx":
        raise MeasurementError("identity")
    if document["sessionId"] != "intelligence-track-12c":
        raise MeasurementError("identity")
    template = document["canonicalTemplate"]
    if template["sha256"] != STANDALONE_SHA256 or template["bytes"] != 5_575:
        raise MeasurementError("template")
    if template["precedenceAuthority"] != "PatchPilot policy":
        raise MeasurementError("precedence")
    if template["publisherPrecedenceEstablished"] is not False:
        raise MeasurementError("precedence")
    if template["whitespaceCollapse"] != "prohibited" or template["crlfConversion"] != "prohibited":
        raise MeasurementError("normalization")
    embedded = document["embeddedTemplate"]
    if embedded["bytes"] != 5_573 or embedded["sha256"] != EMBEDDED_SHA256:
        raise MeasurementError("template")
    if embedded["difference"] != _DIFFERENCE or embedded["renderedDifference"] != "none":
        raise MeasurementError("template")
    if embedded["track12bCanonicalTemplateSelected"] is not False:
        raise MeasurementError("history")
    if embedded["track12bProtocolIdentitySealed"] is not False:
        raise MeasurementError("history")
    clock = document["adoptedClock"]
    if clock["renderedValue"] != APPROVED_CLOCK_OUTPUT or clock["absentClock"] != "clock-denied":
        raise MeasurementError("clock")
    if (
        clock["unapprovedFormat"] != "clock-format-denied"
        or clock["nonUtcOrNonCLocale"] != "host-clock"
    ):
        raise MeasurementError("clock")
    if clock["preservesUnmodifiedPublisherSemantics"] is not False:
        raise MeasurementError("clock")
    if clock["patchpilotControlledProtocol"] is not True:
        raise MeasurementError("clock")
    mode = document["reasoningMode"]
    if mode["authorizedMode"] != "/no_think" or mode["enableThinking"] is not False:
        raise MeasurementError("mode")
    if (
        mode["publisherDefault"] != "/think"
        or mode["publisherDefaultRemainsRecordedFact"] is not True
    ):
        raise MeasurementError("mode")
    if (
        mode["ordinarySystemOverride"] != "prohibited"
        or mode["omittedOrUnfixedMode"] != "unfixed-mode"
    ):
        raise MeasurementError("mode")
    if mode["thinkRequest"] != "think-mode" or mode["systemOverride"] != "system-override":
        raise MeasurementError("mode")
    if mode["systemOverrideFixture"] != "rendering-regression-only":
        raise MeasurementError("mode")
    renderer = document["rendererContract"]
    if renderer["module"] != RENDERER_MODULE or renderer["approvedGlobals"] != list(_GLOBALS):
        raise MeasurementError("renderer")
    if (
        renderer["approvedFilter"] != "tojson"
        or renderer["undefinedNamesInConditionals"] is not False
    ):
        raise MeasurementError("renderer")
    if renderer["undefinedInterpolation"] != "rendering-failure":
        raise MeasurementError("undefined")
    if renderer["unsupportedInclude"] != "unsupported-template-language":
        raise MeasurementError("jinja")
    if (
        renderer["arbitraryJinjaEquivalence"] is not False
        or renderer["transformersEquivalence"] is not False
    ):
        raise MeasurementError("renderer")
    tokens = document["tokenAndPadding"]
    if tokens["eosAuthority"] != "authoritative" or tokens["eosAsPad"] != "not-adopted":
        raise MeasurementError("eos")
    if tokens["padPositions"] != "none" or tokens["bosPrependBehavior"] != "unresolved":
        raise MeasurementError("padding")
    if tokens["runtimeVerification"] is not False or tokens["tokenLevelProof"] is not False:
        raise MeasurementError("tokenizer")
    residuals = document["residuals"]
    if residuals["ids"] != list(_RESIDUALS) or residuals["explicit"] is not True:
        raise MeasurementError("pad")
    if residuals["blockBatchSizeOnePlanPreparation"] is not False:
        raise MeasurementError("pad")
    if (
        residuals["blockBroaderBatching"] is not True
        or residuals["blockProductionClaims"] is not True
    ):
        raise MeasurementError("pad")
    fixtures = document["fixtureEvidence"]
    if fixtures["fixtureCount"] != 12 or fixtures["allTrack12bDigestsReproduced"] is not True:
        raise MeasurementError("fixture")
    if fixtures["embeddedAndStandaloneByteIdentical"] is not True:
        raise MeasurementError("fixture")
    if fixtures["tokenLevelEquivalenceEstablished"] is not False:
        raise MeasurementError("fixture")
    if fixtures["modelBehaviorEstablished"] is not False:
        raise MeasurementError("fixture")
    if fixtures["responseSchemaComplianceEstablished"] is not False:
        raise MeasurementError("fixture")
    response = document["responseContract"]
    if (
        response["empiricalScreenStillRequired"] is not True
        or response["sixOfSixPassRule"] != "unchanged"
    ):
        raise MeasurementError("screen")
    if response["oneAttributedCandidateOutputFailure"] != "mandatory-failure":
        raise MeasurementError("screen")
    boundary = document["acquisitionBoundary"]
    if boundary["laterAcquisitionPlanSession"] != "authorized-in-principle":
        raise MeasurementError("readiness")
    if boundary["payloadTransfer"] != "unauthorized" or boundary["graphLoad"] != "unauthorized":
        raise MeasurementError("authority")
    if boundary["modelSession"] != "unauthorized" or boundary["inference"] != "unauthorized":
        raise MeasurementError("authority")
    if boundary["candidateSelection"] is not False or boundary["productionUse"] is not False:
        raise MeasurementError("authority")
    if document["analysisReviewStatus"] != "pending-principal-architect-review":
        raise MeasurementError("review")
    if document["decisionRecordsChanged"] is not False or document["boundedCorrections"] != "none":
        raise MeasurementError("review")


def _require_cited(document: dict[str, Any]) -> None:
    cited = _cited_records()
    pairs = (
        ("clockIdentityDigest", "clock"),
        ("overrideIdentityDigest", "override"),
        ("paddingIdentityDigest", "padding"),
        ("protocolIdentityDigest", "identity"),
        ("readinessIdentityDigest", "readiness"),
        ("reasoningModeIdentityDigest", "mode"),
        ("rendererContractIdentityDigest", "renderer"),
    )
    for field, key in pairs:
        loaded = cited[key]
        unsigned = {item: value for item, value in loaded.items() if item != "identityDigest"}
        if document[field] != loaded["identityDigest"]:
            raise MeasurementError("cited-drift")
        if sha256_text(canonical_dumps(unsigned)) != loaded["identityDigest"]:
            raise MeasurementError("cited-drift")
    if document["protocolDigest"] != cited["identity"]["protocolDigest"]:
        raise MeasurementError("digest")
    if document["protocolDigest"] != protocol_digest(cited["identity"]["protocolInputs"]):
        raise MeasurementError("digest")
    if document["responseContract"]["governanceDigest"] != cited["governance"]["identityDigest"]:
        raise MeasurementError("governance")
    if document["responseContract"]["outputSchemaDigest"] != output_schema_digest():
        raise MeasurementError("governance")
    track12b = cited["track12b"]
    if document["track12bReviewDigest"] != track12b["reviewDigest"]:
        raise MeasurementError("historical-authority")
    if document["track12bReviewDigest"] != review_digest(track12b):
        raise MeasurementError("historical-authority")


def _track_code(action: Any) -> str:
    try:
        action()
    except Track12CError as exc:
        return str(exc.code)
    raise MeasurementError("denial")


def _renderer_code(action: Any) -> str:
    try:
        action()
    except BoundedTemplateError as exc:
        return str(exc.code)
    raise MeasurementError("denial")
