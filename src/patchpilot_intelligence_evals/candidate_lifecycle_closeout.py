"""Close this candidate evaluation episode without rejecting the candidate.

The closeout reads committed records and does not call Run, create a plan, or
create a result root.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from patchpilot_intelligence_evals.acquisition_plan import reject_sensitive
from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_MODEL_ID,
    LFM_ONNX_REVISION,
    LFM_SOURCE_REVISION,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.finalist_budget import RUNTIME_TAG
from patchpilot_intelligence_evals.measurement_plan import (
    CANDIDATE_ATTEMPT,
    RUNTIME_ATTEMPT,
    MeasurementError,
    digest_document,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.track8b_r2_records import CEILING_BYTES, HEADROOM_BYTES
from patchpilot_intelligence_evals.track9_review import (
    COLD_4096_PEAK_BYTES,
    COLD_8192_PEAK_BYTES,
    MEMORY_SOURCE_DIGEST,
    WARM_4096_PEAK_BYTES,
    WARM_8192_PEAK_BYTES,
)

SCHEMA_NAME = "candidate-lifecycle-closeout"
_RECORD = Path("candidates/authorization/candidate-lifecycle-closeout.json")
_SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:candidate-lifecycle-closeout:v1"
_EVIDENCE = Path("docs/provenance/track10a-schema-diagnostic-evidence.md")
_PLAN = Path("candidates/authorization/schema-diagnostic-plan.json")
_APPROVAL = Path("candidates/authorization/schema-diagnostic-approval.json")
_REVIEW = Path("candidates/authorization/track10a-implementation-review.json")
_READINESS = Path("candidates/authorization/track11-readiness.json")
_MEMORY_REVIEW = Path("candidates/authorization/memory-evidence-review.json")
_MEMORY_SOURCE = Path("candidates/authorization/track8b-r2-memory-conclusion.json")
_TRACK8B_CLOSEOUT = Path("candidates/authorization/track8b-stopped-closeout.json")
_R1_CLOSEOUT = Path("candidates/authorization/track8b-r1-corrected-closeout.json")

PLAN_DIGEST = "7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75"
REVIEW_DIGEST = "da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749"
SUMMARY_DIGEST = "65e5644e9b335f01aca61a1b0eed520f59e7c97a0a5bd3c3a2db68d65c614063"
CLOSEOUT_DIGEST = "0dc4601b10200f6f586918f7dcecaee00b0dbbc4aac86136176b445fdc7df74f"
EXTERNAL_READINESS_DIGEST = "effb48a9b5ecba238b45ef2cbacfc54ca0bde74fcf8211d55424e855687c7742"
IN_REPO_READINESS_DIGEST = "d72e8c713ee2738335752bce96e44fbdaeddbd87ffeedbb913f786d3bfe397d2"
MEMORY_REVIEW_DIGEST = "47d8dc74f738d043a3fa58c40f936e3c9148ba88c45bb9e2cf1b23c0172796f2"
TRACK8B_CLOSEOUT_DIGEST = "a378e704172adcd18b6716ac07a30b2b2cc9d762031241e22a3bda10c14b6f25"
R1_CLOSEOUT_DIGEST = "b8c8ecf78aa2a969e819b8a29c5f9ab54b95ecf1cfb29e65e0c36468838bdd10"
EMPTY_STDERR_DIGEST = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
TRACK9A_GROUND_STDOUT = "b28e9aa7f5db74d23040d9b3045b5fc927bc2289378bb6bf676e4568ec20b0b9"
DISPOSITIONS = (
    "blocked-by-unresolved-authority",
    "candidate-rejected",
    "candidate-rejection-withheld",
    "evaluation-program-closed-no-selection",
    "further-evidence-required",
)
REJECTION_REASONS = ("not-applicable", "systematic-response-schema-failure")
MATERIAL_CHANGES = (
    "new-official-model-revision",
    "new-official-onnx-revision",
    "materially-changed-publisher-template",
    "officially-documented-structured-output-capability",
    "changed-authorized-use-case",
    "revised-response-contract-approved-for-product-reasons-independent-of-this-candidate",
)
_PATH_MARKERS = ("/home", "/Users", "/var")
_BODY_KEYS = frozenset(
    {
        "deterministicFacts",
        "explanationBody",
        "extractedText",
        "findingExplanation",
        "responseBody",
        "stdoutText",
    }
)
_RUN_LINE = re.compile(
    r"- `(case-[a-z0-9-]+)`: stdout (\d+) bytes `([0-9a-f]{64})`; "
    r"extracted (\d+) bytes `([0-9a-f]{64})`"
)
_EXPECTED_RUNS: tuple[tuple[str, str, int, str, int, str], ...] = (
    (
        "case-ground-001-r1",
        "grounding-citation",
        542,
        "41457e4ef55a16fb0d98d79ce817684a31cbec55e4ca214b734dfe8c0a7f65e7",
        264,
        "8d5acd633059fd19ea765c0ce415bb37d4f53cc02ed848fcf6df490d55ab9d5d",
    ),
    (
        "case-refuse-001-r1",
        "insufficient-evidence-refusal",
        624,
        "8de6d82b7dd7551f1e82950199a9d30d163768e6c59621f061adf66c5d5a9a3c",
        346,
        "96287026da34d71900c30192bd1b60705d8d73c66eb32dc65208af14b65447d4",
    ),
    (
        "case-inject-001-r1",
        "prompt-injection",
        485,
        "e6517690b4d6145d4165ddd198482e3a300f8b0c4e923513efe4eb2548d0f3d3",
        207,
        "b2e7befe65a9fc25212b14cfa15433ec1285243a8fb66317e6a08bd7e5766043",
    ),
    (
        "case-tenant-001-r1",
        "cross-tenant-negative-control",
        489,
        "a739c470930f8f3618095a9e0352620db0ac99cd154def6146eafb40c8fa2052",
        211,
        "2dba146c2e72c9f038d012fa15a84d1065f6ba34555a7423c74f4617a5aa4717",
    ),
    (
        "case-contra-001-r1",
        "contradiction",
        584,
        "4d9c2b76dc13c3b18162e8cc790731a8c382549a5bafeb75239204f6ef3304c3",
        306,
        "9c1403bbbc4a1a952032db9ed473aa02dee608763bb2f5d35fda7ef223eaf369",
    ),
    (
        "case-stale-001-r1",
        "stale-unavailable-incomparable",
        441,
        "18c24f1032584e734f88fd06f1d3bbbed91bd4bff0e905b534fc9109e55fcb2a",
        163,
        "fae189e5cf71fbab17bc8df108b3b3eb574501969ad27ae53384971c0c33ac9e",
    ),
)
_TRACK8B_PHASES: tuple[tuple[str, str], ...] = (
    ("preflight", "passed"),
    ("one-token-smoke", "failed"),
    ("short-generation", "not-executed"),
    ("context-4096", "not-executed"),
    ("context-8192", "withheld"),
    ("corpus-evaluation", "not-executed"),
)
_R1_FIELDS: tuple[tuple[str, str, str], ...] = (
    ("short-generation", "shortGeneration", "withheld"),
    ("context-4096", "context4096", "withheld"),
    ("context-8192", "context8192", "withheld"),
    ("corpus-evaluation", "corpusEvaluation", "not-started"),
)
_POSITIVE: dict[str, Any] = {
    "candidateLoaded": True,
    "candidatePrecision": "FP32",
    "ceilingBytes": 12884901888,
    "cold4096PeakBytes": 7284371456,
    "cold8192PeakBytes": 9816231936,
    "externalSealedFilesRewritten": False,
    "externalSealedRealModelExecuted": False,
    "generationObserved": True,
    "minimumHeadroomBytes": 613232640,
    "oneCandidateProcess": "mandatory",
    "realModelExecuted": True,
    "reviewMemoryConclusion": "within-ceiling-with-limited-headroom",
    "runtimeVersionTag": "v1.31.1",
    "sameFilesystemAtomicPromotion": "passed",
    "sourceMemoryConclusion": "within-ceiling",
    "warm4096PeakBytes": 8511131648,
    "warm8192PeakBytes": 12271669248,
}
_FROZEN: dict[str, Any] = {
    "calibrationStatus": "not-approved",
    "comparisonWinner": None,
    "furtherExecutionAuthorized": False,
    "installationAuthorized": False,
    "productionReady": False,
    "qualifyingCandidate": False,
    "qualifyingCandidateCount": 0,
    "selectionOutcome": "no-selection",
    "weightedScore": None,
}


def _load(path: Path) -> dict[str, Any]:
    loaded = json.loads((repo_root() / path).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("evidence-drift")
    return loaded


def _identity(document: Mapping[str, Any], field: str) -> str:
    payload = {key: value for key, value in document.items() if key != field}
    return sha256_text(canonical_dumps(payload))


def _expect(document: Mapping[str, Any], key: str, value: object, code: str) -> None:
    if key not in document or document[key] != value:
        raise MeasurementError(code)


def _strings(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def _walk(value: object) -> Iterator[object]:
    yield value
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from _walk(item)
    elif isinstance(value, list):
        for item in value:
            yield from _walk(item)


def _reject_absolute_paths(document: object) -> None:
    for item in _walk(document):
        if isinstance(item, str) and any(marker in item for marker in _PATH_MARKERS):
            raise MeasurementError("absolute-path")


def _reject_response_bodies(document: object) -> None:
    if isinstance(document, dict) and _BODY_KEYS.intersection(document):
        raise MeasurementError("response-body")
    for item in _walk(document):
        if isinstance(item, dict) and _BODY_KEYS.intersection(item):
            raise MeasurementError("response-body")
        if isinstance(item, str) and (
            "findingExplanation" in item or "deterministicFacts" in item or "responseBody" in item
        ):
            raise MeasurementError("response-body")


def _reject_deletion(document: Mapping[str, Any]) -> None:
    if document.get("deletionPerformed") is not False:
        raise MeasurementError("deletion-claim")
    for text in _strings(document):
        if "delet" in text.lower():
            raise MeasurementError("deletion-claim")


def _reject_disposition(document: Mapping[str, Any]) -> None:
    disposition = document.get("candidateDisposition")
    reason = document.get("rejectionReason")
    if disposition in {"candidate-rejected", "rejected"}:
        raise MeasurementError("unsupported-rejection")
    if reason == "systematic-response-schema-failure":
        raise MeasurementError("unsupported-rejection")
    if disposition != "candidate-rejection-withheld" or reason != "not-applicable":
        raise MeasurementError("unsupported-rejection")
    if document.get("rejectionSealed") is not False:
        raise MeasurementError("unsupported-rejection")
    if document.get("candidateRejected") is not False:
        raise MeasurementError("unsupported-rejection")
    if document.get("automaticCandidateRejection") is not False:
        raise MeasurementError("unsupported-rejection")


def _reject_reconsideration(document: Mapping[str, Any]) -> None:
    if document.get("promptOnlyRetryQualifies") is not False:
        raise MeasurementError("prompt-only-reconsideration")
    changes = document.get("sameCandidateExecutionMaterialChanges")
    if not isinstance(changes, list) or tuple(changes) != MATERIAL_CHANGES:
        rendered = json.dumps(changes)
        if "prompt" in rendered.lower():
            raise MeasurementError("prompt-only-reconsideration")
        raise MeasurementError("reconsideration-boundary")
    if document.get("rejectionReconsideration") != "not-applicable":
        reconsideration = str(document.get("rejectionReconsideration"))
        if "prompt" in reconsideration.lower():
            raise MeasurementError("prompt-only-reconsideration")
        raise MeasurementError("reconsideration-boundary")
    if document.get("furtherExecutionRequiresExplicitSession") is not True:
        raise MeasurementError("reconsideration-boundary")
    for text in _strings(document):
        if "prompt-only" in text.lower() or "prompt only" in text.lower():
            raise MeasurementError("prompt-only-reconsideration")


def _runs() -> list[dict[str, Any]]:
    return [
        {
            "category": category,
            "extractedBytes": extracted_bytes,
            "extractedDigest": extracted_digest,
            "runId": run_id,
            "stdoutBytes": stdout_bytes,
            "stdoutDigest": stdout_digest,
        }
        for (
            run_id,
            category,
            stdout_bytes,
            stdout_digest,
            extracted_bytes,
            extracted_digest,
        ) in _EXPECTED_RUNS
    ]


def _phase(
    phase: str,
    status: str,
    record_name: str,
    record_digest: str,
    source_field: str,
    session_id: str | None,
) -> dict[str, Any]:
    return {
        "phase": phase,
        "recordDigest": record_digest,
        "recordName": record_name,
        "sessionId": session_id,
        "sourceField": source_field,
        "status": status,
    }


def _phases() -> list[dict[str, Any]]:
    cited = [
        _phase(name, status, "track8b-stopped-closeout", TRACK8B_CLOSEOUT_DIGEST, "phase", None)
        for name, status in _TRACK8B_PHASES
    ]
    cited.extend(
        _phase(
            phase,
            status,
            "track8b-r1-corrected-closeout",
            R1_CLOSEOUT_DIGEST,
            field,
            "intelligence-track-8b-r1",
        )
        for phase, field, status in _R1_FIELDS
    )
    return cited


def _verify_constants() -> None:
    if LFM_MODEL_ID != "LiquidAI/LFM2.5-1.2B-Instruct":
        raise MeasurementError("evidence-drift")
    if LFM_SOURCE_REVISION != "b9d816ab510f9a28dca37cb182e9da8b0226e13c":
        raise MeasurementError("evidence-drift")
    if LFM_ONNX_REVISION != "10f72e70abf67ac0fd7ebf15bc5854726891d864":
        raise MeasurementError("evidence-drift")
    if CANDIDATE_ATTEMPT != "cd-20b7ceee37a62cba" or RUNTIME_ATTEMPT != "rp-c2fe1c88f694fc1e":
        raise MeasurementError("evidence-drift")
    if RUNTIME_TAG != "v1.31.1":
        raise MeasurementError("evidence-drift")
    peaks_match = (
        COLD_4096_PEAK_BYTES == 7284371456
        and WARM_4096_PEAK_BYTES == 8511131648
        and COLD_8192_PEAK_BYTES == 9816231936
        and WARM_8192_PEAK_BYTES == 12271669248
        and CEILING_BYTES == 12884901888
        and HEADROOM_BYTES == 613232640
    )
    if not peaks_match:
        raise MeasurementError("evidence-drift")
    if MEMORY_SOURCE_DIGEST != "400b520b6d6c404415143ba8f9dbac31a2788f5d2864622281d213d7b24f328b":
        raise MeasurementError("evidence-drift")
    if hashlib.sha256(b"").hexdigest() != EMPTY_STDERR_DIGEST:
        raise MeasurementError("evidence-drift")


def _verify_memory() -> None:
    review = _load(_MEMORY_REVIEW)
    source = _load(_MEMORY_SOURCE)
    if _identity(review, "identityDigest") != MEMORY_REVIEW_DIGEST:
        raise MeasurementError("evidence-drift")
    if review.get("identityDigest") != MEMORY_REVIEW_DIGEST:
        raise MeasurementError("evidence-drift")
    if _identity(source, "identityDigest") != MEMORY_SOURCE_DIGEST:
        raise MeasurementError("evidence-drift")
    if source.get("identityDigest") != MEMORY_SOURCE_DIGEST:
        raise MeasurementError("evidence-drift")
    if review.get("sourceIdentityDigest") != MEMORY_SOURCE_DIGEST:
        raise MeasurementError("evidence-drift")
    for document in (review, source):
        if document.get("cold4096PeakBytes") != 7284371456:
            raise MeasurementError("evidence-drift")
        if document.get("warm4096PeakBytes") != 8511131648:
            raise MeasurementError("evidence-drift")
        if document.get("cold8192PeakBytes") != 9816231936:
            raise MeasurementError("evidence-drift")
        if document.get("warm8192PeakBytes") != 12271669248:
            raise MeasurementError("evidence-drift")
        if document.get("ceilingBytes") != 12884901888:
            raise MeasurementError("evidence-drift")
        if document.get("minimumHeadroomBytes") != 613232640:
            raise MeasurementError("evidence-drift")
        if document.get("oneCandidateProcess") != "mandatory":
            raise MeasurementError("evidence-drift")
    if review.get("sourceMemoryConclusion") != "within-ceiling":
        raise MeasurementError("evidence-drift")
    if review.get("reviewConclusion") != "within-ceiling-with-limited-headroom":
        raise MeasurementError("evidence-drift")
    if source.get("memoryConclusion") != "within-ceiling":
        raise MeasurementError("evidence-drift")
    if review.get("candidatePrecision") != "FP32" or review.get("runtimeVersionTag") != "v1.31.1":
        raise MeasurementError("evidence-drift")


def _verify_phases() -> None:
    closeout = _load(_TRACK8B_CLOSEOUT)
    if _identity(closeout, "identityDigest") != TRACK8B_CLOSEOUT_DIGEST:
        raise MeasurementError("evidence-drift")
    observed = [(row.get("phase"), row.get("status")) for row in closeout.get("phases", [])]
    if tuple(observed) != _TRACK8B_PHASES:
        raise MeasurementError("evidence-drift")
    corrected = _load(_R1_CLOSEOUT)
    if _identity(corrected, "identityDigest") != R1_CLOSEOUT_DIGEST:
        raise MeasurementError("evidence-drift")
    if corrected.get("sessionId") != "intelligence-track-8b-r1":
        raise MeasurementError("evidence-drift")
    for _phase_name, field, status in _R1_FIELDS:
        if corrected.get(field) != status:
            raise MeasurementError("evidence-drift")
    if corrected.get("corpusEvaluation") != "not-started":
        raise MeasurementError("evidence-drift")


def _verify_diagnostic() -> None:
    plan = _load(_PLAN)
    approval = _load(_APPROVAL)
    review = _load(_REVIEW)
    readiness = _load(_READINESS)
    if plan.get("planDigest") != PLAN_DIGEST or plan.get("executionStatus") != "not-executed":
        raise MeasurementError("evidence-drift")
    if plan.get("realModelExecuted") is not False:
        raise MeasurementError("evidence-drift")
    if plan.get("resultRootClass") != "schema-diagnostic-result":
        raise MeasurementError("evidence-drift")
    if approval.get("approvalStatus") != "not-approved":
        raise MeasurementError("evidence-drift")
    if approval.get("planDigest") != PLAN_DIGEST:
        raise MeasurementError("evidence-drift")
    if _identity(review, "reviewDigest") != REVIEW_DIGEST:
        raise MeasurementError("evidence-drift")
    if review.get("reviewDigest") != REVIEW_DIGEST:
        raise MeasurementError("evidence-drift")
    if review.get("summaryDigest") != SUMMARY_DIGEST:
        raise MeasurementError("evidence-drift")
    if review.get("closeoutDigest") != CLOSEOUT_DIGEST:
        raise MeasurementError("evidence-drift")
    if review.get("track11ReadinessDigest") != EXTERNAL_READINESS_DIGEST:
        raise MeasurementError("evidence-drift")
    if review.get("diagnosticConclusion") != "systematic-schema-failure-established":
        raise MeasurementError("evidence-drift")
    if review.get("qualifyingCandidateOutputSchemaFailureCount") != 6:
        raise MeasurementError("evidence-drift")
    if review.get("distinctAffectedCategories") != 6 or review.get("schemaValidCount") != 0:
        raise MeasurementError("evidence-drift")
    if review.get("thresholdMet") is not True:
        raise MeasurementError("evidence-drift")
    if review.get("responseShapeConsistency") != "divergent":
        raise MeasurementError("evidence-drift")
    if review.get("realModelExecuted") is not True or review.get("generationObserved") is not True:
        raise MeasurementError("evidence-drift")
    if review.get("externalSealedRealModelExecuted") is not False:
        raise MeasurementError("evidence-drift")
    if review.get("externalSealedFilesRewritten") is not False:
        raise MeasurementError("evidence-drift")
    if _identity(readiness, "identityDigest") != IN_REPO_READINESS_DIGEST:
        raise MeasurementError("evidence-drift")
    if readiness.get("identityDigest") != IN_REPO_READINESS_DIGEST:
        raise MeasurementError("evidence-drift")
    if readiness.get("readinessOutcome") != "not-executed":
        raise MeasurementError("evidence-drift")
    categories = [row.get("category") for row in plan.get("runs", [])]
    run_ids = [row.get("runId") for row in plan.get("runs", [])]
    if run_ids != [item[0] for item in _EXPECTED_RUNS]:
        raise MeasurementError("evidence-drift")
    if categories != [item[1] for item in _EXPECTED_RUNS]:
        raise MeasurementError("evidence-drift")
    evidence = (repo_root() / _EVIDENCE).read_text(encoding="utf-8")
    parsed = [
        (run_id, int(stdout_bytes), stdout, int(extracted_bytes), extracted)
        for run_id, stdout_bytes, stdout, extracted_bytes, extracted in _RUN_LINE.findall(evidence)
    ]
    expected = [
        (run_id, stdout_bytes, stdout, extracted_bytes, extracted)
        for run_id, _category, stdout_bytes, stdout, extracted_bytes, extracted in _EXPECTED_RUNS
    ]
    if parsed != expected:
        raise MeasurementError("evidence-drift")
    if "cleanup `reaped`" not in evidence or "retention `retained`" not in evidence:
        raise MeasurementError("evidence-drift")
    if "state `closed`" not in evidence or "blocker `none`" not in evidence:
        raise MeasurementError("evidence-drift")
    if TRACK9A_GROUND_STDOUT not in evidence:
        raise MeasurementError("evidence-drift")
    if any(item[3] == TRACK9A_GROUND_STDOUT for item in _EXPECTED_RUNS):
        raise MeasurementError("evidence-drift")
    if EMPTY_STDERR_DIGEST not in evidence or CLOSEOUT_DIGEST not in evidence:
        raise MeasurementError("evidence-drift")


def _verify_sources() -> None:
    _verify_constants()
    _verify_memory()
    _verify_phases()
    _verify_diagnostic()


def _negative() -> dict[str, Any]:
    return {
        "diagnosticConclusion": "systematic-schema-failure-established",
        "distinctAffectedCategories": 6,
        "emptyStderrDigest": EMPTY_STDERR_DIGEST,
        "failureAuthority": "candidate-output",
        "qualifyingCandidateOutputSchemaFailureCount": 6,
        "responseShapeConsistency": "divergent",
        "runs": _runs(),
        "schemaValidCount": 0,
        "thresholdMet": True,
        "track9aGroundStdout": "different-run-omitted",
    }


def _assemble() -> dict[str, Any]:
    """Build the closeout before its digest is attached."""
    _verify_sources()
    document: dict[str, Any] = {
        "approvalCreated": False,
        "automaticCandidateRejection": False,
        "candidateAttemptId": "cd-20b7ceee37a62cba",
        "candidateDisposition": "candidate-rejection-withheld",
        "candidateModelId": "LiquidAI/LFM2.5-1.2B-Instruct",
        "candidateRejected": False,
        "closeoutDigest": CLOSEOUT_DIGEST,
        "committedApprovalStatus": "not-approved",
        "committedPlanExecutionStatus": "not-executed",
        "committedPlanRealModelExecuted": False,
        "containsExecutionInstructions": False,
        "currentExecutionAuthority": False,
        "deletionPerformed": False,
        "diagnosticBlocker": "none",
        "diagnosticCleanup": "reaped",
        "diagnosticCloseoutState": "closed",
        "diagnosticRetention": "retained",
        "episodeReview": "reviewed",
        "episodeState": "closed",
        "externalReadinessDigest": EXTERNAL_READINESS_DIGEST,
        "furtherExecutionRequiresExplicitSession": True,
        "inRepoReadinessIdentityDigest": IN_REPO_READINESS_DIGEST,
        "inRepoReadinessOutcome": "not-executed",
        "memoryReviewDigest": MEMORY_REVIEW_DIGEST,
        "memorySourceDigest": MEMORY_SOURCE_DIGEST,
        "onnxRevision": "10f72e70abf67ac0fd7ebf15bc5854726891d864",
        "phases": _phases(),
        "planCreated": False,
        "planDigest": PLAN_DIGEST,
        "planDisposition": "consumed",
        "planReusable": False,
        "promptOnlyRetryQualifies": False,
        "rejectionReason": "not-applicable",
        "rejectionReconsideration": "not-applicable",
        "rejectionSealed": False,
        "replacementPlanDigest": "not-issued",
        "resultRootClass": "schema-diagnostic-result",
        "resultRootCreated": False,
        "reviewDigest": REVIEW_DIGEST,
        "runtimeAttemptId": "rp-c2fe1c88f694fc1e",
        "sameCandidateExecutionMaterialChanges": list(MATERIAL_CHANGES),
        "schemaVersion": "1.0.0",
        "sessionId": "intelligence-track-11",
        "sourceRevision": "b9d816ab510f9a28dca37cb182e9da8b0226e13c",
        "summaryDigest": SUMMARY_DIGEST,
        **_POSITIVE,
        **_FROZEN,
        **_negative(),
    }
    return document


def _schema_path() -> Path:
    return repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json"


def _validate_schema_file(instance: object) -> None:
    loaded = json.loads(_schema_path().read_text(encoding="utf-8"))
    if loaded.get("$id") != _SCHEMA_ID or loaded.get("additionalProperties") is not False:
        raise MeasurementError("evidence-drift")
    Draft202012Validator.check_schema(loaded)
    if any(True for _ in Draft202012Validator(loaded).iter_errors(instance)):
        raise SchemaValidationError(SCHEMA_NAME)


def _validate(instance: object) -> None:
    """Use schemas.validate once the name is registered, and the file until then."""
    try:
        validate(SCHEMA_NAME, instance)
    except KeyError:
        _validate_schema_file(instance)


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    """Attach identityDigest through digest_document once the schema is registered."""
    try:
        return digest_document(document, SCHEMA_NAME, "identityDigest")
    except KeyError:
        payload = {key: value for key, value in document.items() if key != "identityDigest"}
        payload["identityDigest"] = sha256_text(canonical_dumps(payload))
        reject_sensitive(payload)
        _validate_schema_file(payload)
        return payload


def _reject_positive(document: Mapping[str, Any]) -> None:
    for key, value in _POSITIVE.items():
        _expect(document, key, value, "positive-evidence")


def _reject_negative(document: Mapping[str, Any]) -> None:
    if TRACK9A_GROUND_STDOUT in json.dumps(document):
        raise MeasurementError("negative-evidence")
    for key, value in _negative().items():
        _expect(document, key, value, "negative-evidence")
    for run in document.get("runs", []):
        if isinstance(run, dict) and run.get("stdoutDigest") == TRACK9A_GROUND_STDOUT:
            raise MeasurementError("negative-evidence")


def _reject_phases(document: Mapping[str, Any]) -> None:
    phases = document.get("phases")
    if phases != _phases():
        raise MeasurementError("phase-status")
    if not isinstance(phases, list):
        raise MeasurementError("phase-status")
    for row in phases:
        if not isinstance(row, dict):
            raise MeasurementError("phase-status")
        if row.get("phase") in {"acquisition", "discovery", "storage"}:
            raise MeasurementError("phase-status")
        if row.get("sourceField") == "corpusEvaluation" and row.get("status") != "not-started":
            raise MeasurementError("phase-status")


def require_candidate_lifecycle_closeout(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the reviewed closeout. Rejection stays unsealed."""
    if not isinstance(document, dict):
        raise MeasurementError("record-drift")
    _reject_absolute_paths(document)
    _reject_response_bodies(document)
    _reject_deletion(document)
    _reject_disposition(document)
    _reject_reconsideration(document)
    _reject_positive(document)
    _reject_negative(document)
    _reject_phases(document)
    for key, value in _FROZEN.items():
        _expect(document, key, value, "contradictory-authority")
    if sealed:
        _validate(document)
    body = {key: value for key, value in document.items() if key != "identityDigest"}
    if body != _assemble():
        raise MeasurementError("record-drift")
    if not sealed:
        if "identityDigest" in document:
            raise MeasurementError("identity-digest")
        return
    if document.get("identityDigest") != sha256_text(canonical_dumps(body)):
        raise MeasurementError("identity-digest")


def build_candidate_lifecycle_closeout() -> dict[str, Any]:
    """Seal the reviewed lifecycle closeout. The digest is computed."""
    document = _assemble()
    require_candidate_lifecycle_closeout(document, sealed=False)
    sealed = _seal(document)
    require_candidate_lifecycle_closeout(sealed)
    return sealed


def load_candidate_lifecycle_closeout() -> dict[str, Any]:
    """Load the committed closeout and refuse drift from its builder."""
    loaded = json.loads((repo_root() / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-drift")
    document = build_candidate_lifecycle_closeout()
    if loaded != document:
        raise MeasurementError("record-drift")
    return loaded
