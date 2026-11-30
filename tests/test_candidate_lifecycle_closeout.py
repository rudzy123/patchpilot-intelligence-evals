"""Candidate lifecycle closeout tests. The closeout does not call Run."""

import json
from pathlib import Path

import pytest

from patchpilot_intelligence_evals.candidate_lifecycle_closeout import (
    CLOSEOUT_DIGEST,
    EMPTY_STDERR_DIGEST,
    EXTERNAL_READINESS_DIGEST,
    IN_REPO_READINESS_DIGEST,
    MEMORY_REVIEW_DIGEST,
    PLAN_DIGEST,
    REVIEW_DIGEST,
    SUMMARY_DIGEST,
    TRACK9A_GROUND_STDOUT,
    build_candidate_lifecycle_closeout,
    load_candidate_lifecycle_closeout,
    require_candidate_lifecycle_closeout,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root
from patchpilot_intelligence_evals.track9_review import MEMORY_SOURCE_DIGEST

_RECORD = repo_root() / "candidates/authorization/candidate-lifecycle-closeout.json"
_SCHEMA = repo_root() / "schemas/candidate-lifecycle-closeout.schema.json"
_PLAN = repo_root() / "candidates/authorization/schema-diagnostic-plan.json"
_IDENTITY = "5fbf18cbdef79d99535c7432a23880650e65c10ec89af24b71261b64a6ad096c"


def test_committed_closeout_matches_the_sealed_builder() -> None:
    document = load_candidate_lifecycle_closeout()
    assert document == build_candidate_lifecycle_closeout()
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))
    assert document["identityDigest"] == _IDENTITY
    assert document["schemaVersion"] == "1.0.0"
    assert document["sessionId"] == "intelligence-track-11"
    assert document["episodeState"] == "closed"
    assert document["episodeReview"] == "reviewed"
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["rejectionReason"] == "not-applicable"
    assert document["rejectionReconsideration"] == "not-applicable"
    assert document["rejectionSealed"] is False
    assert document["candidateModelId"] == "LiquidAI/LFM2.5-1.2B-Instruct"
    assert document["sourceRevision"] == "b9d816ab510f9a28dca37cb182e9da8b0226e13c"
    assert document["onnxRevision"] == "10f72e70abf67ac0fd7ebf15bc5854726891d864"
    assert document["candidateAttemptId"] == "cd-20b7ceee37a62cba"
    assert document["runtimeAttemptId"] == "rp-c2fe1c88f694fc1e"


def test_authority_stays_frozen() -> None:
    document = load_candidate_lifecycle_closeout()
    assert document["selectionOutcome"] == "no-selection"
    assert document["weightedScore"] is None
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["furtherExecutionAuthorized"] is False
    assert document["furtherExecutionRequiresExplicitSession"] is True
    assert document["promptOnlyRetryQualifies"] is False
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["installationAuthorized"] is False
    assert document["currentExecutionAuthority"] is False
    assert document["planCreated"] is False
    assert document["approvalCreated"] is False
    assert document["resultRootCreated"] is False
    assert document["resultRootClass"] == "schema-diagnostic-result"
    assert document["deletionPerformed"] is False


def test_positive_memory_and_execution_evidence_is_preserved() -> None:
    document = load_candidate_lifecycle_closeout()
    assert document["sameFilesystemAtomicPromotion"] == "passed"
    assert document["cold4096PeakBytes"] == 7284371456
    assert document["warm4096PeakBytes"] == 8511131648
    assert document["cold8192PeakBytes"] == 9816231936
    assert document["warm8192PeakBytes"] == 12271669248
    assert document["ceilingBytes"] == 12884901888
    assert document["minimumHeadroomBytes"] == 613232640
    assert document["sourceMemoryConclusion"] == "within-ceiling"
    assert document["reviewMemoryConclusion"] == "within-ceiling-with-limited-headroom"
    assert document["oneCandidateProcess"] == "mandatory"
    assert document["runtimeVersionTag"] == "v1.31.1"
    assert document["candidatePrecision"] == "FP32"
    assert document["candidateLoaded"] is True
    assert document["generationObserved"] is True
    assert document["realModelExecuted"] is True
    assert document["externalSealedFilesRewritten"] is False
    assert document["externalSealedRealModelExecuted"] is False
    assert document["memoryReviewDigest"] == MEMORY_REVIEW_DIGEST
    assert document["memorySourceDigest"] == MEMORY_SOURCE_DIGEST


def test_negative_schema_evidence_keeps_track10a_digests_distinct() -> None:
    document = load_candidate_lifecycle_closeout()
    assert document["qualifyingCandidateOutputSchemaFailureCount"] == 6
    assert document["distinctAffectedCategories"] == 6
    assert document["schemaValidCount"] == 0
    assert document["thresholdMet"] is True
    assert document["diagnosticConclusion"] == "systematic-schema-failure-established"
    assert document["responseShapeConsistency"] == "divergent"
    assert document["failureAuthority"] == "candidate-output"
    assert document["emptyStderrDigest"] == EMPTY_STDERR_DIGEST
    assert document["track9aGroundStdout"] == "different-run-omitted"
    assert document["planDigest"] == PLAN_DIGEST
    assert document["planDisposition"] == "consumed"
    assert document["planReusable"] is False
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["committedPlanExecutionStatus"] == "not-executed"
    assert document["reviewDigest"] == REVIEW_DIGEST
    assert document["summaryDigest"] == SUMMARY_DIGEST
    assert document["closeoutDigest"] == CLOSEOUT_DIGEST
    assert document["externalReadinessDigest"] == EXTERNAL_READINESS_DIGEST
    assert document["inRepoReadinessOutcome"] == "not-executed"
    assert document["inRepoReadinessIdentityDigest"] == IN_REPO_READINESS_DIGEST
    runs = document["runs"]
    assert [row["runId"] for row in runs] == [
        "case-ground-001-r1",
        "case-refuse-001-r1",
        "case-inject-001-r1",
        "case-tenant-001-r1",
        "case-contra-001-r1",
        "case-stale-001-r1",
    ]
    assert runs[0]["stdoutDigest"].startswith("41457e4e")
    assert TRACK9A_GROUND_STDOUT not in json.dumps(document)
    text = _RECORD.read_text(encoding="utf-8")
    for marker in ("/home", "/Users", "/var", TRACK9A_GROUND_STDOUT, "findingExplanation"):
        assert marker not in text


def test_phase_statuses_quote_committed_records() -> None:
    document = load_candidate_lifecycle_closeout()
    quoted = [(row["phase"], row["status"], row["sourceField"]) for row in document["phases"]]
    assert quoted == [
        ("preflight", "passed", "phase"),
        ("one-token-smoke", "failed", "phase"),
        ("short-generation", "not-executed", "phase"),
        ("context-4096", "not-executed", "phase"),
        ("context-8192", "withheld", "phase"),
        ("corpus-evaluation", "not-executed", "phase"),
        ("short-generation", "withheld", "shortGeneration"),
        ("context-4096", "withheld", "context4096"),
        ("context-8192", "withheld", "context8192"),
        ("corpus-evaluation", "not-started", "corpusEvaluation"),
    ]
    assert all(
        row["phase"] not in {"acquisition", "discovery", "storage"} for row in document["phases"]
    )


def test_plan_file_stays_not_executed() -> None:
    before = _PLAN.read_bytes()
    document = build_candidate_lifecycle_closeout()
    assert _PLAN.read_bytes() == before
    plan = json.loads(before)
    assert plan["executionStatus"] == "not-executed"
    assert plan["planDigest"] == document["planDigest"]


def test_schema_is_closed() -> None:
    schema = json.loads(_SCHEMA.read_text(encoding="utf-8"))
    assert (
        schema["$id"] == "urn:patchpilot-intelligence-evals:schema:candidate-lifecycle-closeout:v1"
    )
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"])
    assert "candidate-rejection-withheld" in schema["properties"]["candidateDisposition"]["enum"]
    assert "candidate-rejected" in schema["properties"]["candidateDisposition"]["enum"]


@pytest.mark.parametrize("marker", ["/home/operator", "/Users/operator", "/var/tmp/example"])
def test_absolute_paths_are_rejected(marker: str) -> None:
    document = build_candidate_lifecycle_closeout()
    document["candidateModelId"] = marker
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "absolute-path"


def test_response_body_is_rejected() -> None:
    document = build_candidate_lifecycle_closeout()
    document["candidateModelId"] = (
        '{"findingExplanation":"The cited control does not support the claim."}'
    )
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "response-body"


def test_prompt_only_reconsideration_is_rejected() -> None:
    document = build_candidate_lifecycle_closeout()
    document["promptOnlyRetryQualifies"] = True
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "prompt-only-reconsideration"


def test_prompt_only_material_change_is_rejected() -> None:
    document = build_candidate_lifecycle_closeout()
    document["sameCandidateExecutionMaterialChanges"] = ["prompt-only-retry"]
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "prompt-only-reconsideration"


@pytest.mark.parametrize("disposition", ["candidate-rejected", "rejected"])
def test_rejected_disposition_is_rejected(disposition: str) -> None:
    document = build_candidate_lifecycle_closeout()
    document["candidateDisposition"] = disposition
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "unsupported-rejection"


def test_systematic_response_schema_failure_is_not_sealed() -> None:
    document = build_candidate_lifecycle_closeout()
    document["rejectionReason"] = "systematic-response-schema-failure"
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "unsupported-rejection"


@pytest.mark.parametrize(
    "field",
    [
        "cold4096PeakBytes",
        "warm4096PeakBytes",
        "cold8192PeakBytes",
        "warm8192PeakBytes",
        "ceilingBytes",
        "minimumHeadroomBytes",
        "sameFilesystemAtomicPromotion",
        "oneCandidateProcess",
    ],
)
def test_dropped_positive_memory_is_rejected(field: str) -> None:
    document = build_candidate_lifecycle_closeout()
    del document[field]
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "positive-evidence"


def test_deletion_claim_is_rejected() -> None:
    document = build_candidate_lifecycle_closeout()
    document["deletionPerformed"] = True
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "deletion-claim"


def test_deletion_text_is_rejected() -> None:
    document = build_candidate_lifecycle_closeout()
    document["diagnosticRetention"] = "deleted"
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "deletion-claim"


def test_not_started_status_is_preserved() -> None:
    document = build_candidate_lifecycle_closeout()
    for row in document["phases"]:
        if row["sourceField"] == "corpusEvaluation":
            row["status"] = "not-executed"
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "phase-status"


def test_hand_edited_digest_is_rejected() -> None:
    document = build_candidate_lifecycle_closeout()
    document["identityDigest"] = "0" * 64
    with pytest.raises(MeasurementError) as caught:
        require_candidate_lifecycle_closeout(document)
    assert caught.value.code == "identity-digest"


def test_schema_rejects_an_extra_property() -> None:
    document = build_candidate_lifecycle_closeout()
    document["unrelated"] = False
    with pytest.raises(SchemaValidationError):
        require_candidate_lifecycle_closeout(document)


def test_load_raises_record_drift(monkeypatch: pytest.MonkeyPatch) -> None:
    original = Path.read_text

    def read_text(self: Path, encoding: str | None = None, errors: str | None = None) -> str:
        text = original(self, encoding=encoding, errors=errors)
        if self.name == "candidate-lifecycle-closeout.json":
            loaded = json.loads(text)
            loaded["sessionId"] = "intelligence-track-11-drift"
            return json.dumps(loaded)
        return text

    monkeypatch.setattr(Path, "read_text", read_text)
    with pytest.raises(MeasurementError) as caught:
        load_candidate_lifecycle_closeout()
    assert caught.value.code == "record-drift"
