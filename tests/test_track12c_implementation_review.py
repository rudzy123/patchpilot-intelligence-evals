"""Track 12C implementation-review tests. The review does not call Run."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.corpus import canonical_dumps
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import (
    load_patchpilot_protocol_rendering_identity,
    protocol_digest,
)
from patchpilot_intelligence_evals.protocol_rendering_identity import (
    load_protocol_rendering_identity,
)
from patchpilot_intelligence_evals.template_readiness_decision import (
    load_template_readiness_decision,
)
from patchpilot_intelligence_evals.track12c_implementation_review import (
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    VERDICT,
    build_track12c_implementation_review,
    load_track12c_implementation_review,
)
from patchpilot_intelligence_evals.track12c_review_cli import VALIDATION

_FIXTURES = (
    ("user-only", 1_384, "0c77c5ef3e2168c8824c58aa385839fbc3280135665e55381d73242bd6a659d8"),
    ("system-and-user", 264, "763083c99ac4fc810f8666bd8d84f5b5d68bb97a94704e5e022ecf8a1bfa5207"),
    ("explicit-think", 264, "eb983f6803274d303fc2d10c7cbffc28ff152e15edc82f8d0b059b71fc338983"),
    ("explicit-no-think", 285, "433d2c5b338f8df59320d8f3d9433b6def083fad7802b9e28f41bbdaf4049ea9"),
    ("system-override", 157, "801b92f6a707a945ecd7369bc887a155de346ff9ce3048147a32f2b56e531495"),
    ("tool-definition", 2_029, "06c8b02a7e7cc1264e979bde9a28d8cc524681a4bf250276485b449a6f9c9c48"),
    ("tool-call", 1_417, "500d6f55038183bde8583a568f45e0da0c0bc992db0c6d9f14db8f76cda748ce"),
    ("tool-response", 1_533, "835a1d2169a95fb2e113dd0dd420a02ab64066991391d831f975dff18af9c7b5"),
    ("response-contract", 323, "a4aa56d21bec064c807d4c2d5813f807cc87d083fdf5c85564f4417114970b97"),
    ("missing-system", 1_385, "ad8b87b853df94b0783b764760787f9fb415e6688a80e1830ff236cfed8963aa"),
    ("empty-tools", 1_385, "3a6064e044c1d42cd98f53e11869d172129a6e5a5d2bb93810ae319c4332855a"),
    (
        "date-sensitive-default",
        1_385,
        "28cd715c4e56ac058a7ae2b4eb780cf1a59c19a09ed656ade675a02dde2b1ae4",
    ),
)


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12c_implementation_review()
    assert document == build_track12c_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert document["reviewDate"] == REVIEW_DATE
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == VERDICT
    assert document["sessionId"] == "intelligence-track-12c"
    assert document["repository"] == "HuggingFaceTB/SmolLM3-3B-ONNX"
    assert document["revision"] == "583cadea149c60c0a737786f61ace5775e165d99"
    assert document["precision"] == "q4"
    assert document["artifactFormat"] == "onnx"
    assert document["renderingProtocolDisposition"] == "patchpilot-rendering-protocol-adopted"
    assert document["protocolVersion"] == "patchpilot-rendering-protocol-1.0.0"
    assert document["protocolDigest"] == (
        "0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd"
    )
    assert document["canonicalTemplateSelected"] is True
    assert document["clockPolicyAdopted"] is True
    assert document["reasoningModeFixed"] is True
    assert document["protocolIdentitySealed"] is True
    assert document["acquisitionPlanningReadiness"] == (
        "controlled-acquisition-planning-authorized-in-principle"
    )
    assert document["acquisitionPlanningAuthorized"] is False
    assert document["acquisitionPlanCreated"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["acquisitionAuthorized"] is False
    assert document["payloadTransferAuthorized"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    template = document["canonicalTemplate"]
    assert template["source"] == "pinned standalone chat_template.jinja"
    assert template["path"] == "candidates/discovery/pinned-standalone-chat-template.jinja"
    assert template["bytes"] == 5_575
    assert template["sha256"] == "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec"
    assert template["precedence"] == "patchpilot-standalone-first"
    assert template["precedenceAuthority"] == "PatchPilot policy"
    assert template["publisherIntentClaimed"] is False
    assert template["publisherPrecedenceEstablished"] is False
    assert template["adoptedAsUnmodifiedPublisherProtocol"] is False
    assert template["normalizationPerformed"] is False
    assert template["whitespaceCollapse"] == "prohibited"
    assert template["crlfConversion"] == "prohibited"
    embedded = document["embeddedTemplate"]
    assert embedded["bytes"] == 5_573
    assert embedded["sha256"] == "253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184"
    assert embedded["difference"] == "standalone inserts 0x20 0x20 at offset 1229"
    assert embedded["renderedDifference"] == "none"
    assert embedded["track12bCanonicalTemplateSelected"] is False
    assert embedded["track12bProtocolIdentitySealed"] is False
    clock = document["adoptedClock"]
    assert clock["policy"] == "fixed-render-clock-1.0.0"
    assert clock["fixedInstant"] == "2026-01-01T00:00:00Z"
    assert clock["timezone"] == "UTC"
    assert clock["locale"] == "C"
    assert clock["approvedFormat"] == "%d %B %Y"
    assert clock["renderedValue"] == "01 January 2026"
    assert clock["hostClockFallback"] is False
    assert clock["hostTimezoneFallback"] is False
    assert clock["hostLocaleFallback"] is False
    assert clock["absentClock"] == "clock-denied"
    assert clock["unapprovedFormat"] == "clock-format-denied"
    assert clock["nonUtcOrNonCLocale"] == "host-clock"
    assert clock["preservesUnmodifiedPublisherSemantics"] is False
    assert clock["patchpilotControlledProtocol"] is True
    mode = document["reasoningMode"]
    assert mode["authorizedMode"] == "/no_think"
    assert mode["enableThinking"] is False
    assert mode["publisherDefault"] == "/think"
    assert mode["publisherDefaultRemainsRecordedFact"] is True
    assert mode["ordinarySystemOverride"] == "prohibited"
    assert mode["omittedOrUnfixedMode"] == "unfixed-mode"
    assert mode["thinkRequest"] == "think-mode"
    assert mode["systemOverride"] == "system-override"
    assert mode["systemOverrideFixture"] == "rendering-regression-only"
    assert "chain-of-thought-like material" in mode["productRationale"]
    renderer = document["rendererContract"]
    assert renderer["module"] == "patchpilot_intelligence_evals.bounded_template_renderer"
    assert renderer["contractVersion"] == "bounded-renderer-contract-1.0.0"
    assert renderer["sourceSha256"] == (
        "a4c9d4eabab4a06558d512b5f2959be80f2c06e2f98f8a360b562f8787e90237"
    )
    assert renderer["supportedSubsetIdentity"] == (
        "6270a4391164bc456390701ebf460db0da2929ce928781b58998cde84534901f"
    )
    assert renderer["approvedGlobals"] == [
        "add_generation_prompt",
        "enable_thinking",
        "messages",
        "namespace",
        "strftime_now",
        "tools",
    ]
    assert renderer["approvedFilter"] == "tojson"
    assert renderer["undefinedNamesInConditionals"] is False
    assert renderer["undefinedInterpolation"] == "rendering-failure"
    assert renderer["unsupportedInclude"] == "unsupported-template-language"
    assert renderer["filesystemAccess"] is False
    assert renderer["environmentAccess"] is False
    assert renderer["networkAccess"] is False
    assert renderer["subprocessAccess"] is False
    assert renderer["importAccess"] is False
    assert renderer["reflectionAccess"] is False
    assert renderer["hostClockAccess"] is False
    assert renderer["arbitraryJinjaEquivalence"] is False
    assert renderer["transformersEquivalence"] is False
    tokens = document["tokenAndPadding"]
    assert tokens["eosId"] == 128_012
    assert tokens["eosToken"] == "<|im_end|>"
    assert tokens["eosAuthority"] == "authoritative"
    assert tokens["bosId"] == 128_000
    assert tokens["bosToken"] == "<|begin_of_text|>"
    assert tokens["bosPrependBehavior"] == "unresolved"
    assert tokens["bosInjected"] is False
    assert tokens["batchSize"] == 1
    assert tokens["attentionMask"] == "all-ones"
    assert tokens["padPositions"] == "none"
    assert tokens["padIdWritten"] is False
    assert tokens["generalPaddingAuthority"] == "unresolved"
    assert tokens["paddingSide"] == "unresolved"
    assert tokens["eosAsPad"] == "not-adopted"
    assert tokens["inventedMapping"] is False
    assert tokens["graphInterfaceConfirmed"] is False
    assert tokens["tokenLevelProof"] is False
    assert tokens["runtimeVerification"] is False
    residuals = document["residuals"]
    assert residuals["ids"] == [
        "bos-prepend",
        "general-padding",
        "graph-interface-load-proof",
        "token-level-equivalence",
    ]
    assert residuals["explicit"] is True
    assert residuals["blockBatchSizeOnePlanPreparation"] is False
    assert residuals["blockBroaderBatching"] is True
    assert residuals["blockProductionClaims"] is True
    evidence = document["fixtureEvidence"]
    assert evidence["fixtureCount"] == 12
    assert evidence["allTrack12bDigestsReproduced"] is True
    assert evidence["embeddedAndStandaloneByteIdentical"] is True
    assert evidence["role"] == "rendering-regression-only"
    assert evidence["tokenLevelEquivalenceEstablished"] is False
    assert evidence["modelBehaviorEstablished"] is False
    assert evidence["responseSchemaComplianceEstablished"] is False
    observed = [
        (row["fixtureId"], row["outputBytes"], row["outputSha256"]) for row in evidence["fixtures"]
    ]
    assert tuple(observed) == _FIXTURES
    response = document["responseContract"]
    assert response["governanceDigest"] == (
        "d919a7b13e7963131d3a609f33bd67ed5868203bf9fc48d8872ce4ec91d6ffab"
    )
    assert response["outputSchemaDigest"] == (
        "65bee47e19f1304f668b21dfddc34174dbdcb111d6d14ebdfd0757957d8c3b58"
    )
    assert response["empiricalScreenStillRequired"] is True
    assert response["sixOfSixPassRule"] == "unchanged"
    assert response["oneAttributedCandidateOutputFailure"] == "mandatory-failure"
    boundary = document["acquisitionBoundary"]
    assert boundary["laterAcquisitionPlanSession"] == "authorized-in-principle"
    assert boundary["acquisitionPlanningAuthorized"] is False
    assert boundary["acquisitionPlanCreated"] is False
    assert boundary["planDigest"] == "not-issued"
    assert boundary["operatorApproval"] == "not-issued"
    assert boundary["payloadTransfer"] == "unauthorized"
    assert boundary["graphLoad"] == "unauthorized"
    assert boundary["modelSession"] == "unauthorized"
    assert boundary["inference"] == "unauthorized"
    assert boundary["candidateSelection"] is False
    assert boundary["productionUse"] is False
    changed = dict(document)
    changed["verdict"] = "CHANGED"
    assert review_digest(changed) != document["reviewDigest"]
    identity = load_patchpilot_protocol_rendering_identity()
    assert protocol_digest(identity["protocolInputs"]) == document["protocolDigest"]
    mutated = json.loads(canonical_dumps(identity["protocolInputs"]))
    mutated["template"]["bytes"] = 5_573
    assert protocol_digest(mutated) != document["protocolDigest"]
    historical = load_protocol_rendering_identity()
    assert historical["canonicalTemplateSelected"] is False
    assert historical["protocolIdentitySealed"] is False
    historical_readiness = load_template_readiness_decision()
    assert historical_readiness["disposition"] == "protocol-override-review-required"
    assert historical_readiness["acquisitionPlanningAuthorized"] is False
    assert "track12c-implementation-review-validation" in VALIDATION
    assert all("execute" not in name for name in VALIDATION)
