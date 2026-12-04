"""Track 12B implementation-review tests. The review does not call Run."""

from __future__ import annotations

from patchpilot_intelligence_evals.acquisition_planning_readiness import (
    load_acquisition_planning_readiness,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.track12b_implementation_review import (
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    VERDICT,
    build_track12b_implementation_review,
    load_track12b_implementation_review,
)
from patchpilot_intelligence_evals.track12b_review_cli import VALIDATION


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12b_implementation_review()
    assert document == build_track12b_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert document["reviewDate"] == REVIEW_DATE
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == VERDICT
    assert document["readinessDisposition"] == "protocol-override-review-required"
    assert document["repository"] == "HuggingFaceTB/SmolLM3-3B-ONNX"
    assert document["revision"] == "583cadea149c60c0a737786f61ace5775e165d99"
    assert document["precision"] == "q4"
    assert document["artifactFormat"] == "onnx"
    assert document["canonicalTemplateSelected"] is False
    assert document["protocolIdentitySealed"] is False
    assert document["overrideRequired"] is True
    assert document["reasoningModeFixed"] is False
    assert document["authorizedReasoningMode"] == "not-fixed"
    assert document["acquisitionPlanningAuthorized"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["payloadTransferAuthorized"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["acquisitionPlanCreated"] is False
    identities = document["templateIdentities"]
    assert identities["embeddedBytes"] == 5_573
    assert (
        identities["embeddedSha256"]
        == "253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184"
    )
    assert identities["standaloneBytes"] == 5_575
    assert (
        identities["standaloneSha256"]
        == "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec"
    )
    difference = document["byteDifference"]
    assert difference["offset"] == 1_229
    assert difference["byteValues"] == [32, 32]
    assert difference["line"] == 35
    assert difference["column"] == 1
    assert difference["normalized"] is False
    assert difference["classification"] == "identity-significant-not-rendering-significant"
    assert difference["semanticDifferenceDeclared"] is False
    assert difference["renderedBytesAffected"] is False
    results = document["fixtureResults"]
    assert results["fixtureCount"] == 12
    assert results["repetitionsPerTemplate"] == 2
    assert results["outputsByteIdentical"] is True
    assert results["hiddenNormalization"] is False
    assert results["tokenLevelEquivalenceClaimed"] is False
    assert results["fixtures"][0]["fixtureId"] == "user-only"
    assert results["fixtures"][0]["outputBytes"] == 1_384
    assert (
        results["fixtures"][0]["outputSha256"]
        == "0c77c5ef3e2168c8824c58aa385839fbc3280135665e55381d73242bd6a659d8"
    )
    assert all(row["firstDifferingOffset"] is None for row in results["fixtures"])
    assert document["frozenClock"]["adopted"] is False
    assert document["frozenClock"]["output"] == "01 January 2026"
    assert document["clock"]["hostClockUsed"] is False
    assert document["clock"]["pathsReachingCall"] == 11
    assert document["specialTokens"]["padClassification"] == "unresolved"
    assert document["specialTokens"]["eosTokenId"] == 128_012
    assert document["specialTokens"]["tokenizerJsonDownloaded"] is False
    assert document["jinjaBoundary"]["jinja2Dependency"] is False
    assert document["jinjaBoundary"]["undefinedNamesInConditionals"] == "falsy"
    boundary = document["protocolOverrideBoundary"]
    assert boundary["acquisitionPlanningAuthorized"] is False
    assert boundary["publisherTemplateAuthorityClaimed"] is False
    assert boundary["laterOverrideClass"] == "patchpilot-controlled-protocol-identity"
    assert len(boundary["prerequisites"]) == 9
    assert document["analysisRecordsChanged"] is False
    assert document["track12aRecordsChanged"] is False
    historical = load_acquisition_planning_readiness()
    assert historical["disposition"] == "further-official-evidence-required"
    assert historical["decidingGate"] == "template-conflict-and-unsupported-render"
    assert "track12b-implementation-review-validation" in VALIDATION
    assert all("execute" not in name for name in VALIDATION)
