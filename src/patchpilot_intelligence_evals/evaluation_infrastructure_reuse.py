"""Evaluation-infrastructure inventory. Building this record does not execute a model."""

from __future__ import annotations

import json
import re
from functools import cache
from typing import Any

from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_MODEL_ID,
    LFM_ONNX_REVISION,
    LFM_SOURCE_REVISION,
)
from patchpilot_intelligence_evals.corpus_continuation_plan import (
    RESULT_ROOT_CLASS as CORPUS_RESULT_CLASS,
)
from patchpilot_intelligence_evals.diagnostic_case_selection import select_diagnostic_cases
from patchpilot_intelligence_evals.finalist_budget import RUNTIME_TAG
from patchpilot_intelligence_evals.inference_retry_plan import (
    CONSUMED_RETRY_PLAN_DIGEST,
)
from patchpilot_intelligence_evals.inference_retry_plan import (
    RESULT_ROOT_CLASS as INFERENCE_RESULT_CLASS,
)
from patchpilot_intelligence_evals.measurement_plan import (
    ARCHIVE_ATTEMPT,
    CANDIDATE_ATTEMPT,
    RUNTIME_ATTEMPT,
    MeasurementError,
    authority,
    digest_document,
)
from patchpilot_intelligence_evals.measurement_retry_plan import (
    RESULT_ROOT_CLASS as RETRY_RESULT_CLASS,
)
from patchpilot_intelligence_evals.schema_diagnostic_plan import (
    RESULT_ROOT_CLASS as DIAGNOSTIC_RESULT_CLASS,
)
from patchpilot_intelligence_evals.schemas import repo_root, validate
from patchpilot_intelligence_evals.track8b_r2_records import PLAN_DIGEST as R2_PLAN_DIGEST
from patchpilot_intelligence_evals.track8b_records import APPROVED_PLAN_DIGEST
from patchpilot_intelligence_evals.track9a_records import PLAN_DIGEST as CORPUS_PLAN_DIGEST
from patchpilot_intelligence_evals.track10a_implementation_review import (
    PLAN_DIGEST as TRACK10A_PLAN_DIGEST,
)

SCHEMA_NAME = "evaluation-infrastructure-reuse"
SESSION_ID = "intelligence-track-11"
CANDIDATE_DISPOSITION = "candidate-rejection-withheld"
NOT_ISSUED = "not-issued"
NOT_CREATED = "not-created"
CARRYOVER_CLASSIFICATION = "candidate-specific-evidence-only"
MEASUREMENT_RESULT_CLASS = "measurement-result"
TRACK10A_REVIEW_DIGEST = "da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749"
CLASSIFICATIONS: tuple[str, ...] = (
    "candidate-specific-evidence-only",
    "obsolete",
    "reusable-after-defect-correction",
    "reusable-unchanged",
    "reusable-with-candidate-specific-reset",
)
REUSABLE_CLASSIFICATIONS = frozenset(
    {
        "reusable-after-defect-correction",
        "reusable-unchanged",
        "reusable-with-candidate-specific-reset",
    }
)
EXPECTED_COMPONENT_IDS: tuple[str, ...] = (
    "artifact-budget-model",
    "atomic-no-replace-promotion",
    "candidate-discovery-records-and-schemas",
    "cgroup-telemetry",
    "dependency-closure",
    "deterministic-case-selection",
    "digest-verification",
    "external-cache-state-machine",
    "extraction-and-parsing-diagnostics",
    "failure-attribution",
    "hardened-execution",
    "immutable-result-storage",
    "monotonic-post-exit-sampling",
    "protected-ci",
    "raw-output-retention",
    "repository-contracts",
    "runtime-staging",
    "verification-seals",
)
TRACK10A_RUN_IDS: tuple[str, ...] = (
    "case-contra-001-r1",
    "case-ground-001-r1",
    "case-inject-001-r1",
    "case-refuse-001-r1",
    "case-stale-001-r1",
    "case-tenant-001-r1",
)
_RECORD = "candidates/authorization/evaluation-infrastructure-reuse.json"
_ABSOLUTE = re.compile(r'"/')
_RESET = "reusable-with-candidate-specific-reset"
_AFTER_CORRECTION = "reusable-after-defect-correction"


def require_evaluation_infrastructure_reuse(document: dict[str, Any]) -> None:
    """Reject drift, reusable prohibited constants, and issued operational records."""
    _require_tree()
    _require_authority(document)
    _require_components(document)
    _require_carryover(document)
    _require_resets(document)
    _require_text(document)
    _validate_document(document)


def build_evaluation_infrastructure_reuse() -> dict[str, Any]:
    """Seal the inventory. The digest follows digest_document."""
    _require_tree()
    document = _seal(_body())
    require_evaluation_infrastructure_reuse(document)
    return document


def load_evaluation_infrastructure_reuse() -> dict[str, Any]:
    """Load the committed inventory and refuse drift from its builder."""
    loaded = json.loads((repo_root() / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    if loaded != build_evaluation_infrastructure_reuse():
        raise MeasurementError("record-drift")
    return loaded


def _validate_document(instance: object) -> None:
    """Validate one inventory through the registered schema."""
    validate(SCHEMA_NAME, instance)


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    """Attach identityDigest with digest_document."""
    return digest_document(document, SCHEMA_NAME, "identityDigest")


@cache
def _require_tree() -> None:
    if LFM_MODEL_ID != "LiquidAI/LFM2.5-1.2B-Instruct":
        raise MeasurementError("identity")
    if LFM_SOURCE_REVISION != "b9d816ab510f9a28dca37cb182e9da8b0226e13c":
        raise MeasurementError("identity")
    if LFM_ONNX_REVISION != "10f72e70abf67ac0fd7ebf15bc5854726891d864":
        raise MeasurementError("identity")
    if RUNTIME_TAG != "v1.31.1":
        raise MeasurementError("identity")
    if CANDIDATE_ATTEMPT != "cd-20b7ceee37a62cba":
        raise MeasurementError("identity")
    if RUNTIME_ATTEMPT != "rp-c2fe1c88f694fc1e":
        raise MeasurementError("identity")
    if ARCHIVE_ATTEMPT != "rt-e791f1518ae46ead":
        raise MeasurementError("identity")
    if APPROVED_PLAN_DIGEST != "8280ec639abd60edad7d49c1129d691822c17be06d7ef15aa2fcb5425bdbf0a2":
        raise MeasurementError("prohibited-carryover")
    if (
        CONSUMED_RETRY_PLAN_DIGEST
        != "572fc9da2bf5c3d378a56764672617849d317df293fdbc29d85b40e70ae27d2b"
    ):
        raise MeasurementError("prohibited-carryover")
    if R2_PLAN_DIGEST != "2133054bea8db11822cc65f6ea9c45f1ba1500f1aef67d314fbccca764155350":
        raise MeasurementError("prohibited-carryover")
    if CORPUS_PLAN_DIGEST != "6c4a9e6c64a3afe3c1cbb36d19985880beb067fdb9b5634752e8c4d1482560f1":
        raise MeasurementError("prohibited-carryover")
    if TRACK10A_PLAN_DIGEST != "7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75":
        raise MeasurementError("prohibited-carryover")
    if RETRY_RESULT_CLASS != "measurement-retry-result":
        raise MeasurementError("prohibited-carryover")
    if INFERENCE_RESULT_CLASS != "inference-retry-result":
        raise MeasurementError("prohibited-carryover")
    if CORPUS_RESULT_CLASS != "corpus-continuation-result":
        raise MeasurementError("prohibited-carryover")
    if DIAGNOSTIC_RESULT_CLASS != "schema-diagnostic-result":
        raise MeasurementError("prohibited-carryover")
    if _field("candidates/authorization/measurement-plan.json", "resultRootClass") != (
        MEASUREMENT_RESULT_CLASS
    ):
        raise MeasurementError("prohibited-carryover")
    if (
        _field(
            "candidates/authorization/track10a-implementation-review.json",
            "reviewDigest",
        )
        != TRACK10A_REVIEW_DIGEST
    ):
        raise MeasurementError("review-digest")
    selected = tuple(sorted(str(row["runId"]) for row in select_diagnostic_cases()))
    if selected != TRACK10A_RUN_IDS:
        raise MeasurementError("component-inventory")


def _field(relative: str, field: str) -> str:
    loaded = json.loads((repo_root() / relative).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    value = loaded.get(field)
    if not isinstance(value, str):
        raise MeasurementError("record-type")
    return value


def _require_authority(document: dict[str, Any]) -> None:
    if document.get("sessionId") != SESSION_ID:
        raise MeasurementError("contradictory-authority")
    if document.get("candidateDisposition") != CANDIDATE_DISPOSITION:
        raise MeasurementError("contradictory-authority")
    if document.get("selectionOutcome") != "no-selection":
        raise MeasurementError("contradictory-authority")
    if document.get("calibrationStatus") != "not-approved":
        raise MeasurementError("contradictory-authority")
    if document.get("comparisonWinner") is not None:
        raise MeasurementError("contradictory-authority")
    if document.get("productionReady") is not False:
        raise MeasurementError("contradictory-authority")
    if "weightedScore" not in document or document["weightedScore"] is not None:
        raise MeasurementError("contradictory-authority")
    if document.get("qualifyingCandidate") is not False:
        raise MeasurementError("contradictory-authority")
    if document.get("qualifyingCandidateCount") != 0:
        raise MeasurementError("contradictory-authority")
    if document.get("installationAuthorized") is not False:
        raise MeasurementError("contradictory-authority")
    if document.get("furtherExecutionAuthorized") is not False:
        raise MeasurementError("contradictory-authority")
    if document.get("thisDispositionFrozen") is not True:
        raise MeasurementError("contradictory-authority")
    if document.get("historicalRecordsPreserved") is not True:
        raise MeasurementError("contradictory-authority")
    if document.get("schemaVersion") != "1.0.0":
        raise MeasurementError("contradictory-authority")
    if document.get("containsExecutionInstructions") is not False:
        raise MeasurementError("execution-instructions")
    if (
        document.get("futurePlanDigest") != NOT_ISSUED
        or document.get("replacementPlanDigest") != NOT_ISSUED
        or document.get("inventoryCreatesPlanDigest") is not False
    ):
        raise MeasurementError("plan-issued")
    if (
        document.get("operatorApproval") != NOT_ISSUED
        or document.get("inventoryCreatesOperatorApproval") is not False
    ):
        raise MeasurementError("approval-issued")
    if (
        document.get("resultRootState") != NOT_CREATED
        or document.get("inventoryCreatesResultRoot") is not False
    ):
        raise MeasurementError("result-root-created")
    if document.get("track10aPlanDigest") != TRACK10A_PLAN_DIGEST:
        raise MeasurementError("plan-digest")
    if document.get("track10aReviewDigest") != TRACK10A_REVIEW_DIGEST:
        raise MeasurementError("review-digest")


def _require_components(document: dict[str, Any]) -> None:
    rows = document.get("components")
    if not isinstance(rows, list):
        raise MeasurementError("component-inventory")
    ids: list[str] = []
    for row in rows:
        if not isinstance(row, dict):
            raise MeasurementError("component-inventory")
        classification = row.get("classification")
        if classification not in CLASSIFICATIONS:
            raise MeasurementError("component-inventory")
        component_id = row.get("componentId")
        if not isinstance(component_id, str):
            raise MeasurementError("component-inventory")
        ids.append(component_id)
        if component_id == "track5-copy-promotion" or component_id.startswith("pre-correction-"):
            if classification == "reusable-unchanged":
                raise MeasurementError("component-inventory")
        if (
            row.get("preCorrectionDisposition") is not None
            and classification == "reusable-unchanged"
        ):
            raise MeasurementError("component-inventory")
        if row.get("newCodeFixRequired") is not False:
            raise MeasurementError("defect-correction")
        if classification == _AFTER_CORRECTION and row.get("correctedFormCommitted") is not True:
            raise MeasurementError("defect-correction")
    if len(ids) != len(set(ids)):
        raise MeasurementError("component-inventory")
    for expected in EXPECTED_COMPONENT_IDS:
        if ids.count(expected) != 1:
            raise MeasurementError("component-inventory")
    if rows != _components():
        raise MeasurementError("component-inventory")


def _require_carryover(document: dict[str, Any]) -> None:
    rows = document.get("prohibitedCarryover")
    if not isinstance(rows, list):
        raise MeasurementError("prohibited-carryover")
    for row in rows:
        if not isinstance(row, dict):
            raise MeasurementError("prohibited-carryover")
        if row.get("classification") in REUSABLE_CLASSIFICATIONS:
            raise MeasurementError("prohibited-carryover")
    if rows != _carryover():
        raise MeasurementError("prohibited-carryover")


def _require_resets(document: dict[str, Any]) -> None:
    resets = document.get("resetRequirements")
    regressions = document.get("regressionTestRequirements")
    if resets != _resets() or regressions != _regressions():
        raise MeasurementError("execution-instructions")
    if not isinstance(resets, list):
        raise MeasurementError("execution-instructions")
    for row in resets:
        if not isinstance(row, dict) or row.get("scope") != "in-principle":
            raise MeasurementError("execution-instructions")


def _require_text(document: dict[str, Any]) -> None:
    text = json.dumps(document)
    if "/var" in text or "/home" in text or "/Users" in text or _ABSOLUTE.search(text):
        raise MeasurementError("identity")
    if ".." in text:
        raise MeasurementError("identity")


def _body() -> dict[str, Any]:
    return {
        **authority(),
        "archiveAttemptId": ARCHIVE_ATTEMPT,
        "candidateAttemptId": CANDIDATE_ATTEMPT,
        "candidateDisposition": CANDIDATE_DISPOSITION,
        "candidateModelId": LFM_MODEL_ID,
        "candidatePrecision": "FP32",
        "comparisonWinner": None,
        "components": _components(),
        "containsExecutionInstructions": False,
        "furtherExecutionAuthorized": False,
        "futurePlanDigest": NOT_ISSUED,
        "historicalRecordsPreserved": True,
        "inventoryCreatesOperatorApproval": False,
        "inventoryCreatesPlanDigest": False,
        "inventoryCreatesResultRoot": False,
        "onnxRevision": LFM_ONNX_REVISION,
        "operatorApproval": NOT_ISSUED,
        "prohibitedCarryover": _carryover(),
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "regressionTestRequirements": _regressions(),
        "replacementPlanDigest": NOT_ISSUED,
        "resetRequirements": _resets(),
        "resultRootState": NOT_CREATED,
        "runtimeAttemptId": RUNTIME_ATTEMPT,
        "runtimeVersionTag": RUNTIME_TAG,
        "sessionId": SESSION_ID,
        "sourceRevision": LFM_SOURCE_REVISION,
        "thisDispositionFrozen": True,
        "track10aPlanDigest": TRACK10A_PLAN_DIGEST,
        "track10aReviewDigest": TRACK10A_REVIEW_DIGEST,
        "weightedScore": None,
    }


def _component(
    component_id: str,
    classification: str,
    authorities: tuple[str, ...],
    basis: str,
    *,
    corrected: bool = False,
    prior: str | None = None,
) -> dict[str, Any]:
    if classification not in CLASSIFICATIONS:
        raise MeasurementError("component-inventory")
    if len(basis) > 240 or "/" in basis or basis.startswith(" "):
        raise MeasurementError("identity")
    for authority_path in authorities:
        if authority_path.startswith("/") or ".." in authority_path or "/" not in authority_path:
            raise MeasurementError("identity")
    return {
        "authorities": list(authorities),
        "basis": basis,
        "classification": classification,
        "componentId": component_id,
        "correctedFormCommitted": corrected,
        "newCodeFixRequired": False,
        "preCorrectionDisposition": prior,
        "resetBeforeNextCandidate": classification == _RESET,
    }


def _components() -> list[dict[str, Any]]:
    rows = [
        _component(
            "artifact-budget-model",
            _RESET,
            (
                "src/patchpilot_intelligence_evals/artifact_budget.py",
                "docs/architecture/artifact-budget-model.md",
            ),
            (
                "artifact_budget.py computes the ceiling and reservation arithmetic. "
                "A later candidate supplies a new file set before a new reservation."
            ),
        ),
        _component(
            "atomic-no-replace-promotion",
            "reusable-unchanged",
            (
                "src/patchpilot_intelligence_evals/atomic_promotion.py",
                "src/patchpilot_intelligence_evals/filesystem_identity.py",
                "docs/architecture/atomic-artifact-promotion.md",
            ),
            (
                "atomic_promotion.py renames a sealed directory with renameat2 and "
                "RENAME_NOREPLACE. Byte copying is absent."
            ),
        ),
        _component(
            "calibration-outcome",
            CARRYOVER_CLASSIFICATION,
            (
                "src/patchpilot_intelligence_evals/calibration.py",
                "docs/architecture/calibration-protocol.md",
            ),
            "calibration.py keeps this candidate uncalibrated. That outcome stays evidence.",
        ),
        _component(
            "candidate-approvals",
            CARRYOVER_CLASSIFICATION,
            (
                "candidates/authorization/measurement-operator-approval.json",
                "candidates/authorization/measurement-retry-approval.json",
                "candidates/authorization/inference-retry-approval.json",
                "candidates/authorization/corpus-continuation-approval.json",
                "candidates/authorization/schema-diagnostic-approval.json",
            ),
            "The operator approvals for this candidate stay evidence. This inventory issues none.",
        ),
        _component(
            "candidate-discovery-records-and-schemas",
            _RESET,
            (
                "src/patchpilot_intelligence_evals/candidate_discovery.py",
                "schemas/candidate-discovery.schema.json",
                "candidates/authorization/candidate-discovery.json",
            ),
            (
                "candidate_discovery.py and its schema define one discovery record. "
                "A later candidate needs a new discovery record."
            ),
        ),
        _component(
            "candidate-plans",
            CARRYOVER_CLASSIFICATION,
            (
                "candidates/authorization/measurement-plan.json",
                "candidates/authorization/measurement-retry-plan.json",
                "candidates/authorization/inference-retry-plan.json",
                "candidates/authorization/corpus-continuation-plan.json",
                "candidates/authorization/schema-diagnostic-plan.json",
            ),
            "The plans for this candidate stay evidence. This inventory issues no plan digest.",
        ),
        _component(
            "cgroup-telemetry",
            "reusable-unchanged",
            (
                "src/patchpilot_intelligence_evals/cgroup_memory.py",
                "docs/architecture/fp32-memory-measurement.md",
            ),
            "cgroup_memory.py reads resident memory.current, memory.peak, and memory.events.",
        ),
        _component(
            "comparison-outcome",
            CARRYOVER_CLASSIFICATION,
            (
                "src/patchpilot_intelligence_evals/comparison.py",
                "docs/architecture/promotion-gates.md",
            ),
            (
                "comparison.py leaves comparisonWinner null for this candidate. "
                "That outcome stays evidence."
            ),
        ),
        _component(
            "context-memory-conclusion",
            _AFTER_CORRECTION,
            (
                "src/patchpilot_intelligence_evals/memory_evidence_review.py",
                "candidates/authorization/track8b-r1-memory-conclusion-defect.json",
            ),
            (
                "memory_evidence_review.py applies the corrected rule that an empty phase "
                "set has no resident conclusion. The corrected form is already committed."
            ),
            corrected=True,
            prior="vacuous-memory-conclusion",
        ),
        _component(
            "dependency-closure",
            _AFTER_CORRECTION,
            (
                "src/patchpilot_intelligence_evals/runtime_dependency_closure.py",
                "candidates/authorization/track8b-r1-dependency-mount-defect.json",
            ),
            (
                "runtime_dependency_closure.py is the corrected closure. "
                "No new code fix is required."
            ),
            corrected=True,
            prior="missing-runtime-dependency-mount",
        ),
        _component(
            "deterministic-case-selection",
            "reusable-unchanged",
            (
                "src/patchpilot_intelligence_evals/diagnostic_case_selection.py",
                "docs/architecture/diagnostic-case-selection.md",
            ),
            "diagnostic_case_selection.py selects the minimum case id in each committed category.",
        ),
        _component(
            "digest-verification",
            "reusable-unchanged",
            (
                "src/patchpilot_intelligence_evals/artifact_verification.py",
                "src/patchpilot_intelligence_evals/runtime_artifact_verification.py",
                "docs/architecture/model-artifact-verification.md",
            ),
            "Digest verification compares names, sizes, and SHA-256 values. The comparison stays.",
        ),
        _component(
            "external-cache-state-machine",
            _RESET,
            (
                "src/patchpilot_intelligence_evals/artifact_cache.py",
                "src/patchpilot_intelligence_evals/cache_recovery.py",
                "docs/architecture/external-artifact-cache.md",
                "docs/architecture/artifact-cache-recovery.md",
            ),
            (
                "The cache classifies quarantine, verified, rejected, and indeterminate "
                "attempts. A later candidate opens a new attempt."
            ),
        ),
        _component(
            "extraction-and-parsing-diagnostics",
            "reusable-unchanged",
            (
                "src/patchpilot_intelligence_evals/output_extraction.py",
                "src/patchpilot_intelligence_evals/response_diagnostics.py",
            ),
            "Extraction, parse, and schema diagnostics stay distinct stages.",
        ),
        _component(
            "failure-attribution",
            "reusable-unchanged",
            (
                "src/patchpilot_intelligence_evals/failure_attribution.py",
                "src/patchpilot_intelligence_evals/schema_diagnostic_attribution.py",
                "docs/architecture/run-failure-attribution.md",
            ),
            "Failure attribution assigns one authority from retained diagnostics. The rules stay.",
        ),
        _component(
            "hardened-execution",
            "reusable-unchanged",
            (
                "src/patchpilot_intelligence_evals/hardened_execution.py",
                "docs/architecture/hardened-execution.md",
            ),
            (
                "hardened_execution.py is the bubblewrap and systemd-user-scope boundary. "
                "The launcher stays in place."
            ),
        ),
        _component(
            "immutable-result-storage",
            _RESET,
            (
                "src/patchpilot_intelligence_evals/result_store.py",
                "docs/architecture/result-retention.md",
            ),
            (
                "result_store.py refuses to replace an existing result. A later candidate "
                "uses a new empty result root outside historical result-root classes."
            ),
        ),
        _component(
            "measured-peaks",
            CARRYOVER_CLASSIFICATION,
            (
                "src/patchpilot_intelligence_evals/memory_evidence_review.py",
                "docs/architecture/fp32-memory-measurement.md",
            ),
            "The resident peaks for this candidate stay evidence.",
        ),
        _component(
            "monotonic-post-exit-sampling",
            _AFTER_CORRECTION,
            (
                "src/patchpilot_intelligence_evals/cgroup_memory.py",
                "candidates/authorization/track8b-r2-cgroup-sampling-defect.json",
                "candidates/authorization/track9a-telemetry-finalization-defect.json",
            ),
            (
                "cgroup_memory.py keeps a complete window after the child exits. "
                "The corrected sampler is already committed."
            ),
            corrected=True,
            prior="post-exit-read-downgrade",
        ),
        _component(
            "onnx-adapter-contract",
            _RESET,
            (
                "src/patchpilot_intelligence_evals/runtime_adapter_contract.py",
                "docs/architecture/runtime-adapter-contract.md",
            ),
            (
                "runtime_adapter_contract.py separates source artifacts from an ONNX graph. "
                "Rebind the graph."
            ),
        ),
        _component(
            "pre-correction-dependency-mount",
            "obsolete",
            ("candidates/authorization/track8b-r1-dependency-mount-defect.json",),
            (
                "missing-runtime-dependency-mount is the pre-correction disposition "
                "and stays obsolete."
            ),
            corrected=True,
            prior="missing-runtime-dependency-mount",
        ),
        _component(
            "pre-correction-memory-conclusion",
            "obsolete",
            ("candidates/authorization/track8b-r1-memory-conclusion-defect.json",),
            "vacuous-memory-conclusion is the pre-correction disposition and stays obsolete.",
            corrected=True,
            prior="vacuous-memory-conclusion",
        ),
        _component(
            "pre-correction-post-exit-downgrade",
            "obsolete",
            (
                "candidates/authorization/track9a-telemetry-finalization-defect.json",
                "candidates/authorization/track8b-r2-cgroup-sampling-defect.json",
            ),
            "post-exit-read-downgrade is the pre-correction disposition and stays obsolete.",
            corrected=True,
            prior="post-exit-read-downgrade",
        ),
        _component(
            "protected-ci",
            "reusable-unchanged",
            (
                ".github/workflows/validate.yml",
                ".github/workflows/codeql.yml",
                ".github/workflows/dependency-review.yml",
                "docs/architecture/protected-repository-validation.md",
            ),
            "The protected workflows keep their event and permission boundaries.",
        ),
        _component(
            "raw-output-retention",
            _RESET,
            (
                "src/patchpilot_intelligence_evals/bounded_raw_output.py",
                "docs/architecture/bounded-raw-output-retention.md",
            ),
            "bounded_raw_output.py seals stdout and stderr for one attempt. Retain a new byte set.",
        ),
        _component(
            "repository-contracts",
            "reusable-unchanged",
            (
                ".github/workflows/validate.yml",
                "docs/architecture/protected-repository-validation.md",
            ),
            "The Repository Contracts job validates committed records. The job stays in place.",
        ),
        _component(
            "runtime-staging",
            "reusable-unchanged",
            (
                "src/patchpilot_intelligence_evals/runtime_staging.py",
                "docs/architecture/external-runtime-staging.md",
            ),
            "runtime_staging.py classifies the runtime inventory. The staging procedure stays.",
        ),
        _component(
            "template-compatibility",
            _RESET,
            (
                "src/patchpilot_intelligence_evals/template_compatibility.py",
                "docs/architecture/template-compatibility.md",
                "candidates/authorization/track8b-template-compatibility-defect.json",
            ),
            "template_compatibility.py checks one explicit template subset. Rebind the template.",
        ),
        _component(
            "track5-copy-promotion",
            "obsolete",
            (
                "src/patchpilot_intelligence_evals/artifact_cache.py",
                "docs/architecture/atomic-artifact-promotion.md",
            ),
            (
                "artifact_cache.py promote_attempt copies bytes into verified and then "
                "removes quarantine. The atomic promoter does not call it."
            ),
            prior="copy-promotion",
        ),
        _component(
            "verification-seals",
            _RESET,
            (
                "src/patchpilot_intelligence_evals/verification_seal.py",
                "docs/architecture/atomic-artifact-promotion.md",
            ),
            (
                "verification_seal.py seals one directory in place. "
                "A later candidate seals a new file set."
            ),
        ),
    ]
    ids = [str(row["componentId"]) for row in rows]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        raise MeasurementError("component-inventory")
    return rows


def _carryover() -> list[dict[str, str]]:
    pairs = [
        ("attempt-id", CANDIDATE_ATTEMPT),
        ("attempt-id", RUNTIME_ATTEMPT),
        ("attempt-id", ARCHIVE_ATTEMPT),
        ("candidate-model-id", LFM_MODEL_ID),
        ("consumed-plan-digest", APPROVED_PLAN_DIGEST),
        ("consumed-plan-digest", CONSUMED_RETRY_PLAN_DIGEST),
        ("consumed-plan-digest", R2_PLAN_DIGEST),
        ("consumed-plan-digest", CORPUS_PLAN_DIGEST),
        ("consumed-plan-digest", TRACK10A_PLAN_DIGEST),
        ("onnx-revision", LFM_ONNX_REVISION),
        ("replacement-plan-digest", NOT_ISSUED),
        ("result-root-class", MEASUREMENT_RESULT_CLASS),
        ("result-root-class", RETRY_RESULT_CLASS),
        ("result-root-class", INFERENCE_RESULT_CLASS),
        ("result-root-class", CORPUS_RESULT_CLASS),
        ("result-root-class", DIAGNOSTIC_RESULT_CLASS),
        ("source-revision", LFM_SOURCE_REVISION),
        *[("track10a-run-id", run_id) for run_id in TRACK10A_RUN_IDS],
    ]
    return [
        {
            "classification": CARRYOVER_CLASSIFICATION,
            "kind": kind,
            "value": value,
        }
        for kind, value in sorted(pairs)
    ]


def _requirement(requirement_id: str, scope: str, statement: str) -> dict[str, str]:
    if "/" in statement or len(statement) > 240:
        raise MeasurementError("identity")
    return {"requirementId": requirement_id, "scope": scope, "statement": statement}


def _resets() -> list[dict[str, str]]:
    rows = [
        _requirement(
            "freeze-candidate-disposition",
            "in-principle",
            "Leave this candidate's disposition frozen.",
        ),
        _requirement(
            "later-session-plan-approval-result-root",
            "in-principle",
            "Create a plan, an approval, and a result root only in a later Session.",
        ),
        _requirement(
            "measure-memory-again",
            "in-principle",
            "Measure memory again for a later candidate.",
        ),
        _requirement(
            "new-artifact-reservation",
            "in-principle",
            "Reserve artifacts from the new file set.",
        ),
        _requirement(
            "new-cache-attempt",
            "in-principle",
            "Open a new cache attempt.",
        ),
        _requirement(
            "new-discovery-record",
            "in-principle",
            "Record a new discovery record.",
        ),
        _requirement(
            "new-empty-result-root",
            "in-principle",
            (
                "Use a new empty result root outside the prior roots of the "
                "historical result-root classes."
            ),
        ),
        _requirement(
            "new-verification-seal",
            "in-principle",
            "Seal the new file set.",
        ),
        _requirement(
            "preserve-historical-records",
            "in-principle",
            "Preserve historical records.",
        ),
        _requirement(
            "rebind-template-tokenizer-onnx-graph",
            "in-principle",
            "Rebind the template, the tokenizer, and the ONNX graph.",
        ),
        _requirement(
            "rerun-case-selection-when-authorized",
            "in-principle",
            "Select cases again when a later diagnostic is authorized.",
        ),
        _requirement(
            "use-corrected-dependency-closure",
            "in-principle",
            "Use the corrected dependency closure.",
        ),
        _requirement(
            "use-corrected-post-exit-sampler",
            "in-principle",
            "Use the corrected post-exit sampler.",
        ),
    ]
    ids = [row["requirementId"] for row in rows]
    if ids != sorted(ids):
        raise MeasurementError("execution-instructions")
    return rows


def _regressions() -> list[dict[str, str]]:
    rows = [
        _requirement(
            "candidate-const-separation",
            "recorded",
            "A second candidate id fails the candidate const.",
        ),
        _requirement(
            "closed-classification-enum",
            "recorded",
            "Every classification stays inside the closed enum.",
        ),
        _requirement(
            "component-id-completeness",
            "recorded",
            "The eighteen expected component ids are present once.",
        ),
        _requirement(
            "copy-promotion-not-unchanged",
            "recorded",
            "Track 5 copy promotion stays obsolete.",
        ),
        _requirement(
            "no-absolute-path",
            "recorded",
            "The sealed document contains no absolute path.",
        ),
        _requirement(
            "no-plan-approval-or-result-root",
            "recorded",
            "This inventory issues no plan digest, approval, or result root.",
        ),
        _requirement(
            "pre-correction-not-unchanged",
            "recorded",
            "Pre-correction dispositions stay outside reusable-unchanged.",
        ),
        _requirement(
            "prohibited-carryover-not-reusable",
            "recorded",
            "Consumed plan digests, attempt ids, and Track 10A run ids stay non-reusable.",
        ),
    ]
    ids = [row["requirementId"] for row in rows]
    if ids != sorted(ids):
        raise MeasurementError("execution-instructions")
    return rows
