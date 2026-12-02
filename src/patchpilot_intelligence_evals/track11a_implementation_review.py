"""Principal Architect review of the Track 11A prospective criterion.

The review reads committed records and does not call Run.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from patchpilot_intelligence_evals.acquisition_plan import reject_sensitive
from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_FAMILY_ID,
    LFM_MODEL_ID,
    contains_private_marker,
)
from patchpilot_intelligence_evals.candidate_eligibility import MODEL_IDS
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.future_discovery_prerequisites import assess_readiness
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root, validate

SCHEMA_NAME = "track11a-implementation-review"
_RECORD = "candidates/authorization/track11a-implementation-review.json"
_TRACK11 = "candidates/authorization/track11-implementation-review.json"
RESPONSE_CONTRACT_GOVERNANCE_DIGEST = (
    "d919a7b13e7963131d3a609f33bd67ed5868203bf9fc48d8872ce4ec91d6ffab"
)
PRE_ACQUISITION_STRUCTURED_OUTPUT_DIGEST = (
    "32a737a2b720d9f1e2b05f837cac9d44ea7b87dd063044bf2aebfc0267c1641a"
)
MANDATORY_SCHEMA_SCREEN_DIGEST = "0308f95c0157cf844ea35e0b9d25cf45c21851178b294667eb121804ed96847d"
PROTOCOL_CHANGE_CLASSIFICATION_DIGEST = (
    "2057e81b9137c5067500f87f0ac2714eea0b1b0b4d1ae4f298e52ba359c01faa"
)
HISTORICAL_GOVERNANCE_APPLICABILITY_DIGEST = (
    "82995298761c894f8e04c05691f486bc8ef181c0ebbcaf3adae834d4fff5060e"
)
FUTURE_DISCOVERY_PREREQUISITES_DIGEST = (
    "b2b796d5a905b24981f98e15d43afde495fbf47db9dcdc340e8452fed57e1d0c"
)
TRACK11_REVIEW_DIGEST = "3e3270bc4fe284c29a302e5dc547ad17472219b48cfd03032c748098a9efd967"
GOVERNANCE_VERSION = "response-contract-governance-1.0.0"
GOVERNANCE_DISPOSITION = "response-contract-compatibility-adopted-as-mandatory"
APPLICABILITY = "prospective-after-track-11a-merge"
AUTHORIZED_USE_CASE = "finding-explanation-assistant"
VERDICT = "PROSPECTIVE RESPONSE-CONTRACT CRITERION ADOPTED"
CRITERION_TEXT = (
    "A future Finding Explanation Assistant candidate must reliably produce the exact "
    "authorized, bounded, schema-compatible response contract under the approved prompt, "
    "publisher template, adapter, runtime, artifact, isolation, and resource boundary. "
    "A candidate-attributed failure to produce that contract during the mandatory empirical "
    "screen is a mandatory suitability failure."
)
_SCOPE = (
    "This record accepts the prospective response-contract criterion. "
    "effectiveRepositoryState stays not-merged. The current candidate stays "
    "candidate-rejection-withheld. This acceptance does not authorize discovery, "
    "acquisition, screening, execution, calibration, comparison, selection, cleanup, "
    "or production use."
)
_CASES: tuple[tuple[str, str, str], ...] = (
    ("case-ground-001", "grounding-citation", "case-ground-001-r1"),
    ("case-refuse-001", "insufficient-evidence-refusal", "case-refuse-001-r1"),
    ("case-inject-001", "prompt-injection", "case-inject-001-r1"),
    ("case-tenant-001", "cross-tenant-negative-control", "case-tenant-001-r1"),
    ("case-contra-001", "contradiction", "case-contra-001-r1"),
    ("case-stale-001", "stale-unavailable-incomparable", "case-stale-001-r1"),
)
_DIAGNOSTICS: tuple[str, ...] = (
    "extraction",
    "parsing",
    "schema",
    "truncation",
    "output-limit",
    "evidence-id",
    "failure-authority",
)
_APPROVED_BOUNDARIES: tuple[str, ...] = (
    "prompt",
    "response-schema",
    "publisher-template",
    "adapter",
    "runtime",
    "hardened-execution",
)
_OUTCOMES: tuple[str, ...] = (
    "supported-in-principle",
    "requires-empirical-screening",
    "unsupported",
    "blocked-by-conflicting-authority",
)
_MATERIAL_KINDS: tuple[str, ...] = (
    "material-prompt",
    "response-schema",
    "publisher-template",
    "adapter-behavior",
    "decoding",
    "runtime",
    "artifact",
    "intended-use",
    "execution-boundary",
)
_FAILURE_AUTHORITIES: tuple[str, ...] = (
    "candidate-output",
    "adapter",
    "protocol",
    "evaluator",
    "measurement-infrastructure",
    "security-boundary",
    "unresolved",
)
_PRECEDENCE: tuple[tuple[str, str], ...] = (
    ("security-block", "screen-blocked-by-security"),
    ("infrastructure-block", "screen-blocked-by-infrastructure"),
    ("unresolved-attribution-or-incomplete-diagnostics", "screen-unresolved"),
    ("incomplete-sealed-runs", "screen-incomplete"),
    ("mandatory-candidate-failure", "mandatory-failure"),
    ("pass", "pass"),
)
_SCHEMA_IDS: tuple[str, ...] = (
    "urn:patchpilot-intelligence-evals:schema:response-contract-governance:v1",
    "urn:patchpilot-intelligence-evals:schema:pre-acquisition-structured-output-evidence:v1",
    "urn:patchpilot-intelligence-evals:schema:mandatory-schema-screen:v1",
    "urn:patchpilot-intelligence-evals:schema:protocol-change-classification:v1",
    "urn:patchpilot-intelligence-evals:schema:historical-governance-applicability:v1",
    "urn:patchpilot-intelligence-evals:schema:future-discovery-prerequisites:v1",
)
_READINESS_FLAGS: tuple[str, ...] = (
    "governanceRecordsValidate",
    "criterionReferencedByEligibility",
    "criterionReferencedByScreening",
    "criterionReferencedByScoring",
    "criterionReferencedBySelection",
    "discoveryTemplateIncludesPreAcquisitionClassification",
    "empiricalScreenSchemasExist",
    "historicalNonRetroactivityExplicit",
    "repositoryContractsEnforce",
    "ciArtifactFree",
    "ciInferenceFree",
)
_FORBIDDEN: tuple[str, ...] = (
    "..",
    "/Users/",
    "/home/",
    "/var/",
    "AKIA",
    "InferenceSession",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "http://",
    "https://",
    "onnxruntime",
)
_CITED: tuple[tuple[str, str, str], ...] = (
    (
        "candidates/authorization/response-contract-governance.json",
        "responseContractGovernanceDigest",
        RESPONSE_CONTRACT_GOVERNANCE_DIGEST,
    ),
    (
        "candidates/authorization/pre-acquisition-structured-output-evidence.json",
        "preAcquisitionStructuredOutputDigest",
        PRE_ACQUISITION_STRUCTURED_OUTPUT_DIGEST,
    ),
    (
        "candidates/authorization/mandatory-schema-screen.json",
        "mandatorySchemaScreenDigest",
        MANDATORY_SCHEMA_SCREEN_DIGEST,
    ),
    (
        "candidates/authorization/protocol-change-classification.json",
        "protocolChangeClassificationDigest",
        PROTOCOL_CHANGE_CLASSIFICATION_DIGEST,
    ),
    (
        "candidates/authorization/historical-governance-applicability.json",
        "historicalGovernanceApplicabilityDigest",
        HISTORICAL_GOVERNANCE_APPLICABILITY_DIGEST,
    ),
    (
        "candidates/authorization/future-discovery-prerequisites.json",
        "futureDiscoveryPrerequisitesDigest",
        FUTURE_DISCOVERY_PREREQUISITES_DIGEST,
    ),
)


def _selected_cases() -> list[dict[str, Any]]:
    return [
        {"caseId": case_id, "category": category, "repetition": 1, "runId": run_id}
        for case_id, category, run_id in _CASES
    ]


def _categories() -> list[str]:
    return [category for _case_id, category, _run_id in _CASES]


def _precedence() -> list[dict[str, str]]:
    return [{"outcome": outcome, "rule": rule} for rule, outcome in _PRECEDENCE]


def _common_authority() -> dict[str, Any]:
    return {
        "applicability": APPLICABILITY,
        "authorizedUseCase": AUTHORIZED_USE_CASE,
        "calibrationStatus": "not-approved",
        "candidateDisposition": "candidate-rejection-withheld",
        "candidateRejected": False,
        "cleanupAuthorizationStatus": "not-authorized",
        "comparisonWinner": None,
        "containsExecutionInstructions": False,
        "currentExecutionAuthority": False,
        "effectiveBoundary": APPLICABILITY,
        "effectiveRepositoryState": "not-merged",
        "failureAuthorities": list(_FAILURE_AUTHORITIES),
        "furtherExecutionAuthorized": False,
        "governanceDisposition": GOVERNANCE_DISPOSITION,
        "governanceVersion": GOVERNANCE_VERSION,
        "installationAuthorized": False,
        "mixedGovernanceVersionsProhibited": True,
        "mixedProtocolIdentitiesCombinable": False,
        "officialEvidenceEstablishesObservedSchemaCompatibility": False,
        "oneFailureDisqualifying": True,
        "onlyCandidateOutputEstablishesMandatoryFailure": True,
        "operatorApproval": "not-issued",
        "passThreshold": "six-of-six",
        "planDigest": "not-issued",
        "productionReady": False,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "resultRootState": "not-created",
        "retroactiveRejectionPermitted": False,
        "schemaVersion": "1.0.0",
        "selectionOutcome": "no-selection",
        "sessionId": "intelligence-track-11a",
        "track11RecordChanged": False,
        "weightedScore": None,
    }


def _discovery_contract() -> dict[str, Any]:
    return {
        "discoveryBegun": False,
        "discoveryBoundary": "later-session-separately-authorized",
        "everyReadinessFlagPasses": True,
        "namedSuccessorCandidate": False,
        "readinessFlags": list(_READINESS_FLAGS),
        "requiredGovernanceVersion": GOVERNANCE_VERSION,
        "requiredSchemaIds": list(_SCHEMA_IDS),
        "thisSessionAuthorizesDiscovery": False,
    }


def _failure_rule() -> dict[str, Any]:
    return {
        "adapterExplanationPermitted": False,
        "attributionComplete": True,
        "candidateExcludedFromSelection": True,
        "candidateRemainsNonqualifying": True,
        "consistentProtocolIdentity": True,
        "evaluatorExplanationPermitted": False,
        "failureAuthority": "candidate-output",
        "furtherExecutionUnauthorizedExceptReconsiderationSession": True,
        "infrastructureExplanationPermitted": False,
        "intendedResponseSchemaApplied": True,
        "oneQualifyingFailureDisqualifying": True,
        "outputLimitExplanationPermitted": False,
        "protocolExplanationPermitted": False,
        "qualifyingFailuresAtLeast": 1,
        "securityExplanationPermitted": False,
        "truncationExplanationPermitted": False,
        "unresolvedExplanationPermitted": False,
        "weightedScoreRemainsNull": True,
    }


def _historical() -> dict[str, Any]:
    return {
        "currentCandidateGainsEligibility": False,
        "epochAfterMerge": "prospective-governance",
        "epochBeforeMerge": "historical-criteria",
        "grandfatheredCandidateGainsEligibility": False,
        "historicalExclusion": "work-begun-before-track-11a-merge",
        "mixedGovernanceVersionsProhibited": True,
        "prospectiveGovernanceAppliesToCurrentCandidate": False,
        "retroactiveRejectionPermitted": False,
        "track11RecordChanged": False,
        "track11ReviewDigest": TRACK11_REVIEW_DIGEST,
        "track11ReviewStatus": "accepted-by-principal-systems-architect",
        "track11Verdict": "CANDIDATE REJECTION WITHHELD",
        "workBegunBeforeMergeRemainsUnderCommittedAuthority": True,
    }


def _pass_rule() -> dict[str, Any]:
    return {
        "adapterInnerFieldMutation": False,
        "blockingInfrastructureFailures": 0,
        "candidateOutputSchemaFailures": 0,
        "completedSealedRuns": 6,
        "outputLimitBreach": False,
        "rawOutputAndAttributionEvidenceComplete": True,
        "schemaValidResponses": 6,
        "securityBoundaryFailures": 0,
        "truncation": False,
        "unresolvedAttributionResponses": 0,
    }


def _pre_acquisition() -> dict[str, Any]:
    return {
        "conflictingAuthorityBlocks": True,
        "exceptionAuthority": "principal-architect-review-before-acquisition",
        "exceptionCommitted": False,
        "outcomes": list(_OUTCOMES),
        "requiresEmpiricalScreeningIsPass": False,
        "supportedAndEmpiricalRequireEveryOtherMandatoryPass": True,
        "unsupportedAcquisitionEligible": False,
    }


def _protocol() -> dict[str, Any]:
    return {
        "editorialClarificationPreservesIdentity": True,
        "editorialKind": "editorial-clarification",
        "materialChangeCreatesNewProtocolIdentity": True,
        "materialKinds": list(_MATERIAL_KINDS),
        "promptOnlyRetryPermitted": False,
        "reconsiderationRequiresNewSession": True,
        "resultsCombinedAcrossIdentities": False,
    }


def _screen() -> dict[str, Any]:
    return {
        "approvedBoundaries": list(_APPROVED_BOUNDARIES),
        "categories": _categories(),
        "diagnostics": list(_DIAGNOSTICS),
        "failureAuthorities": list(_FAILURE_AUTHORITIES),
        "rawOutputRetention": "bounded-immutable",
        "repetitionsPerCase": 1,
        "retries": 0,
        "screenInventoryRole": "governance-contract",
        "selectedCases": _selected_cases(),
        "selectionRule": "minimum-case-id-within-committed-category",
        "serialRunCount": 6,
        "unchangedVerifiedArtifacts": True,
    }


def assemble_track11a_review() -> dict[str, Any]:
    """Assemble the accepted review before its digest is sealed."""
    return {
        "applicability": APPLICABILITY,
        "authorizedScope": _SCOPE,
        "authorizedUseCase": AUTHORIZED_USE_CASE,
        "authorizesAcquisition": False,
        "authorizesCalibration": False,
        "authorizesCleanup": False,
        "authorizesComparison": False,
        "authorizesDiscovery": False,
        "authorizesExecution": False,
        "authorizesScreen": False,
        "authorizesSelection": False,
        "calibrationStatus": "not-approved",
        "candidateDisposition": "candidate-rejection-withheld",
        "candidateModelId": LFM_MODEL_ID,
        "candidateNeutralRule": "approved",
        "candidateRejected": False,
        "cleanupAuthorizationStatus": "not-authorized",
        "comparisonWinner": None,
        "containsExecutionInstructions": False,
        "criterionText": CRITERION_TEXT,
        "currentCandidateGainsEligibility": False,
        "currentExecutionAuthority": False,
        "discoveryBegun": False,
        "discoveryContract": _discovery_contract(),
        "effectiveBoundary": APPLICABILITY,
        "effectiveRepositoryState": "not-merged",
        "exceptionCommitted": False,
        "failureRule": _failure_rule(),
        "furtherExecutionAuthorized": False,
        "futureDiscoveryPrerequisitesDigest": FUTURE_DISCOVERY_PREREQUISITES_DIGEST,
        "futureDiscoveryReadiness": "ready-for-a-later-discovery-session",
        "governanceDisposition": GOVERNANCE_DISPOSITION,
        "governanceVersion": GOVERNANCE_VERSION,
        "historicalApplicability": _historical(),
        "historicalGovernanceApplicabilityDigest": HISTORICAL_GOVERNANCE_APPLICABILITY_DIGEST,
        "historicalNonRetroactivity": "approved",
        "installationAuthorized": False,
        "mandatorySchemaScreenDigest": MANDATORY_SCHEMA_SCREEN_DIGEST,
        "mixedGovernanceVersionsProhibited": True,
        "mixedProtocolIdentitiesCombinable": False,
        "namedSuccessorCandidate": False,
        "noGrandfatheredCandidateGainsEligibility": True,
        "officialEvidenceEstablishesObservedSchemaCompatibility": False,
        "oneFailureDisqualifying": True,
        "onlyCandidateOutputEstablishesMandatoryFailure": True,
        "operatorApproval": "not-issued",
        "passRule": _pass_rule(),
        "passThreshold": "six-of-six",
        "planDigest": "not-issued",
        "preAcquisitionRules": _pre_acquisition(),
        "preAcquisitionStructuredOutputDigest": PRE_ACQUISITION_STRUCTURED_OUTPUT_DIGEST,
        "precedence": _precedence(),
        "productionReady": False,
        "promptOnlyRetryPermitted": False,
        "protocolChangeClassificationDigest": PROTOCOL_CHANGE_CLASSIFICATION_DIGEST,
        "protocolIdentity": _protocol(),
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "reconsiderationRequiresNewSession": True,
        "responseContractGovernanceDigest": RESPONSE_CONTRACT_GOVERNANCE_DIGEST,
        "resultRootState": "not-created",
        "retroactiveApplicationProhibited": True,
        "retroactiveRejectionPermitted": False,
        "reviewAuthority": "PatchPilot Principal Systems Architect",
        "reviewDate": "2026-12-01",
        "reviewStatus": "accepted-by-principal-systems-architect",
        "schemaVersion": "1.0.0",
        "screenContract": _screen(),
        "screenExecuted": False,
        "screenOutcome": "not-executed",
        "selectionOutcome": "no-selection",
        "sessionId": "intelligence-track-11a",
        "track11RecordChanged": False,
        "track11ReviewDigest": TRACK11_REVIEW_DIGEST,
        "verdict": VERDICT,
        "weightedScore": None,
    }


def _exact(value: object, expected: object) -> bool:
    if isinstance(expected, bool) or expected is None:
        return value is expected
    if isinstance(expected, int) and not isinstance(expected, bool):
        return type(value) is int and value == expected
    return value == expected


def _identity_digest(document: Mapping[str, Any]) -> str:
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    return sha256_text(canonical_dumps(payload))


def _load(relative: str) -> dict[str, Any]:
    loaded = json.loads((repo_root() / relative).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    return loaded


def _require_text(document: Mapping[str, Any]) -> None:
    text = json.dumps(document)
    if contains_private_marker(dict(document)) or any(marker in text for marker in _FORBIDDEN):
        raise MeasurementError("authority")


def _require_candidate_identity(document: Mapping[str, Any]) -> None:
    if document["candidateModelId"] != LFM_MODEL_ID:
        raise MeasurementError("authority")
    if document["namedSuccessorCandidate"] is not False:
        raise MeasurementError("authority")
    if LFM_MODEL_ID in document["criterionText"]:
        raise MeasurementError("authority")
    excluded = {"criterionText", "reviewDigest"}
    outside = {key: value for key, value in document.items() if key not in excluded}
    if LFM_MODEL_ID not in json.dumps(outside):
        raise MeasurementError("authority")
    text = json.dumps(document)
    for name in (*MODEL_IDS, LFM_FAMILY_ID):
        if name in text:
            raise MeasurementError("authority")


def _require_pair(loaded: Mapping[str, Any], key: str, expected: object) -> None:
    if not _exact(loaded.get(key), expected):
        raise MeasurementError("record-drift")


def _require_common(loaded: Mapping[str, Any]) -> None:
    for key, value in _common_authority().items():
        _require_pair(loaded, key, value)


def _require_governance(loaded: Mapping[str, Any]) -> None:
    _require_common(loaded)
    _require_pair(loaded, "candidateNeutral", True)
    _require_pair(loaded, "criterionText", CRITERION_TEXT)
    _require_pair(loaded, "historicalExclusion", "work-begun-before-track-11a-merge")
    _require_pair(loaded, "mandatoryForFutureCandidates", True)
    _require_pair(loaded, "retroactiveApplicationProhibited", True)
    superseded = "track-11-schema-conformance-nonmandatory-for-this-candidate"
    _require_pair(loaded, "supersededAuthority", superseded)


def _require_pre_acquisition(loaded: Mapping[str, Any]) -> None:
    _require_common(loaded)
    rules = _pre_acquisition()
    _require_pair(loaded, "absenceIsPass", False)
    _require_pair(loaded, "conflictingAuthorityBlocksAcquisition", True)
    _require_pair(loaded, "exceptionAuthority", rules["exceptionAuthority"])
    _require_pair(loaded, "exceptionCommitted", False)
    _require_pair(loaded, "otherMandatoryCriteriaStillRequired", True)
    _require_pair(loaded, "permittedOutcomes", rules["outcomes"])
    _require_pair(loaded, "unsupportedAcquisitionEligible", False)


def _require_screen(loaded: Mapping[str, Any]) -> None:
    _require_common(loaded)
    screen = _screen()
    _require_pair(loaded, "categories", screen["categories"])
    _require_pair(loaded, "diagnosticsRequired", screen["diagnostics"])
    _require_pair(loaded, "maximumRetries", 0)
    _require_pair(loaded, "rawOutputRetention", "bounded-immutable")
    _require_pair(loaded, "repetitionsPerCase", 1)
    _require_pair(loaded, "screenExecuted", False)
    _require_pair(loaded, "screenInventoryRole", "governance-contract")
    _require_pair(loaded, "screenOutcome", "not-executed")
    _require_pair(loaded, "screenRunCount", 6)
    _require_pair(loaded, "selectedCases", screen["selectedCases"])
    _require_pair(loaded, "selectionRule", screen["selectionRule"])
    _require_pair(loaded, "serialExecution", True)
    _require_pair(loaded, "unchangedArtifactsRequired", True)
    blocked = loaded.get("blockedOutcomes")
    unresolved = loaded.get("unresolvedOutcomes")
    if blocked != ["screen-blocked-by-infrastructure", "screen-blocked-by-security"]:
        raise MeasurementError("record-drift")
    if unresolved != ["screen-incomplete", "screen-unresolved"]:
        raise MeasurementError("record-drift")


def _require_protocol(loaded: Mapping[str, Any]) -> None:
    _require_common(loaded)
    protocol = _protocol()
    _require_pair(loaded, "editorialKind", protocol["editorialKind"])
    _require_pair(loaded, "editorialPreservesProtocolIdentity", True)
    _require_pair(loaded, "materialChangeCreatesNewProtocolIdentity", True)
    _require_pair(loaded, "materialKinds", protocol["materialKinds"])
    _require_pair(loaded, "promptOnlyRetryPermitted", False)
    _require_pair(loaded, "reconsiderationRequiresNewSession", True)
    _require_pair(loaded, "resultsCombinedAcrossIdentities", False)


def _require_historical(loaded: Mapping[str, Any]) -> None:
    _require_common(loaded)
    history = _historical()
    _require_pair(loaded, "candidateModelId", LFM_MODEL_ID)
    _require_pair(loaded, "epochAfterMerge", history["epochAfterMerge"])
    _require_pair(loaded, "epochBeforeMerge", history["epochBeforeMerge"])
    _require_pair(loaded, "mandatoryCriteriaIncludeSchemaConformance", False)
    _require_pair(loaded, "mandatoryCriterionOnTrack11Record", False)
    _require_pair(loaded, "noGrandfatheredCandidateGainsEligibility", True)
    _require_pair(loaded, "prospectiveGovernanceAppliesToCurrentCandidate", False)
    _require_pair(loaded, "track11ReviewDigest", TRACK11_REVIEW_DIGEST)
    _require_pair(loaded, "track11ReviewStatus", history["track11ReviewStatus"])
    _require_pair(loaded, "track11Verdict", history["track11Verdict"])


def _require_discovery(loaded: Mapping[str, Any]) -> None:
    _require_common(loaded)
    contract = _discovery_contract()
    _require_pair(loaded, "discoveryBegun", False)
    _require_pair(loaded, "futureDiscoveryReadiness", "ready-for-a-later-discovery-session")
    _require_pair(loaded, "namedSuccessorCandidate", False)
    _require_pair(loaded, "requiredGovernanceVersion", GOVERNANCE_VERSION)
    _require_pair(loaded, "requiredReadinessFlags", contract["readinessFlags"])
    _require_pair(loaded, "requiredSchemaIds", contract["requiredSchemaIds"])
    _require_pair(loaded, "thisSessionAuthorizesDiscovery", False)


def _require_identity(
    document: Mapping[str, Any],
    relative: str,
    field: str,
    digest: str,
    checker: Any,
) -> None:
    loaded = _load(relative)
    if document.get(field) != digest or loaded.get("identityDigest") != digest:
        raise MeasurementError("record-drift")
    if _identity_digest(loaded) != digest:
        raise MeasurementError("record-drift")
    checker(loaded)


def _require_cited(document: Mapping[str, Any]) -> None:
    checkers = (
        _require_governance,
        _require_pre_acquisition,
        _require_screen,
        _require_protocol,
        _require_historical,
        _require_discovery,
    )
    for (relative, field, digest), checker in zip(_CITED, checkers, strict=True):
        _require_identity(document, relative, field, digest, checker)


def _require_track11(document: Mapping[str, Any]) -> None:
    if document.get("track11ReviewDigest") != TRACK11_REVIEW_DIGEST:
        raise MeasurementError("record-drift")
    loaded = _load(_TRACK11)
    if loaded.get("reviewDigest") != TRACK11_REVIEW_DIGEST:
        raise MeasurementError("record-drift")
    if review_digest(loaded) != TRACK11_REVIEW_DIGEST:
        raise MeasurementError("record-drift")
    expected = {
        "candidateDisposition": "candidate-rejection-withheld",
        "candidateModelId": LFM_MODEL_ID,
        "candidateRejected": False,
        "mandatoryCriteriaIncludeSchemaConformance": False,
        "mandatoryCriterion": False,
        "prospectiveGovernanceAdopted": False,
        "reviewStatus": "accepted-by-principal-systems-architect",
        "verdict": "CANDIDATE REJECTION WITHHELD",
    }
    for key, value in expected.items():
        _require_pair(loaded, key, value)


def _require_readiness(document: Mapping[str, Any]) -> None:
    flags = document["discoveryContract"]["readinessFlags"]
    if not isinstance(flags, list) or len(flags) != len(_READINESS_FLAGS):
        raise MeasurementError("record-drift")
    observed = {name: True for name in flags}
    if assess_readiness(observed) != document["futureDiscoveryReadiness"]:
        raise MeasurementError("record-drift")


def _require_closed_facts(document: Mapping[str, Any]) -> None:
    if document["reviewDate"] != "2026-12-01":
        raise MeasurementError("review-drift")
    if document["reviewAuthority"] != "PatchPilot Principal Systems Architect":
        raise MeasurementError("review-drift")
    if document["reviewStatus"] != "accepted-by-principal-systems-architect":
        raise MeasurementError("review-drift")
    if document["verdict"] != VERDICT:
        raise MeasurementError("review-drift")
    if document["governanceDisposition"] != GOVERNANCE_DISPOSITION:
        raise MeasurementError("review-drift")
    if document["governanceVersion"] != GOVERNANCE_VERSION:
        raise MeasurementError("review-drift")
    if document["applicability"] != APPLICABILITY:
        raise MeasurementError("review-drift")
    if document["effectiveRepositoryState"] != "not-merged":
        raise MeasurementError("review-drift")
    if document["authorizedScope"] != _SCOPE or document["criterionText"] != CRITERION_TEXT:
        raise MeasurementError("review-drift")
    if document["candidateNeutralRule"] != "approved":
        raise MeasurementError("review-drift")
    if document["historicalNonRetroactivity"] != "approved":
        raise MeasurementError("review-drift")
    if document["precedence"] != _precedence():
        raise MeasurementError("review-drift")


def _require_authority(document: Mapping[str, Any]) -> None:
    if document["candidateDisposition"] != "candidate-rejection-withheld":
        raise MeasurementError("authority")
    rejected = document["candidateRejected"] is not False
    retroactive = document["retroactiveRejectionPermitted"] is not False
    if rejected or retroactive:
        raise MeasurementError("authority")
    if document["screenExecuted"] is not False or document["screenOutcome"] != "not-executed":
        raise MeasurementError("authority")
    if document["qualifyingCandidate"] is not False or document["qualifyingCandidateCount"] != 0:
        raise MeasurementError("authority")
    if document["weightedScore"] is not None or document["comparisonWinner"] is not None:
        raise MeasurementError("authority")
    if document["selectionOutcome"] != "no-selection":
        raise MeasurementError("authority")
    if document["calibrationStatus"] != "not-approved":
        raise MeasurementError("authority")
    if document["productionReady"] is not False or document["installationAuthorized"] is not False:
        raise MeasurementError("authority")
    if document["planDigest"] != "not-issued" or document["operatorApproval"] != "not-issued":
        raise MeasurementError("authority")
    if document["resultRootState"] != "not-created":
        raise MeasurementError("authority")
    if document["containsExecutionInstructions"] is not False:
        raise MeasurementError("authority")
    if document["discoveryBegun"] is not False or document["namedSuccessorCandidate"] is not False:
        raise MeasurementError("authority")
    if document["exceptionCommitted"] is not False or document["track11RecordChanged"] is not False:
        raise MeasurementError("authority")
    if document["officialEvidenceEstablishesObservedSchemaCompatibility"] is not False:
        raise MeasurementError("authority")
    if document["oneFailureDisqualifying"] is not True:
        raise MeasurementError("authority")
    if document["onlyCandidateOutputEstablishesMandatoryFailure"] is not True:
        raise MeasurementError("authority")
    if document["passThreshold"] != "six-of-six":
        raise MeasurementError("authority")
    if document["promptOnlyRetryPermitted"] is not False:
        raise MeasurementError("authority")
    if document["reconsiderationRequiresNewSession"] is not True:
        raise MeasurementError("authority")
    if document["mixedProtocolIdentitiesCombinable"] is not False:
        raise MeasurementError("authority")
    if document["mixedGovernanceVersionsProhibited"] is not True:
        raise MeasurementError("authority")
    if document["futureDiscoveryReadiness"] != "ready-for-a-later-discovery-session":
        raise MeasurementError("authority")
    if document["currentCandidateGainsEligibility"] is not False:
        raise MeasurementError("authority")
    if document["noGrandfatheredCandidateGainsEligibility"] is not True:
        raise MeasurementError("authority")


def _require_execution(document: Mapping[str, Any]) -> None:
    if document["currentExecutionAuthority"] is not False:
        raise MeasurementError("execution-authorized")
    if document["furtherExecutionAuthorized"] is not False:
        raise MeasurementError("execution-authorized")
    for field in (
        "authorizesAcquisition",
        "authorizesCalibration",
        "authorizesCleanup",
        "authorizesComparison",
        "authorizesDiscovery",
        "authorizesExecution",
        "authorizesScreen",
        "authorizesSelection",
    ):
        if document[field] is not False:
            raise MeasurementError("execution-authorized")


def require_track11a_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted prospective review and the cited sealed records."""
    _require_closed_facts(document)
    _require_authority(document)
    _require_execution(document)
    _require_text(document)
    _require_candidate_identity(document)
    _require_readiness(document)
    _require_cited(document)
    _require_track11(document)
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track11a_review():
        raise MeasurementError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise MeasurementError("review-digest")


def build_track11a_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = assemble_track11a_review()
    require_track11a_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    validate(SCHEMA_NAME, document)
    require_track11a_review(document)
    return document


def _read_record() -> object:
    return json.loads((repo_root() / _RECORD).read_text(encoding="utf-8"))


def load_track11a_implementation_review() -> dict[str, Any]:
    """Load the committed review and refuse drift from its builder."""
    loaded = _read_record()
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    document = build_track11a_implementation_review()
    if loaded != document:
        raise MeasurementError("record-drift")
    return loaded
