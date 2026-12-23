"""Deterministic command line for corpus checks, baseline, and candidates."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from patchpilot_intelligence_evals.acquired_artifact_validation import ArtifactValidationError
from patchpilot_intelligence_evals.acquisition_authorization import (
    AcquisitionError,
    load_track6_authorization,
)
from patchpilot_intelligence_evals.acquisition_closeout import CloseoutError
from patchpilot_intelligence_evals.acquisition_executor_cli import (
    VALIDATION as EXECUTOR_REHEARSAL_VALIDATION,
)
from patchpilot_intelligence_evals.acquisition_executor_cli import (
    handle as handle_executor_rehearsal,
)
from patchpilot_intelligence_evals.acquisition_executor_cli import (
    register as register_executor_rehearsal,
)
from patchpilot_intelligence_evals.acquisition_executor_contract import ContractError
from patchpilot_intelligence_evals.acquisition_plan import PlanError
from patchpilot_intelligence_evals.acquisition_preflight import PreflightError
from patchpilot_intelligence_evals.acquisition_runner import TransferError
from patchpilot_intelligence_evals.artifact_budget import BudgetError, load_artifact_budget
from patchpilot_intelligence_evals.artifact_cache import CacheError, load_cache_policy
from patchpilot_intelligence_evals.artifact_verification import (
    VerificationError,
    load_verification_manifest,
)
from patchpilot_intelligence_evals.atomic_promotion import (
    PromotionError,
    load_attempt_template,
    load_receipt_template,
    run_synthetic_storage_check,
)
from patchpilot_intelligence_evals.cache_cleanup import CleanupError
from patchpilot_intelligence_evals.cache_recovery import RecoveryError, load_recovery_template
from patchpilot_intelligence_evals.candidate_discovery import (
    DiscoveryError,
    load_candidate_discovery,
)
from patchpilot_intelligence_evals.candidate_eligibility import (
    EligibilityError,
    load_candidate_eligibility,
)
from patchpilot_intelligence_evals.candidate_evaluation import evaluate_candidate
from patchpilot_intelligence_evals.candidate_format_resolution import (
    FormatResolutionError,
    load_format_resolution,
)
from patchpilot_intelligence_evals.candidate_inventory_cli import (
    VALIDATION as INVENTORY_CANONICALIZATION_VALIDATION,
)
from patchpilot_intelligence_evals.candidate_inventory_cli import (
    handle as handle_inventory_canonicalization,
)
from patchpilot_intelligence_evals.candidate_inventory_cli import (
    register as register_inventory_canonicalization,
)
from patchpilot_intelligence_evals.candidate_inventory_verification import (
    InventoryVerificationError,
)
from patchpilot_intelligence_evals.candidate_manifest import ManifestError, load_manifest
from patchpilot_intelligence_evals.candidate_staging import CandidateStagingError
from patchpilot_intelligence_evals.comparison import compare_results
from patchpilot_intelligence_evals.conversion_plan import ConversionPlanError, load_conversion_plan
from patchpilot_intelligence_evals.corpus import CorpusError, canonical_dumps, validate_corpus
from patchpilot_intelligence_evals.corpus_continuation_cli import EXECUTE as CONTINUATION_EXECUTE
from patchpilot_intelligence_evals.corpus_continuation_cli import (
    VALIDATION as CONTINUATION_VALIDATION,
)
from patchpilot_intelligence_evals.corpus_continuation_cli import handle as handle_continuation
from patchpilot_intelligence_evals.corpus_continuation_cli import register as register_continuation
from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    VALIDATION as TRACK12N_PLAN_VALIDATION,
)
from patchpilot_intelligence_evals.corrected_abi_acquisition import CorrectedAbiError
from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    handle as handle_track12n_plan,
)
from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    register as register_track12n_plan,
)
from patchpilot_intelligence_evals.corrected_abi_execution import (
    EXECUTE as TRACK12N_ACQUIRE,
)
from patchpilot_intelligence_evals.corrected_abi_execution import (
    handle as handle_track12n_acquire,
)
from patchpilot_intelligence_evals.corrected_abi_execution import (
    register as register_track12n_acquire,
)
from patchpilot_intelligence_evals.corrected_abi_preflight import (
    EXECUTE as TRACK12N_EXECUTE,
)
from patchpilot_intelligence_evals.corrected_abi_preflight import (
    VALIDATION as TRACK12N_PREFLIGHT_VALIDATION,
)
from patchpilot_intelligence_evals.corrected_abi_preflight import (
    handle as handle_track12n,
)
from patchpilot_intelligence_evals.corrected_abi_preflight import (
    register as register_track12n,
)
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    VALIDATION as TRACK12F_VALIDATION,
)
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    CorrectedPlanError,
)
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    handle as handle_track12f,
)
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    register as register_track12f,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    EXECUTE as TRACK12G_EXECUTE,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    VALIDATION as TRACK12G_VALIDATION,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    CorrectedPreflightError,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    handle as handle_track12g,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    register as register_track12g,
)
from patchpilot_intelligence_evals.cpu_provider_abi import CpuProviderAbiError
from patchpilot_intelligence_evals.cpu_provider_abi_cli import (
    VALIDATION as TRACK12M_VALIDATION,
)
from patchpilot_intelligence_evals.cpu_provider_abi_cli import handle as handle_track12m
from patchpilot_intelligence_evals.cpu_provider_abi_cli import register as register_track12m
from patchpilot_intelligence_evals.dependency_architecture_policy import (
    DependencyPolicyError,
    validate_dependency_policy,
)
from patchpilot_intelligence_evals.direct_onnx_evidence import (
    OnnxEvidenceError,
    load_direct_onnx_evidence,
)
from patchpilot_intelligence_evals.evaluator import evaluate_baseline
from patchpilot_intelligence_evals.evidence_closure import EvidenceError, load_closure
from patchpilot_intelligence_evals.execution_attestation import (
    AttestationError,
    load_attestation,
    load_readiness,
    validate_attestation,
)
from patchpilot_intelligence_evals.execution_attestation import (
    load_profile as load_hardened_profile,
)
from patchpilot_intelligence_evals.explanation_suitability import (
    SuitabilityError,
    load_explanation_suitability,
)
from patchpilot_intelligence_evals.finalist_budget import (
    FinalistBudgetError,
    load_finalist_budget,
)
from patchpilot_intelligence_evals.finalist_eligibility import (
    FinalistEligibilityError,
    load_finalist_eligibility,
)
from patchpilot_intelligence_evals.finalist_onnx import FinalistOnnxError, load_finalist_onnx
from patchpilot_intelligence_evals.finalist_tokenizer import (
    FinalistTokenizerError,
    load_finalist_tokenizer,
)
from patchpilot_intelligence_evals.hardened_execution import (
    HardenedExecutionError,
    visibility_summary,
)
from patchpilot_intelligence_evals.hardened_load_proof import LoadProofError
from patchpilot_intelligence_evals.implementation_review import ReviewError, load_review
from patchpilot_intelligence_evals.inference_retry_cli import EXECUTE as INFERENCE_EXECUTE
from patchpilot_intelligence_evals.inference_retry_cli import VALIDATION as INFERENCE_VALIDATION
from patchpilot_intelligence_evals.inference_retry_cli import handle as handle_inference
from patchpilot_intelligence_evals.inference_retry_cli import register as register_inference
from patchpilot_intelligence_evals.isolation_profile import IsolationError, load_profile
from patchpilot_intelligence_evals.live_acquisition_readiness import ReadinessError
from patchpilot_intelligence_evals.live_acquisition_readiness_cli import (
    VALIDATION as READINESS_VALIDATION,
)
from patchpilot_intelligence_evals.live_acquisition_readiness_cli import (
    handle as handle_readiness,
)
from patchpilot_intelligence_evals.live_acquisition_readiness_cli import (
    register as register_readiness,
)
from patchpilot_intelligence_evals.measurement_authorization import (
    MeasurementAuthorizationError,
    load_measurement_authorization,
)
from patchpilot_intelligence_evals.measurement_cli import EXECUTE as MEASUREMENT_EXECUTE
from patchpilot_intelligence_evals.measurement_cli import VALIDATION as MEASUREMENT_VALIDATION
from patchpilot_intelligence_evals.measurement_cli import handle as handle_measurement
from patchpilot_intelligence_evals.measurement_cli import register as register_measurement
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.measurement_retry_cli import EXECUTE as RETRY_EXECUTE
from patchpilot_intelligence_evals.measurement_retry_cli import VALIDATION as RETRY_VALIDATION
from patchpilot_intelligence_evals.measurement_retry_cli import handle as handle_retry
from patchpilot_intelligence_evals.measurement_retry_cli import register as register_retry
from patchpilot_intelligence_evals.memory_budget import MemoryBudgetError, load_memory_budget
from patchpilot_intelligence_evals.memory_evidence import MemoryEvidenceError, load_memory_evidence
from patchpilot_intelligence_evals.memory_model import MemoryModelError, load_memory_model
from patchpilot_intelligence_evals.network_guard import (
    BoundaryError,
    assert_inside_repository,
    network_guard,
)
from patchpilot_intelligence_evals.operator_acquisition_readiness import OperatorReadinessError
from patchpilot_intelligence_evals.operator_acquisition_readiness_cli import (
    VALIDATION as OPERATOR_READINESS_VALIDATION,
)
from patchpilot_intelligence_evals.operator_acquisition_readiness_cli import (
    handle as handle_operator_readiness,
)
from patchpilot_intelligence_evals.operator_acquisition_readiness_cli import (
    register as register_operator_readiness,
)
from patchpilot_intelligence_evals.protocol import ProtocolError
from patchpilot_intelligence_evals.real_candidate_manifest import load_offline_manifest
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    VALIDATION as TRACK12J_VALIDATION,
)
from patchpilot_intelligence_evals.restored_runtime_source_authority import ConfirmationError
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    handle as handle_track12j,
)
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    register as register_track12j,
)
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    VALIDATION as TRACK12L_PLAN_VALIDATION,
)
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    RestoredPlanError,
)
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    handle as handle_track12l_plan,
)
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    register as register_track12l_plan,
)
from patchpilot_intelligence_evals.restored_source_execution import (
    EXECUTE as TRACK12L_ACQUIRE,
)
from patchpilot_intelligence_evals.restored_source_execution import (
    handle as handle_track12l_acquire,
)
from patchpilot_intelligence_evals.restored_source_execution import (
    register as register_track12l_acquire,
)
from patchpilot_intelligence_evals.restored_source_preflight import (
    EXECUTE as TRACK12L_EXECUTE,
)
from patchpilot_intelligence_evals.restored_source_preflight import (
    VALIDATION as TRACK12L_PREFLIGHT_VALIDATION,
)
from patchpilot_intelligence_evals.restored_source_preflight import (
    RestoredPreflightError,
)
from patchpilot_intelligence_evals.restored_source_preflight import (
    handle as handle_track12l,
)
from patchpilot_intelligence_evals.restored_source_preflight import (
    register as register_track12l,
)
from patchpilot_intelligence_evals.result_store import (
    ResultStoreError,
    read_execution_result,
    read_validated_artifact,
    write_canonical,
)
from patchpilot_intelligence_evals.runtime_adapter_contract import (
    AdapterError,
    load_adapter_contract,
)
from patchpilot_intelligence_evals.runtime_artifact_verification import (
    RuntimeVerificationError,
)
from patchpilot_intelligence_evals.runtime_artifact_verification import (
    load_verification_manifest as load_runtime_verification_manifest,
)
from patchpilot_intelligence_evals.runtime_authorization import (
    RuntimeAuthorizationError,
    load_assessment,
    load_authorization,
)
from patchpilot_intelligence_evals.runtime_cache import RuntimeCacheError, load_runtime_policy
from patchpilot_intelligence_evals.runtime_path_decision import (
    VALIDATION as TRACK12I_VALIDATION,
)
from patchpilot_intelligence_evals.runtime_path_decision import DecisionError
from patchpilot_intelligence_evals.runtime_path_decision import handle as handle_track12i
from patchpilot_intelligence_evals.runtime_path_decision import register as register_track12i
from patchpilot_intelligence_evals.runtime_security import (
    RuntimeSecurityError,
)
from patchpilot_intelligence_evals.runtime_security import (
    load_assessment as load_runtime_security_assessment,
)
from patchpilot_intelligence_evals.runtime_security import (
    load_authorization as load_runtime_authorization_v2,
)
from patchpilot_intelligence_evals.runtime_source_authority import (
    VALIDATION as TRACK12H_VALIDATION,
)
from patchpilot_intelligence_evals.runtime_source_authority import (
    SourceAuthorityError,
)
from patchpilot_intelligence_evals.runtime_source_authority import handle as handle_track12h
from patchpilot_intelligence_evals.runtime_source_authority import register as register_track12h
from patchpilot_intelligence_evals.runtime_staging import RuntimeStagingError
from patchpilot_intelligence_evals.runtime_tag_target_authority import (
    VALIDATION as TRACK12K_VALIDATION,
)
from patchpilot_intelligence_evals.runtime_tag_target_authority import TagTargetError
from patchpilot_intelligence_evals.runtime_tag_target_authority import handle as handle_track12k
from patchpilot_intelligence_evals.runtime_tag_target_authority import register as register_track12k
from patchpilot_intelligence_evals.sandbox_capabilities import (
    SandboxCapabilityError,
    load_capability_report,
)
from patchpilot_intelligence_evals.schema_diagnostic_cli import EXECUTE as DIAGNOSTIC_EXECUTE
from patchpilot_intelligence_evals.schema_diagnostic_cli import (
    VALIDATION as DIAGNOSTIC_VALIDATION,
)
from patchpilot_intelligence_evals.schema_diagnostic_cli import handle as handle_diagnostic
from patchpilot_intelligence_evals.schema_diagnostic_cli import register as register_diagnostic
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root
from patchpilot_intelligence_evals.storage_budget import StorageBudgetError, load_storage_policy
from patchpilot_intelligence_evals.subprocess_compatibility import (
    SubprocessError,
    load_subprocess_compatibility,
)
from patchpilot_intelligence_evals.suitability_contract import (
    SuitabilityContractError,
    load_suitability_contract,
)
from patchpilot_intelligence_evals.suitability_evidence import (
    SuitabilityEvidenceError,
    load_suitability_evidence,
)
from patchpilot_intelligence_evals.tokenizer_eligibility import (
    TokenizerError,
    load_tokenizer_eligibility,
)
from patchpilot_intelligence_evals.track6a_review import Track6AReviewError
from patchpilot_intelligence_evals.track6a_review import load_review as load_track6a_review
from patchpilot_intelligence_evals.track6c_readiness import (
    Track6CReadinessError,
    load_track6c_readiness,
)
from patchpilot_intelligence_evals.track6d_readiness import Track6DError, load_track6d_readiness
from patchpilot_intelligence_evals.track7_review import Track7ReviewError, load_track7_review
from patchpilot_intelligence_evals.track7_selection import (
    Track7SelectionError,
    load_track7_selection,
)
from patchpilot_intelligence_evals.track7a_review import Track7AReviewError, load_track7a_review
from patchpilot_intelligence_evals.track7b_review import Track7BReviewError, load_track7b_review
from patchpilot_intelligence_evals.track8_authorization import (
    Track8AuthorizationError,
    load_track8_authorization,
)
from patchpilot_intelligence_evals.track8a_cli import OUTSIDE_GUARD
from patchpilot_intelligence_evals.track8a_cli import handle as handle_track8a
from patchpilot_intelligence_evals.track8a_evidence import EvidenceError as Track8AEvidenceError
from patchpilot_intelligence_evals.track8a_readiness import (
    Track8AReadinessError,
    load_budget_recalculation,
    load_track8a_readiness,
)
from patchpilot_intelligence_evals.track8a_review import Track8AReviewError
from patchpilot_intelligence_evals.track8b_prerequisites import PrerequisiteError
from patchpilot_intelligence_evals.track8b_readiness import (
    Track8BReadinessError,
    load_track8b_readiness,
)
from patchpilot_intelligence_evals.track9_review_cli import VALIDATION as TRACK9_VALIDATION
from patchpilot_intelligence_evals.track9_review_cli import handle as handle_track9
from patchpilot_intelligence_evals.track9_review_cli import register as register_track9
from patchpilot_intelligence_evals.track10_review_cli import VALIDATION as TRACK10_VALIDATION
from patchpilot_intelligence_evals.track10_review_cli import handle as handle_track10
from patchpilot_intelligence_evals.track10_review_cli import register as register_track10
from patchpilot_intelligence_evals.track11_review_cli import VALIDATION as TRACK11_VALIDATION
from patchpilot_intelligence_evals.track11_review_cli import handle as handle_track11
from patchpilot_intelligence_evals.track11_review_cli import register as register_track11
from patchpilot_intelligence_evals.track11a_review_cli import VALIDATION as TRACK11A_VALIDATION
from patchpilot_intelligence_evals.track11a_review_cli import handle as handle_track11a
from patchpilot_intelligence_evals.track11a_review_cli import register as register_track11a
from patchpilot_intelligence_evals.track12_review_cli import VALIDATION as TRACK12_VALIDATION
from patchpilot_intelligence_evals.track12_review_cli import handle as handle_track12
from patchpilot_intelligence_evals.track12_review_cli import register as register_track12
from patchpilot_intelligence_evals.track12a_review_cli import VALIDATION as TRACK12A_VALIDATION
from patchpilot_intelligence_evals.track12a_review_cli import handle as handle_track12a
from patchpilot_intelligence_evals.track12a_review_cli import register as register_track12a
from patchpilot_intelligence_evals.track12b_review_cli import VALIDATION as TRACK12B_VALIDATION
from patchpilot_intelligence_evals.track12b_review_cli import handle as handle_track12b
from patchpilot_intelligence_evals.track12b_review_cli import register as register_track12b
from patchpilot_intelligence_evals.track12c_review_cli import VALIDATION as TRACK12C_VALIDATION
from patchpilot_intelligence_evals.track12c_review_cli import handle as handle_track12c
from patchpilot_intelligence_evals.track12c_review_cli import register as register_track12c
from patchpilot_intelligence_evals.track12d_review_cli import VALIDATION as TRACK12D_VALIDATION
from patchpilot_intelligence_evals.track12d_review_cli import handle as handle_track12d
from patchpilot_intelligence_evals.track12d_review_cli import register as register_track12d
from patchpilot_intelligence_evals.track12e_review_cli import EXECUTE as TRACK12E_EXECUTE
from patchpilot_intelligence_evals.track12e_review_cli import VALIDATION as TRACK12E_VALIDATION
from patchpilot_intelligence_evals.track12e_review_cli import handle as handle_track12e
from patchpilot_intelligence_evals.track12e_review_cli import register as register_track12e
from patchpilot_intelligence_evals.track12f_implementation_review import (
    ReviewError as Track12FReviewError,
)
from patchpilot_intelligence_evals.track12f_review_cli import (
    VALIDATION as TRACK12F_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12f_review_cli import handle as handle_track12f_review
from patchpilot_intelligence_evals.track12f_review_cli import register as register_track12f_review
from patchpilot_intelligence_evals.track12g_implementation_review import (
    ReviewError as Track12GReviewError,
)
from patchpilot_intelligence_evals.track12g_review_cli import (
    VALIDATION as TRACK12G_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12g_review_cli import handle as handle_track12g_review
from patchpilot_intelligence_evals.track12g_review_cli import register as register_track12g_review
from patchpilot_intelligence_evals.track12h_implementation_review import (
    ReviewError as Track12HReviewError,
)
from patchpilot_intelligence_evals.track12h_review_cli import (
    VALIDATION as TRACK12H_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12h_review_cli import handle as handle_track12h_review
from patchpilot_intelligence_evals.track12h_review_cli import register as register_track12h_review
from patchpilot_intelligence_evals.track12i_implementation_review import (
    ReviewError as Track12IReviewError,
)
from patchpilot_intelligence_evals.track12i_review_cli import (
    VALIDATION as TRACK12I_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12i_review_cli import handle as handle_track12i_review
from patchpilot_intelligence_evals.track12i_review_cli import register as register_track12i_review
from patchpilot_intelligence_evals.track12j_implementation_review import (
    ReviewError as Track12JReviewError,
)
from patchpilot_intelligence_evals.track12j_review_cli import (
    VALIDATION as TRACK12J_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12j_review_cli import handle as handle_track12j_review
from patchpilot_intelligence_evals.track12j_review_cli import register as register_track12j_review
from patchpilot_intelligence_evals.track12k_implementation_review import (
    ReviewError as Track12KReviewError,
)
from patchpilot_intelligence_evals.track12k_review_cli import (
    VALIDATION as TRACK12K_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12k_review_cli import handle as handle_track12k_review
from patchpilot_intelligence_evals.track12k_review_cli import register as register_track12k_review
from patchpilot_intelligence_evals.track12l_implementation_review import (
    ReviewError as Track12LReviewError,
)
from patchpilot_intelligence_evals.track12l_review_cli import (
    VALIDATION as TRACK12L_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12l_review_cli import handle as handle_track12l_review
from patchpilot_intelligence_evals.track12l_review_cli import register as register_track12l_review
from patchpilot_intelligence_evals.track12m_implementation_review import (
    ReviewError as Track12MReviewError,
)
from patchpilot_intelligence_evals.track12m_review_cli import (
    VALIDATION as TRACK12M_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12m_review_cli import handle as handle_track12m_review
from patchpilot_intelligence_evals.track12m_review_cli import register as register_track12m_review
from patchpilot_intelligence_evals.track12n_implementation_review import (
    ReviewError as Track12NReviewError,
)
from patchpilot_intelligence_evals.track12n_review_cli import (
    VALIDATION as TRACK12N_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12n_review_cli import handle as handle_track12n_review
from patchpilot_intelligence_evals.track12n_review_cli import register as register_track12n_review
from patchpilot_intelligence_evals.track12o_implementation_review import (
    ReviewError as Track12OReviewError,
)
from patchpilot_intelligence_evals.track12o_review_cli import (
    VALIDATION as TRACK12O_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12o_review_cli import handle as handle_track12o_review
from patchpilot_intelligence_evals.track12o_review_cli import register as register_track12o_review
from patchpilot_intelligence_evals.track12p1_implementation_review import (
    ReviewError as Track12P1ReviewError,
)
from patchpilot_intelligence_evals.track12p1_review_cli import (
    VALIDATION as TRACK12P1_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12p1_review_cli import handle as handle_track12p1_review
from patchpilot_intelligence_evals.track12p1_review_cli import register as register_track12p1_review
from patchpilot_intelligence_evals.track12p2_implementation_review import (
    ReviewError as Track12P2ReviewError,
)
from patchpilot_intelligence_evals.track12p2_review_cli import (
    VALIDATION as TRACK12P2_REVIEW_VALIDATION,
)
from patchpilot_intelligence_evals.track12p2_review_cli import handle as handle_track12p2_review
from patchpilot_intelligence_evals.track12p2_review_cli import register as register_track12p2_review
from patchpilot_intelligence_evals.verification_seal import SealError, load_seal_template
from patchpilot_intelligence_evals.workflow_policy import (
    WorkflowPolicyError,
    validate_workflow_policy,
)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="patchpilot-evals")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("corpus-validation")
    evaluation = commands.add_parser("baseline-evaluation")
    evaluation.add_argument("--output", default=None)
    manifest = commands.add_parser("candidate-manifest-validation")
    manifest.add_argument("--manifest", required=True)
    real_manifest = commands.add_parser("real-candidate-manifest-validation")
    real_manifest.add_argument("--manifest", required=True)
    commands.add_parser("artifact-cache-policy-validation")
    verification = commands.add_parser("artifact-verification-validation")
    verification.add_argument("--manifest", required=True)
    commands.add_parser("runtime-assessment-validation")
    commands.add_parser("runtime-authorization-validation")
    commands.add_parser("isolation-profile-validation")
    commands.add_parser("evidence-closure-validation")
    commands.add_parser("track6-authorization-validation")
    commands.add_parser("track5-review-validation")
    commands.add_parser("sandbox-capability-validation")
    commands.add_parser("hardened-execution-profile-validation")
    commands.add_parser("hardened-fixture-execution")
    attestation = commands.add_parser("execution-attestation-validation")
    attestation.add_argument("--attestation", default=None)
    commands.add_parser("runtime-security-assessment-validation")
    commands.add_parser("runtime-authorization-v2-validation")
    commands.add_parser("track6b-readiness-validation")
    commands.add_parser("track6a-review-validation")
    commands.add_parser("external-runtime-cache-policy-validation")
    runtime_verification = commands.add_parser("runtime-artifact-verification-validation")
    runtime_verification.add_argument("--manifest", required=True)
    commands.add_parser("runtime-adapter-contract-validation")
    commands.add_parser("candidate-format-resolution-validation")
    commands.add_parser("onnx-conversion-plan-validation")
    commands.add_parser("track6c-readiness-validation")
    commands.add_parser("candidate-eligibility-validation")
    commands.add_parser("tokenizer-eligibility-validation")
    commands.add_parser("direct-onnx-evidence-validation")
    commands.add_parser("artifact-budget-validation")
    commands.add_parser("bounded-subprocess-compatibility-validation")
    commands.add_parser("track6d-readiness-validation")
    commands.add_parser("candidate-discovery-validation")
    commands.add_parser("finalist-eligibility-validation")
    commands.add_parser("finalist-tokenizer-validation")
    commands.add_parser("finalist-direct-onnx-validation")
    commands.add_parser("finalist-artifact-budget-validation")
    commands.add_parser("finalist-explanation-suitability-validation")
    commands.add_parser("track7-selection-validation")
    commands.add_parser("track8-acquisition-authorization-validation")
    commands.add_parser("track7-review-validation")
    commands.add_parser("artifact-storage-policy-validation")
    commands.add_parser("artifact-verification-seal-validation")
    commands.add_parser("artifact-promotion-attempt-validation")
    commands.add_parser("artifact-promotion-receipt-validation")
    commands.add_parser("artifact-recovery-decision-validation")
    commands.add_parser("artifact-budget-recalculation-validation")
    commands.add_parser("track8a-storage-readiness-validation")
    commands.add_parser("track7a-review-validation")
    commands.add_parser("candidate-memory-model-validation")
    commands.add_parser("candidate-memory-evidence-validation")
    commands.add_parser("candidate-memory-budget-validation")
    commands.add_parser("explanation-suitability-contract-validation")
    commands.add_parser("explanation-suitability-evidence-validation")
    commands.add_parser("controlled-measurement-authorization-validation")
    commands.add_parser("track8b-readiness-validation")
    commands.add_parser("track7b-review-validation")
    commands.add_parser("acquisition-plan-validation")
    commands.add_parser("acquisition-allowlist-validation")
    commands.add_parser("acquired-runtime-manifest-validation")
    commands.add_parser("acquired-candidate-manifest-validation")
    commands.add_parser("local-artifact-digests-validation")
    commands.add_parser("hardened-load-attestation-validation")
    commands.add_parser("acquisition-closeout-validation")
    commands.add_parser("track8a-acquisition-evidence-validation")
    commands.add_parser("track8a-review-validation")
    commands.add_parser("track8b-measurement-prerequisites-validation")
    preflight = commands.add_parser("acquisition-preflight")
    preflight.add_argument("--runtime-cache", default=None)
    preflight.add_argument("--model-cache", default=None)
    acquire_runtime_command = commands.add_parser("acquire-runtime")
    acquire_runtime_command.add_argument("--runtime-cache", required=True)
    acquire_runtime_command.add_argument("--operator-approval", required=True)
    acquire_candidate_command = commands.add_parser("acquire-candidate")
    acquire_candidate_command.add_argument("--runtime-cache", required=True)
    acquire_candidate_command.add_argument("--model-cache", required=True)
    acquire_candidate_command.add_argument("--operator-approval", required=True)
    load_proof = commands.add_parser("hardened-offline-load-proof")
    load_proof.add_argument("--runtime-cache", required=True)
    load_proof.add_argument("--model-cache", required=True)
    load_proof.add_argument("--api-header", required=True)
    commands.add_parser("acquisition-closeout")
    commands.add_parser("storage-safety-synthetic-check")
    commands.add_parser("workflow-policy-validation")
    commands.add_parser("dependency-architecture-policy-validation")
    one_case = commands.add_parser("candidate-execution")
    one_case.add_argument("--manifest", required=True)
    one_case.add_argument("--case-id", required=True)
    one_case.add_argument("--output-dir", default=None)
    complete = commands.add_parser("candidate-evaluation")
    complete.add_argument("--manifest", required=True)
    complete.add_argument("--output-dir", required=True)
    result = commands.add_parser("result-validation")
    result.add_argument("--result", required=True)
    comparison_validation = commands.add_parser("comparison-validation")
    comparison_validation.add_argument("--result", required=True)
    calibration_validation = commands.add_parser("calibration-validation")
    calibration_validation.add_argument("--result", required=True)
    comparison = commands.add_parser("candidate-comparison")
    comparison.add_argument("--left", required=True)
    comparison.add_argument("--right", required=True)
    comparison.add_argument("--output-dir", default=None)
    calibration = commands.add_parser("calibration")
    calibration.add_argument("--output-dir", required=True)
    register_measurement(commands)
    register_retry(commands)
    register_inference(commands)
    register_track9(commands)
    register_continuation(commands)
    register_track10(commands)
    register_track11(commands)
    register_track11a(commands)
    register_track12(commands)
    register_track12a(commands)
    register_track12b(commands)
    register_track12c(commands)
    register_track12d(commands)
    register_track12e(commands)
    register_track12f(commands)
    register_track12f_review(commands)
    register_track12g(commands)
    register_track12g_review(commands)
    register_track12h(commands)
    register_track12h_review(commands)
    register_track12i(commands)
    register_track12i_review(commands)
    register_track12j(commands)
    register_track12j_review(commands)
    register_track12k(commands)
    register_track12k_review(commands)
    register_track12l_plan(commands)
    register_track12l(commands)
    register_track12l_acquire(commands)
    register_track12l_review(commands)
    register_track12m(commands)
    register_track12m_review(commands)
    register_track12n_plan(commands)
    register_track12n(commands)
    register_track12n_acquire(commands)
    register_track12n_review(commands)
    register_inventory_canonicalization(commands)
    register_track12o_review(commands)
    register_executor_rehearsal(commands)
    register_readiness(commands)
    register_track12p1_review(commands)
    register_operator_readiness(commands)
    register_track12p2_review(commands)
    register_diagnostic(commands)
    return parser


def _fail() -> int:
    sys.stdout.write(canonical_dumps({"status": "fail"}) + "\n")
    return 1


def _summary(payload: dict[str, Any]) -> int:
    sys.stdout.write(canonical_dumps(payload) + "\n")
    return 0


def _checked_relative(path: str) -> str:
    assert_inside_repository(path, repo_root())
    return path


def _read_optional_result(path: str) -> dict[str, Any] | None:
    root = repo_root()
    _checked_relative(path)
    try:
        return read_execution_result(path, root=root)
    except ResultStoreError as exc:
        if exc.code == "missing-result":
            return None
        raise


def _read_artifact(path: str, kind: str) -> dict[str, Any]:
    root = repo_root()
    return read_validated_artifact(_checked_relative(path), kind, root=root)


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        # The parent opens a host listener to prove network-namespace denial.
        # The in-process socket hook would hide that proof, so this command
        # stays outside it. The child still runs in the network namespace.
        if args.command == "hardened-fixture-execution":
            summary = visibility_summary()
            _summary(dict(summary))
            return 0 if summary["status"] == "ok" else 1
        if args.command in OUTSIDE_GUARD:
            return _summary(handle_track8a(args.command, args))
        if args.command in MEASUREMENT_EXECUTE:
            payload = handle_measurement(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in RETRY_EXECUTE:
            payload = handle_retry(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in INFERENCE_EXECUTE:
            payload = handle_inference(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in CONTINUATION_EXECUTE:
            payload = handle_continuation(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in DIAGNOSTIC_EXECUTE:
            payload = handle_diagnostic(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in TRACK12E_EXECUTE:
            payload = handle_track12e(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in TRACK12G_EXECUTE:
            payload = handle_track12g(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in TRACK12L_EXECUTE:
            payload = handle_track12l(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in TRACK12L_ACQUIRE:
            payload = handle_track12l_acquire(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in TRACK12N_EXECUTE:
            payload = handle_track12n(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        if args.command in TRACK12N_ACQUIRE:
            payload = handle_track12n_acquire(args.command, args)
            _summary(payload)
            return 0 if payload.get("status") == "ok" else 1
        with network_guard():
            if args.command in MEASUREMENT_VALIDATION:
                return _summary(handle_measurement(args.command, args))
            if args.command in RETRY_VALIDATION:
                return _summary(handle_retry(args.command, args))
            if args.command in INFERENCE_VALIDATION:
                return _summary(handle_inference(args.command, args))
            if args.command in TRACK9_VALIDATION:
                return _summary(handle_track9(args.command, args))
            if args.command in TRACK10_VALIDATION:
                return _summary(handle_track10(args.command, args))
            if args.command in TRACK11_VALIDATION:
                return _summary(handle_track11(args.command, args))
            if args.command in TRACK11A_VALIDATION:
                return _summary(handle_track11a(args.command, args))
            if args.command in TRACK12_VALIDATION:
                return _summary(handle_track12(args.command, args))
            if args.command in TRACK12A_VALIDATION:
                return _summary(handle_track12a(args.command, args))
            if args.command in TRACK12B_VALIDATION:
                return _summary(handle_track12b(args.command, args))
            if args.command in TRACK12C_VALIDATION:
                return _summary(handle_track12c(args.command, args))
            if args.command in TRACK12D_VALIDATION:
                return _summary(handle_track12d(args.command, args))
            if args.command in TRACK12E_VALIDATION:
                return _summary(handle_track12e(args.command, args))
            if args.command in TRACK12F_VALIDATION:
                return _summary(handle_track12f(args.command, args))
            if args.command in TRACK12F_REVIEW_VALIDATION:
                return _summary(handle_track12f_review(args.command, args))
            if args.command in TRACK12G_VALIDATION:
                return _summary(handle_track12g(args.command, args))
            if args.command in TRACK12G_REVIEW_VALIDATION:
                return _summary(handle_track12g_review(args.command, args))
            if args.command in TRACK12H_VALIDATION:
                return _summary(handle_track12h(args.command, args))
            if args.command in TRACK12H_REVIEW_VALIDATION:
                return _summary(handle_track12h_review(args.command, args))
            if args.command in TRACK12I_VALIDATION:
                return _summary(handle_track12i(args.command, args))
            if args.command in TRACK12I_REVIEW_VALIDATION:
                return _summary(handle_track12i_review(args.command, args))
            if args.command in TRACK12J_VALIDATION:
                return _summary(handle_track12j(args.command, args))
            if args.command in TRACK12J_REVIEW_VALIDATION:
                return _summary(handle_track12j_review(args.command, args))
            if args.command in TRACK12K_VALIDATION:
                return _summary(handle_track12k(args.command, args))
            if args.command in TRACK12K_REVIEW_VALIDATION:
                return _summary(handle_track12k_review(args.command, args))
            if args.command in TRACK12L_PLAN_VALIDATION:
                return _summary(handle_track12l_plan(args.command, args))
            if args.command in TRACK12L_PREFLIGHT_VALIDATION:
                return _summary(handle_track12l(args.command, args))
            if args.command in TRACK12L_REVIEW_VALIDATION:
                return _summary(handle_track12l_review(args.command, args))
            if args.command in TRACK12M_VALIDATION:
                return _summary(handle_track12m(args.command, args))
            if args.command in TRACK12M_REVIEW_VALIDATION:
                return _summary(handle_track12m_review(args.command, args))
            if args.command in TRACK12N_PLAN_VALIDATION:
                return _summary(handle_track12n_plan(args.command, args))
            if args.command in TRACK12N_PREFLIGHT_VALIDATION:
                return _summary(handle_track12n(args.command, args))
            if args.command in TRACK12N_REVIEW_VALIDATION:
                return _summary(handle_track12n_review(args.command, args))
            if args.command in INVENTORY_CANONICALIZATION_VALIDATION:
                return _summary(handle_inventory_canonicalization(args.command, args))
            if args.command in TRACK12O_REVIEW_VALIDATION:
                return _summary(handle_track12o_review(args.command, args))
            if args.command in EXECUTOR_REHEARSAL_VALIDATION:
                return _summary(handle_executor_rehearsal(args.command, args))
            if args.command in READINESS_VALIDATION:
                return _summary(handle_readiness(args.command, args))
            if args.command in TRACK12P1_REVIEW_VALIDATION:
                return _summary(handle_track12p1_review(args.command, args))
            if args.command in OPERATOR_READINESS_VALIDATION:
                return _summary(handle_operator_readiness(args.command, args))
            if args.command in TRACK12P2_REVIEW_VALIDATION:
                return _summary(handle_track12p2_review(args.command, args))
            if args.command in CONTINUATION_VALIDATION:
                return _summary(handle_continuation(args.command, args))
            if args.command in DIAGNOSTIC_VALIDATION:
                return _summary(handle_diagnostic(args.command, args))
            if args.command == "corpus-validation":
                return _summary(validate_corpus())
            if args.command == "baseline-evaluation":
                result = evaluate_baseline()
                text = canonical_dumps(result) + "\n"
                output = args.output
                if output is not None:
                    _checked_relative(str(output))
                    destination = repo_root() / str(output)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_text(text, encoding="utf-8")
                else:
                    sys.stdout.write(text)
                return 0
            if args.command == "candidate-manifest-validation":
                manifest = load_manifest(_checked_relative(str(args.manifest)))
                return _summary(
                    {
                        "status": "ok",
                        "candidateId": manifest["candidateId"],
                        "manifestDigest": manifest["manifestDigest"],
                        "productionReady": False,
                    }
                )
            if args.command == "real-candidate-manifest-validation":
                offline = load_offline_manifest(_checked_relative(str(args.manifest)))
                return _summary(
                    {
                        "status": "ok",
                        "candidateId": offline["candidateId"],
                        "candidateKind": offline["candidateKind"],
                        "acquisitionStatus": offline["acquisitionStatus"],
                        "executionStatus": offline["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "external-runtime-cache-policy-validation":
                runtime_policy = load_runtime_policy()
                return _summary(
                    {
                        "status": "ok",
                        "cacheLocation": runtime_policy["cacheLocation"],
                        "runtimeInstalled": False,
                        "acquisitionStatus": runtime_policy["acquisitionStatus"],
                        "executionStatus": runtime_policy["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "runtime-artifact-verification-validation":
                runtime_verified = load_runtime_verification_manifest(
                    _checked_relative(str(args.manifest))
                )
                return _summary(
                    {
                        "status": "ok",
                        "verificationState": runtime_verified["verificationState"],
                        "runtimeInstalled": False,
                        "acquisitionStatus": runtime_verified["acquisitionStatus"],
                        "executionStatus": runtime_verified["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "runtime-adapter-contract-validation":
                contract = load_adapter_contract()
                return _summary(
                    {
                        "status": "ok",
                        "adapterId": contract["adapterId"],
                        "adapterVersion": contract["adapterVersion"],
                        "profileId": contract["profileId"],
                        "executableModelFormat": contract["executableRuntimeModel"]["format"],
                        "realCandidateOutcome": contract["realCandidateOutcome"],
                        "runtimeInstalled": False,
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "candidate-format-resolution-validation":
                resolution = load_format_resolution()
                return _summary(
                    {
                        "status": "ok",
                        "resolutionOutcome": resolution["resolutionOutcome"],
                        "directOnnxQualified": resolution["directOnnxQualified"],
                        "selectionOutcome": resolution["selectionOutcome"],
                        "productionReady": False,
                    }
                )
            if args.command == "onnx-conversion-plan-validation":
                plan = load_conversion_plan()
                return _summary(
                    {
                        "status": "ok",
                        "authorizationOutcome": plan["authorizationOutcome"],
                        "conversionStatus": plan["conversionStatus"],
                        "equivalenceMeasured": plan["equivalenceMeasured"],
                        "productionReady": False,
                    }
                )
            if args.command == "track6c-readiness-validation":
                readiness = load_track6c_readiness()
                return _summary(
                    {
                        "status": "ok",
                        "readinessOutcome": readiness["readinessOutcome"],
                        "verdict": readiness["verdict"],
                        "installationAuthorized": False,
                        "productionReady": False,
                    }
                )
            if args.command == "candidate-eligibility-validation":
                closure = load_candidate_eligibility()
                return _summary(
                    {
                        "status": "ok",
                        "selectionOutcome": closure["selectionOutcome"],
                        "qualifyingCandidateCount": closure["qualifyingCandidateCount"],
                        "scoringApplied": closure["scoringApplied"],
                        "acquisitionStatus": closure["acquisitionStatus"],
                        "executionStatus": closure["executionStatus"],
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "tokenizer-eligibility-validation":
                tokenizer = load_tokenizer_eligibility()
                passing = sum(
                    item["eligibilityOutcome"] == "pass" for item in tokenizer["families"]
                )
                return _summary(
                    {
                        "status": "ok",
                        "passingFamilies": passing,
                        "acquisitionStatus": tokenizer["acquisitionStatus"],
                        "executionStatus": tokenizer["executionStatus"],
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "direct-onnx-evidence-validation":
                onnx = load_direct_onnx_evidence()
                direct_count = sum(item["directPathEligible"] for item in onnx["families"])
                return _summary(
                    {
                        "status": "ok",
                        "directPathCount": direct_count,
                        "graphParsed": False,
                        "acquisitionStatus": onnx["acquisitionStatus"],
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "artifact-budget-validation":
                budget = load_artifact_budget()
                hardware_pass = sum(item["hardwareFit"] == "pass" for item in budget["families"])
                return _summary(
                    {
                        "status": "ok",
                        "hardwarePassCount": hardware_pass,
                        "artifactCapBytes": budget["artifactCapBytes"],
                        "memoryCapBytes": budget["memoryCapBytes"],
                        "productionReady": False,
                    }
                )
            if args.command == "bounded-subprocess-compatibility-validation":
                subprocess_record = load_subprocess_compatibility()
                compatible = sum(
                    item["compatibilityOutcome"] == "pass" for item in subprocess_record["families"]
                )
                return _summary(
                    {
                        "status": "ok",
                        "compatibleCount": compatible,
                        "runtimeNoteQualifiesCandidate": False,
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "track6d-readiness-validation":
                readiness = load_track6d_readiness()
                return _summary(
                    {
                        "status": "ok",
                        "readinessOutcome": readiness["readinessOutcome"],
                        "verdict": readiness["verdict"],
                        "selectionOutcome": readiness["selectionOutcome"],
                        "installationAuthorized": False,
                        "productionReady": False,
                    }
                )
            if args.command == "candidate-discovery-validation":
                discovery = load_candidate_discovery()
                return _summary(
                    {
                        "status": "ok",
                        "discoveryCandidateCount": discovery["discoveryCandidateCount"],
                        "finalistCount": discovery["finalistCount"],
                        "acquisitionStatus": "not-acquired",
                        "productionReady": False,
                    }
                )
            if args.command == "finalist-eligibility-validation":
                eligibility = load_finalist_eligibility()
                finalist = eligibility["finalists"][0]
                return _summary(
                    {
                        "status": "ok",
                        "finalistCount": eligibility["finalistCount"],
                        "weightedScore": finalist["weightedScore"],
                        "mandatoryStatus": finalist["mandatoryStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "finalist-tokenizer-validation":
                tokenizer = load_finalist_tokenizer()
                return _summary(
                    {
                        "status": "ok",
                        "eligibilityOutcome": tokenizer["finalists"][0]["eligibilityOutcome"],
                        "finalistCount": tokenizer["finalistCount"],
                        "acquisitionStatus": "not-acquired",
                        "productionReady": False,
                    }
                )
            if args.command == "finalist-direct-onnx-validation":
                onnx = load_finalist_onnx()
                return _summary(
                    {
                        "status": "ok",
                        "directPathEligible": onnx["finalists"][0]["directPathEligible"],
                        "graphParsed": False,
                        "finalistCount": onnx["finalistCount"],
                        "productionReady": False,
                    }
                )
            if args.command == "finalist-artifact-budget-validation":
                budget = load_finalist_budget()
                row = budget["finalists"][0]
                return _summary(
                    {
                        "status": "ok",
                        "hardwareFit": row["hardwareFit"],
                        "executionOutcome": row["executionOutcome"],
                        "footprintBytes": row["footprintBytes"],
                        "productionReady": False,
                    }
                )
            if args.command == "finalist-explanation-suitability-validation":
                suitability = load_explanation_suitability()
                return _summary(
                    {
                        "status": "ok",
                        "suitabilityOutcome": suitability["finalists"][0]["suitabilityOutcome"],
                        "measuredQualityClaimed": False,
                        "finalistCount": suitability["finalistCount"],
                        "productionReady": False,
                    }
                )
            if args.command == "track7-selection-validation":
                selection = load_track7_selection()
                return _summary(
                    {
                        "status": "ok",
                        "selectionOutcome": selection["selectionOutcome"],
                        "selectedModelId": selection["selectedModelId"],
                        "scoringApplied": selection["scoringApplied"],
                        "productionReady": False,
                    }
                )
            if args.command == "track8-acquisition-authorization-validation":
                authorization = load_track8_authorization()
                return _summary(
                    {
                        "status": "ok",
                        "authorizationOutcome": authorization["authorizationOutcome"],
                        "verdict": authorization["verdict"],
                        "installationAuthorized": False,
                        "productionReady": False,
                    }
                )
            if args.command == "track7-review-validation":
                review = load_track7_review()
                return _summary(
                    {
                        "status": "ok",
                        "reviewStatus": review["reviewStatus"],
                        "candidateDecision": review["candidateDecision"],
                        "track8Authorization": review["track8Authorization"],
                        "reviewDigest": review["reviewDigest"],
                        "productionReady": False,
                    }
                )
            if args.command == "artifact-storage-policy-validation":
                policy = load_storage_policy()
                return _summary(
                    {
                        "status": "ok",
                        "copyPromotionStorageOutcome": policy["copyPromotionStorageOutcome"],
                        "atomicPromotionStorageOutcome": policy["atomicPromotionStorageOutcome"],
                        "crossFilesystemStorageOutcome": policy["crossFilesystemStorageOutcome"],
                        "selectionOutcome": policy["selectionOutcome"],
                        "authorizationOutcome": policy["authorizationOutcome"],
                        "productionReady": False,
                    }
                )
            if args.command == "artifact-verification-seal-validation":
                seal = load_seal_template()
                return _summary(
                    {
                        "status": "ok",
                        "sealState": seal["sealState"],
                        "executionEligibility": seal["executionEligibility"],
                        "acquisitionStatus": seal["acquisitionStatus"],
                        "executionStatus": seal["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "artifact-promotion-attempt-validation":
                attempt = load_attempt_template()
                return _summary(
                    {
                        "status": "ok",
                        "attemptState": attempt["attemptState"],
                        "executionEligibility": attempt["executionEligibility"],
                        "copyFallbackUsed": False,
                        "productionReady": False,
                    }
                )
            if args.command == "artifact-promotion-receipt-validation":
                receipt = load_receipt_template()
                return _summary(
                    {
                        "status": "ok",
                        "receiptState": receipt["receiptState"],
                        "executionEligibility": receipt["executionEligibility"],
                        "copyFallbackUsed": False,
                        "productionReady": False,
                    }
                )
            if args.command == "artifact-recovery-decision-validation":
                decision = load_recovery_template()
                return _summary(
                    {
                        "status": "ok",
                        "classification": decision["classification"],
                        "executionEligibility": decision["executionEligibility"],
                        "productionReady": False,
                    }
                )
            if args.command == "artifact-budget-recalculation-validation":
                recalculation = load_budget_recalculation()
                return _summary(
                    {
                        "status": "ok",
                        "copyStorageOnlyEligibility": recalculation["copyStorageOnlyEligibility"],
                        "atomicStorageOnlyEligibility": recalculation[
                            "atomicStorageOnlyEligibility"
                        ],
                        "crossFilesystemStorageOnlyEligibility": recalculation[
                            "crossFilesystemStorageOnlyEligibility"
                        ],
                        "selectionOutcome": recalculation["selectionOutcome"],
                        "authorizationOutcome": recalculation["authorizationOutcome"],
                        "productionReady": False,
                    }
                )
            if args.command == "track8a-storage-readiness-validation":
                readiness = load_track8a_readiness()
                return _summary(
                    {
                        "status": "ok",
                        "readinessOutcome": readiness["readinessOutcome"],
                        "storageBlocker": readiness["storageBlocker"],
                        "authorizationOutcome": readiness["authorizationOutcome"],
                        "selectionOutcome": readiness["selectionOutcome"],
                        "productionReady": False,
                    }
                )
            if args.command == "track7a-review-validation":
                review = load_track7a_review()
                return _summary(
                    {
                        "status": "ok",
                        "reviewStatus": review["reviewStatus"],
                        "storageOnlyBlocker": review["storageOnlyBlocker"],
                        "candidateDecision": review["candidateDecision"],
                        "track8Authorization": review["track8Authorization"],
                        "reviewDigest": review["reviewDigest"],
                        "productionReady": False,
                    }
                )
            if args.command == "candidate-memory-model-validation":
                model = load_memory_model()
                return _summary(
                    {
                        "status": "ok",
                        "categoryCount": len(model["categories"]),
                        "ceilingBytes": model["ceilingBytes"],
                        "logicalProductIncludedInPeak": model["parameterRepresentation"][
                            "logicalProductIncludedInPeak"
                        ],
                        "productionReady": False,
                    }
                )
            if args.command == "candidate-memory-evidence-validation":
                memory_evidence = load_memory_evidence()
                return _summary(
                    {
                        "status": "ok",
                        "graphParsed": memory_evidence["graphParsed"],
                        "categoryCount": len(memory_evidence["categories"]),
                        "productionReady": False,
                    }
                )
            if args.command == "candidate-memory-budget-validation":
                budget = load_memory_budget()
                return _summary(
                    {
                        "status": "ok",
                        "classifications": [row["classification"] for row in budget["envelopes"]],
                        "measurementPerformed": budget["measurementPerformed"],
                        "productionReady": False,
                    }
                )
            if args.command == "explanation-suitability-contract-validation":
                contract = load_suitability_contract()
                return _summary(
                    {
                        "status": "ok",
                        "capabilityCount": len(contract["capabilities"]),
                        "gatesUnchanged": contract["gatesUnchanged"],
                        "productionReady": False,
                    }
                )
            if args.command == "explanation-suitability-evidence-validation":
                suitability = load_suitability_evidence()
                return _summary(
                    {
                        "status": "ok",
                        "screeningOutcome": suitability["screeningOutcome"],
                        "measuredQualityClaimed": suitability["measuredQualityClaimed"],
                        "productionReady": False,
                    }
                )
            if args.command == "controlled-measurement-authorization-validation":
                measurement = load_measurement_authorization()
                return _summary(
                    {
                        "status": "ok",
                        "authorizationOutcome": measurement["authorizationOutcome"],
                        "reason": measurement["reason"],
                        "selectionOutcome": measurement["selectionOutcome"],
                        "productionReady": False,
                    }
                )
            if args.command == "track8b-readiness-validation":
                track8b = load_track8b_readiness()
                return _summary(
                    {
                        "status": "ok",
                        "readinessOutcome": track8b["readinessOutcome"],
                        "verdict": track8b["verdict"],
                        "selectionOutcome": track8b["selectionOutcome"],
                        "productionReady": False,
                    }
                )
            if args.command == "track7b-review-validation":
                track7b_review = load_track7b_review()
                return _summary(
                    {
                        "status": "ok",
                        "reviewStatus": track7b_review["reviewStatus"],
                        "controlledMeasurement": track7b_review["controlledMeasurement"],
                        "selectionOutcome": track7b_review["selectionOutcome"],
                        "reviewDigest": track7b_review["reviewDigest"],
                        "productionReady": False,
                    }
                )
            if args.command in {
                "acquisition-allowlist-validation",
                "acquisition-closeout",
                "acquisition-closeout-validation",
                "acquisition-plan-validation",
                "acquisition-preflight",
                "acquired-candidate-manifest-validation",
                "acquired-runtime-manifest-validation",
                "hardened-load-attestation-validation",
                "local-artifact-digests-validation",
                "track8a-acquisition-evidence-validation",
                "track8a-review-validation",
                "track8b-measurement-prerequisites-validation",
            }:
                return _summary(handle_track8a(args.command, args))
            if args.command == "storage-safety-synthetic-check":
                return _summary(run_synthetic_storage_check())
            if args.command == "artifact-cache-policy-validation":
                policy = load_cache_policy()
                return _summary(
                    {
                        "status": "ok",
                        "cacheLocation": policy["cacheLocation"],
                        "acquisitionStatus": policy["acquisitionStatus"],
                        "executionStatus": policy["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "artifact-verification-validation":
                verified = load_verification_manifest(_checked_relative(str(args.manifest)))
                return _summary(
                    {
                        "status": "ok",
                        "verificationState": verified["verificationState"],
                        "acquisitionStatus": verified["acquisitionStatus"],
                        "executionStatus": verified["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "runtime-assessment-validation":
                assessed = load_assessment()
                return _summary(
                    {
                        "status": "ok",
                        "runtimeCount": len(assessed["runtimes"]),
                        "installedDuringSession": False,
                        "productionReady": False,
                    }
                )
            if args.command == "runtime-authorization-validation":
                authorized = load_authorization()
                return _summary(
                    {
                        "status": "ok",
                        "authorizationOutcome": authorized["authorizationOutcome"],
                        "runtimeId": authorized["runtimeId"],
                        "acquisitionStatus": authorized["acquisitionStatus"],
                        "executionStatus": authorized["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "isolation-profile-validation":
                profile = load_profile()
                return _summary(
                    {
                        "status": "ok",
                        "acquisitionBlocked": profile["acquisitionBlocked"],
                        "operatingSystemSandboxClaimed": False,
                        "acquisitionStatus": profile["acquisitionStatus"],
                        "executionStatus": profile["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "evidence-closure-validation":
                closure = load_closure()
                return _summary(
                    {
                        "status": "ok",
                        "selectionOutcome": closure["selectionOutcome"],
                        "qualifyingCandidateCount": closure["qualifyingCandidateCount"],
                        "acquisitionStatus": closure["acquisitionStatus"],
                        "executionStatus": closure["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "track6-authorization-validation":
                decision = load_track6_authorization()
                return _summary(
                    {
                        "status": "ok",
                        "authorizationOutcome": decision["authorizationOutcome"],
                        "selectionOutcome": decision["selectionOutcome"],
                        "blockerCount": len(decision["blockers"]),
                        "acquisitionStatus": decision["acquisitionStatus"],
                        "executionStatus": decision["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "sandbox-capability-validation":
                report = load_capability_report()
                enforced = [
                    item["probeId"]
                    for item in report["probes"]
                    if item["disposition"] == "enforced"
                ]
                return _summary(
                    {
                        "status": "ok",
                        "operatingSystemFamily": report["operatingSystemFamily"],
                        "architecture": report["architecture"],
                        "enforcedCount": len(enforced),
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "hardened-execution-profile-validation":
                profile = load_hardened_profile()
                return _summary(
                    {
                        "status": "ok",
                        "profileId": profile["profileId"],
                        "mechanism": profile["mechanism"],
                        "memoryMechanism": profile["memoryMechanism"],
                        "addressSpaceMechanism": profile["addressSpaceMechanism"],
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "execution-attestation-validation":
                if args.attestation is None:
                    attested = load_attestation()
                else:
                    _checked_relative(str(args.attestation))
                    loaded = json.loads(
                        (repo_root() / str(args.attestation)).read_text(encoding="utf-8")
                    )
                    if not isinstance(loaded, dict):
                        raise AttestationError("record-type")
                    attested = validate_attestation(loaded)
                return _summary(
                    {
                        "status": "ok",
                        "exitClassification": attested["exitClassification"],
                        "runtimeAuthorizationId": attested["runtimeAuthorizationId"],
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "runtime-security-assessment-validation":
                assessed = load_runtime_security_assessment()
                return _summary(
                    {
                        "status": "ok",
                        "runtimeCount": len(assessed["runtimes"]),
                        "installedDuringSession": False,
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "runtime-authorization-v2-validation":
                authorized = load_runtime_authorization_v2()
                return _summary(
                    {
                        "status": "ok",
                        "authorizationOutcome": authorized["authorizationOutcome"],
                        "runtimeId": authorized["runtimeId"],
                        "installationAuthorized": False,
                        "candidateSelected": False,
                        "acquisitionStatus": authorized["acquisitionStatus"],
                        "executionStatus": authorized["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "track6b-readiness-validation":
                readiness = load_readiness()
                return _summary(
                    {
                        "status": "ok",
                        "readiness": readiness["readiness"],
                        "verdict": readiness["verdict"],
                        "blockerCount": len(readiness["blockers"]),
                        "selectionOutcome": readiness["selectionOutcome"],
                        "acquisitionStatus": readiness["acquisitionStatus"],
                        "executionStatus": readiness["executionStatus"],
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "track6a-review-validation":
                review = load_track6a_review()
                return _summary(
                    {
                        "status": "ok",
                        "reviewStatus": review["reviewStatus"],
                        "decision": review["decision"],
                        "profileId": review["profileId"],
                        "profileVersion": review["profileVersion"],
                        "runtimeId": review["runtimeId"],
                        "versionTag": review["versionTag"],
                        "installationAuthorized": False,
                        "installedDuringSession": False,
                        "candidateFormatGap": True,
                        "candidateDecision": review["candidateDecision"],
                        "track6Authorization": review["track6Authorization"],
                        "acquisitionStatus": review["acquisitionStatus"],
                        "executionStatus": review["executionStatus"],
                        "realModelExecuted": False,
                        "productionReady": False,
                    }
                )
            if args.command == "track5-review-validation":
                review = load_review()
                return _summary(
                    {
                        "status": "ok",
                        "reviewStatus": review["reviewStatus"],
                        "runtimeDecision": review["runtimeDecision"],
                        "candidateDecision": review["candidateDecision"],
                        "track6Authorization": review["track6Authorization"],
                        "acquisitionStatus": review["acquisitionStatus"],
                        "executionStatus": review["executionStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "candidate-execution":
                manifest = load_manifest(_checked_relative(str(args.manifest)))
                output_dir = args.output_dir
                result = evaluate_candidate(
                    manifest,
                    output_dir=None if output_dir is None else _checked_relative(str(output_dir)),
                    case_ids=(str(args.case_id),),
                )
                if output_dir is None:
                    return _summary(result)
                return _summary(
                    {
                        "status": "ok",
                        "experimentId": result["experimentId"],
                        "productionReady": False,
                    }
                )
            if args.command == "candidate-evaluation":
                manifest = load_manifest(_checked_relative(str(args.manifest)))
                result = evaluate_candidate(
                    manifest,
                    output_dir=_checked_relative(str(args.output_dir)),
                )
                return _summary(
                    {
                        "status": "ok",
                        "experimentId": result["experimentId"],
                        "productionReady": False,
                        "complete": result["complete"],
                    }
                )
            if args.command == "result-validation":
                loaded = _read_artifact(str(args.result), "candidate-execution-result")
                return _summary(
                    {
                        "status": "ok",
                        "artifact": "candidate-execution-result",
                        "experimentId": loaded["experimentId"],
                        "productionReady": False,
                    }
                )
            if args.command == "comparison-validation":
                _read_artifact(str(args.result), "comparison-result")
                return _summary(
                    {
                        "status": "ok",
                        "artifact": "comparison-result",
                        "productionReady": False,
                    }
                )
            if args.command == "calibration-validation":
                loaded = _read_artifact(str(args.result), "calibration-record")
                return _summary(
                    {
                        "status": "ok",
                        "artifact": "calibration-record",
                        "approvalStatus": loaded["approvalStatus"],
                        "productionReady": False,
                    }
                )
            if args.command == "candidate-comparison":
                comparison = compare_results(
                    _read_optional_result(str(args.left)),
                    _read_optional_result(str(args.right)),
                )
                if args.output_dir is not None:
                    left_id = str(comparison["left"]["experimentId"] or "missing")
                    right_id = str(comparison["right"]["experimentId"] or "missing")
                    relative = (
                        f"{str(args.output_dir).strip('/')}/comparison-{left_id}-{right_id}.json"
                    )
                    write_canonical(
                        _checked_relative(relative),
                        comparison,
                        schema_name="comparison-result",
                    )
                return _summary(comparison)
            if args.command == "calibration":
                from patchpilot_intelligence_evals.calibration import generate_calibration

                record = generate_calibration(_checked_relative(str(args.output_dir)))
                return _summary(
                    {
                        "status": "ok",
                        "productionReady": False,
                        "approvalStatus": record["approvalStatus"],
                        "calibrationDigest": record["calibrationDigest"],
                    }
                )
            if args.command == "workflow-policy-validation":
                return _summary(validate_workflow_policy())
            if args.command == "dependency-architecture-policy-validation":
                return _summary(validate_dependency_policy())
            return _fail()
    except (
        AcquisitionError,
        CorpusError,
        BoundaryError,
        ManifestError,
        ProtocolError,
        CacheError,
        VerificationError,
        RuntimeCacheError,
        RuntimeVerificationError,
        AdapterError,
        FormatResolutionError,
        DiscoveryError,
        FinalistEligibilityError,
        FinalistTokenizerError,
        FinalistOnnxError,
        FinalistBudgetError,
        SuitabilityError,
        Track7SelectionError,
        Track7ReviewError,
        Track7AReviewError,
        Track7BReviewError,
        Track8AuthorizationError,
        Track8AReadinessError,
        Track8AEvidenceError,
        Track8AReviewError,
        Track8BReadinessError,
        MeasurementAuthorizationError,
        MemoryBudgetError,
        MemoryEvidenceError,
        MemoryModelError,
        SuitabilityContractError,
        SuitabilityEvidenceError,
        SealError,
        PromotionError,
        CleanupError,
        RecoveryError,
        StorageBudgetError,
        EligibilityError,
        TokenizerError,
        OnnxEvidenceError,
        BudgetError,
        SubprocessError,
        Track6DError,
        ConversionPlanError,
        Track6CReadinessError,
        RuntimeAuthorizationError,
        RuntimeSecurityError,
        SandboxCapabilityError,
        HardenedExecutionError,
        AttestationError,
        IsolationError,
        EvidenceError,
        ReviewError,
        Track6AReviewError,
        ResultStoreError,
        SchemaValidationError,
        DependencyPolicyError,
        WorkflowPolicyError,
        json.JSONDecodeError,
        PlanError,
        TransferError,
        RuntimeStagingError,
        CandidateStagingError,
        ArtifactValidationError,
        LoadProofError,
        CloseoutError,
        PreflightError,
        CorrectedPlanError,
        Track12FReviewError,
        Track12GReviewError,
        Track12HReviewError,
        SourceAuthorityError,
        DecisionError,
        Track12IReviewError,
        ConfirmationError,
        Track12JReviewError,
        TagTargetError,
        Track12KReviewError,
        Track12LReviewError,
        CpuProviderAbiError,
        Track12MReviewError,
        Track12NReviewError,
        Track12OReviewError,
        ContractError,
        ReadinessError,
        Track12P1ReviewError,
        OperatorReadinessError,
        Track12P2ReviewError,
        InventoryVerificationError,
        CorrectedPreflightError,
        RestoredPlanError,
        RestoredPreflightError,
        CorrectedAbiError,
        PrerequisiteError,
        MeasurementError,
    ):
        return _fail()


if __name__ == "__main__":
    raise SystemExit(main())
