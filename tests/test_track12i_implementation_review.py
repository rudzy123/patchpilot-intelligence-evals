"""Track 12I implementation-review tests. The review does not transfer a payload."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_path_decision import load_decision, load_landscape
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12h_implementation_review import (
    load_track12h_implementation_review,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    COMPARISON_DIGEST,
    DECISION,
    DECISION_DIGEST,
    LANDSCAPE_DIGEST,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    REVIEW_STATUS,
    SCHEMA_NAME,
    TRACK12H_REVIEW_DIGEST,
    VERDICT,
    build_track12i_implementation_review,
    load_track12i_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12i_review_cli import VALIDATION


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12i_implementation_review()
    decision = load_decision()
    landscape = load_landscape()
    historical = load_track12h_implementation_review()
    assert document == build_track12i_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert document["reviewDate"] == REVIEW_DATE == "2026-12-08"
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == REVIEW_STATUS == "accepted-by-principal-systems-architect"
    assert document["sessionId"] == "intelligence-track-12i"
    assert document["verdict"] == VERDICT == "WAIT FOR EXACT RUNTIME RESTORATION"
    assert document["runtimePathDecision"] == DECISION == "wait-for-exact-runtime-restoration"
    assert document["restorationObserved"] is True
    assert document["furtherWaitingRequired"] is False
    assert document["preservedRuntime"] == "v1.31.1"
    assert document["selectedReplacementRuntime"] == "not-selected"
    assert document["runtimeQualificationAuthorized"] is False
    assert document["operatorApproval"] == "not-issued"
    assert document["attemptId"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["acquisitionPlanCreated"] is False
    assert document["candidateExecuted"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["archiveBodyBytesAccepted"] == 0
    assert document["candidatePayloadBytesAccepted"] == 0
    assert document["payloadBytesTransferred"] == 0
    assert document["boundedRangeRequestPerformed"] is False
    assert document["historicalRecordsModified"] is False
    assert document["evidenceRecordsRewritten"] is False
    assert document["evidenceReviewStatus"] == "pending-principal-architect-review"
    assert decision["reviewStatus"] == "pending-principal-architect-review"
    assert landscape["reviewStatus"] == "pending-principal-architect-review"
    token = document["decisionToken"]
    assert token["name"] == DECISION
    assert token["verdict"] == VERDICT
    assert token["restorationObserved"] is True
    assert token["furtherWaitingRequired"] is False
    assert token["passiveWaiting"] is False
    assert token["nextStep"] == "official-source-authority-confirmation"
    assert "sealed decision-token name" in token["statement"]
    assert "not passive waiting" in token["statement"]
    restored = document["restoredRuntime"]
    pin = landscape["releases"][0]
    assert restored["repository"] == "microsoft/onnxruntime"
    assert restored["tag"] == "v1.31.1"
    assert restored["releaseId"] == pin["releaseId"] == 424667771
    assert restored["tagCommit"] == pin["tagCommitSha"]
    assert restored["tagCommit"] == "6af1a932e2286d5c58166085d24c68783033edee"
    assert restored["asset"] == pin["asset"]["name"] == "onnxruntime-linux-x64-1.31.1.tgz"
    assert restored["assetId"] == pin["asset"]["id"] == 679207935
    assert restored["size"] == pin["asset"]["size"] == 11_413_655
    assert restored["officialDigest"] == pin["asset"]["digest"]
    assert restored["digestStatus"] == "matches-sealed-archive"
    assert restored["state"] == "uploaded"
    assert restored["draft"] is False
    assert restored["prerelease"] is False
    assert restored["releaseImmutable"] is False
    assert restored["restorationObservationDate"] == "2026-12-08"
    assert restored["payloadBodyBytesAccepted"] == 0
    assert restored["boundedRangeRequest"] is False
    assert restored["revalidationBeforeSourceAuthority"]["required"] is True
    historical_review = document["historicalTrack12h"]
    assert historical_review["historicalVerdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
    assert historical_review["historicalObservationDate"] == "2026-12-05"
    assert historical_review["historicalRecordsModified"] is False
    assert historical_review["restorationIsNewProspectiveEvidence"] is True
    assert historical_review["historicalObservationRemainsCorrect"] is True
    assert "does not make the 2026-12-05 observation incorrect" in historical_review["statement"]
    assert historical_review["releaseMetadataDigest"] == decision["baseline"]["metadataDigest"]
    assert historical_review["routePolicyDigest"] == decision["baseline"]["routePolicyDigest"]
    assert (
        historical_review["sourceAuthorityDigest"] == decision["baseline"]["sourceAuthorityDigest"]
    )
    assert (
        historical_review["checkpointDispositionDigest"]
        == decision["baseline"]["dispositionDigest"]
    )
    assert (
        historical_review["track12hReviewDigest"]
        == historical["reviewDigest"]
        == (TRACK12H_REVIEW_DIGEST)
    )
    assert historical["verdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
    summary = document["landscape"]
    assert summary["releasesAnalyzed"] == 3
    assert summary["maximumAllowed"] == 5
    assert summary["responseBodiesRetained"] is False
    assert summary["payloadBytesAccepted"] == 0
    assert document["landscapeDigest"] == landscape["landscapeDigest"] == LANDSCAPE_DIGEST
    assert [item["tag"] for item in summary["releases"]] == ["v1.31.1", "v1.32.0", "v1.31.0"]
    assert summary["releases"][0]["selected"] == "preserved-exact-runtime"
    assert summary["releases"][0]["role"] == "preserved-contract"
    assert summary["releases"][1]["selected"] is False
    assert summary["releases"][1]["role"] == "replacement-candidate"
    assert summary["releases"][1]["officialDigest"] == landscape["releases"][1]["asset"]["digest"]
    assert summary["releases"][2]["selected"] is False
    assert summary["releases"][2]["role"] == "predecessor-baseline"
    assert "officialDigest" not in summary["releases"][2]
    compatibility = document["compatibility"]
    assert compatibility["officialBackwardCompatibilityPolicy"] == "evidence-in-principle"
    assert compatibility["antecedentGraphPreviouslyWorked"] == "unmet"
    assert compatibility["graphOpset"] == "unresolved"
    assert compatibility["graphQuantizationOperators"] == "unresolved"
    assert compatibility["externalDataBehavior"] == "unresolved"
    assert compatibility["matMulNBitsPresence"] == "unobserved"
    assert compatibility["exactCpuPackageComposition"] == "uninspected"
    assert compatibility["sessionLoad"] == "unobserved"
    assert compatibility["runtimeClassification"] == "plausible-requires-load-proof"
    assert compatibility["graphInspectionAndNoRunLoadProof"] == "still-mandatory"
    assert compatibility["availabilityEstablishesCompatibility"] is False
    comparison = document["comparison"]
    assert document["comparisonDigest"] == decision["comparisonDigest"] == COMPARISON_DIGEST
    assert document["decisionDigest"] == decision["decisionDigest"] == DECISION_DIGEST
    assert comparison["mandatoryFailureOverride"] is False
    assert comparison["tieOccurred"] is False
    assert comparison["tieRule"] == decision["comparison"]["tieRule"]
    assert comparison["tieBreakers"] == [
        "higher-total",
        "official-artifact-availability",
        "compatibility-confidence",
        "preserved-exact-runtime",
        "new-runtime",
        "discovery",
    ]
    assert comparison["weights"] == decision["comparison"]["weights"]
    assert [item["decision"] for item in comparison["paths"]] == [
        "wait-for-exact-runtime-restoration",
        "qualify-new-runtime-for-smollm3",
        "reopen-candidate-discovery",
    ]
    expected_scores = (85, 54, 16)
    for path, score in zip(comparison["paths"], expected_scores, strict=True):
        sealed_scores = decision["comparison"]["scores"][path["decision"]]
        assert path["criterionScores"] == sealed_scores
        assert path["pathScore"] == score
        assert path["pathScore"] == decision["comparison"]["totals"][path["decision"]]
        assert sum(path["criterionScores"].values()) == path["pathScore"]
        assert path["eligible"] is True
        assert path["mandatoryFailures"] == []
    assert comparison["paths"][0]["selected"] is True
    assert comparison["paths"][1]["selected"] is False
    assert comparison["paths"][2]["selected"] is False
    session = document["nextSession"]
    assert session["sessionId"] == "future-v1311-source-authority-confirmation"
    assert session["authority"] == "metadata-confirmation-only"
    assert session["qualifiesReplacementRuntime"] is False
    assert "release-by-tag-returns-200" in session["acceptance"]
    assert "exact-cpu-asset-is-unique" in session["acceptance"]
    assert session["stopOn"] == ["identity-divergence", "duplicate-or-missing-cpu-asset"]
    deferred = document["deferredWork"]
    assert deferred["acquisitionAndNoRunProofArePrerequisites"] is True
    assert "graph-inspection" in deferred["requiredBeforeTheSixRunScreen"]
    assert "no-run-load-proof" in deferred["requiredBeforeTheSixRunScreen"]
    assert "fresh-runtime-and-candidate-transfer" in deferred["requiredBeforeTheSixRunScreen"]
    assert "mandatory-six-run-screen" in deferred["requiredBeforeTheSixRunScreen"]
    assert "weighted-candidate-scoring" in deferred["deferredUntilTheScreenPasses"]
    assert "production-use" in deferred["deferredUntilTheScreenPasses"]
    assert "graph-inspection" not in deferred["deferredUntilTheScreenPasses"]
    assert "no-run-load-proof" not in deferred["deferredUntilTheScreenPasses"]
    changed = dict(document)
    changed["verdict"] = "CHANGED"
    assert review_digest(changed) != document["reviewDigest"]
    assert (
        sha256_text(
            canonical_dumps(
                {key: value for key, value in document.items() if key != "reviewDigest"}
            )
        )
        == document["reviewDigest"]
    )
    assert VALIDATION == ("track12i-implementation-review-validation",)
    assert all("execute" not in name for name in VALIDATION)
    record = (repo_root() / "docs/execution-records/intelligence-track-12i.md").read_text(
        encoding="utf-8"
    )
    narrative = (repo_root() / "docs/provenance/track12i-implementation-review.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] in record
    assert document["reviewDigest"] in narrative
    assert "accepted-by-principal-systems-architect" in record
    assert "accepted-by-principal-systems-architect" in narrative
    assert "WAIT FOR EXACT RUNTIME RESTORATION" in record
    assert "WAIT FOR EXACT RUNTIME RESTORATION" in narrative
    assert "review_digest" in narrative
    assert "sealed decision-token name" in narrative
    assert "does not make the 2026-12-05 observation incorrect" in narrative
    bad = "Explicitly deferred until the six-run screen: replacement acquisition plan"
    assert bad not in record
    assert bad not in narrative
    assert "prerequisites to reaching the six-run screen" in record
    assert "prerequisites to reaching the six-run screen" in narrative
    rendered = json.loads(canonical_dumps(document))
    assert rendered["verdict"] == "WAIT FOR EXACT RUNTIME RESTORATION"
