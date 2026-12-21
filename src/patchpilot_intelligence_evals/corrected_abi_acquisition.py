"""Track 12N acquisition plan bound to the corrected CPU provider ABI.

The plan is assembled from merged records. It does not transfer a payload,
create a root, issue an attempt, load a graph, create a session, or call Run.
The historical Track 12M contract keeps ``newAcquisitionPlanCreated`` false.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.cpu_provider_abi import (
    C_API_HEADER_SHA256,
    CONTRACT_USE_ARENA,
    FACTORY_HEADER_SHA256,
    CpuProviderAbiError,
    load_cpu_provider_abi_contract,
)
from patchpilot_intelligence_evals.cpu_provider_abi import (
    CONSUMED_ATTEMPT_ID as CONSUMED_ATTEMPT_ID,
)
from patchpilot_intelligence_evals.cpu_provider_abi import (
    VERSIONED_SYMBOL as VERSIONED_SYMBOL,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    EXPECTED_FILE_COUNT,
    EXPECTED_LOGICAL_BYTES,
    RestoredPlanError,
)
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    load_plan as load_restored_plan,
)
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    recompute_identities as recompute_restored_identities,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import closed_const_schema
from patchpilot_intelligence_evals.track12k_implementation_review import (
    EVIDENCE_SET_DIGEST as EVIDENCE_SET_DIGEST,
)
from patchpilot_intelligence_evals.track12k_implementation_review import (
    SOURCE_AUTHORITY_DIGEST as SOURCE_AUTHORITY_DIGEST,
)
from patchpilot_intelligence_evals.track12k_implementation_review import (
    ReviewError as Track12KReviewError,
)
from patchpilot_intelligence_evals.track12k_implementation_review import (
    load_track12k_implementation_review,
)
from patchpilot_intelligence_evals.track12l_implementation_review import (
    DISPOSITION as TRACK12L_DISPOSITION,
)
from patchpilot_intelligence_evals.track12l_implementation_review import (
    FAILURE_CODE as TRACK12L_FAILURE,
)
from patchpilot_intelligence_evals.track12l_implementation_review import (
    ReviewError as Track12LReviewError,
)
from patchpilot_intelligence_evals.track12l_implementation_review import (
    load_track12l_implementation_review,
)
from patchpilot_intelligence_evals.track12m_implementation_review import (
    CONTRACT_DIGEST as CONTRACT_DIGEST,
)
from patchpilot_intelligence_evals.track12m_implementation_review import (
    CXX_INLINE_HEADER_SHA256,
    HISTORICAL_REVIEW_DIGEST,
    SIGNATURE,
    load_track12m_implementation_review,
)
from patchpilot_intelligence_evals.track12m_implementation_review import (
    ReviewError as Track12MReviewError,
)

PLAN_SCHEMA = "corrected-abi-acquisition-plan"
SCHEMA_VERSION = "1.0.0"
SESSION_ID = "intelligence-track-12n"
DISPOSITION = "corrected-abi-acquisition-plan-sealed-awaiting-operator-approval"
VALIDATION = ("corrected-abi-acquisition-plan-validation",)
RESTORED_PLAN_DIGEST = "a521a1342f7325f51a0547e3b0ff6f93dd779544cf0301be984750ce816dc91e"
INVENTORY_DIGEST = "b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f"
PROTOCOL_DIGEST = "0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd"
TRACK12K_REVIEW_DIGEST = "8a484db094756f895c740f4617347eb33eaafe194493b20b6cf9e1932c3af40d"
TRACK12M_REVIEW_DIGEST = "7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412"
FACTORY_SHA256 = "0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47"
C_API_SHA256 = "43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa"
CXX_SHA256 = "908a50414c3f67f32fd556cd16f7779fa78380e12e9d08e44f5e6f66b965a7be"
GRAPH_SHA256 = "bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d"
DATA_SHA256 = "0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488"
TOKENIZER_SHA256 = "900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2"
TEMPLATE_SHA256 = "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec"
_PLAN_RECORD = Path("candidates/authorization/corrected-abi-acquisition-plan.json")
_KNOWN_FILES: tuple[tuple[str, int, str | None, str], ...] = (
    ("onnx/model_q4.onnx", 300_023, GRAPH_SHA256, "sha256"),
    ("onnx/model_q4.onnx_data", 2_842_501_120, DATA_SHA256, "sha256"),
    ("tokenizer.json", 11_574_059, TOKENIZER_SHA256, "sha256"),
    ("tokenizer_config.json", 56_919, None, "local-sha256-required"),
    ("chat_template.jinja", 5_575, TEMPLATE_SHA256, "canonical-template-digest"),
    ("config.json", 2_056, None, "local-sha256-required"),
    ("special_tokens_map.json", 289, None, "local-sha256-required"),
    ("generation_config.json", 182, None, "local-sha256-required"),
)
_BANNED = (
    "?",
    "/var" + "/tmp",
    "/" + "home/",
    "/Users/",
    "AKIA",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "Signature=",
    "X-Amz-",
    "Key-Pair-Id",
    "X-Xet-",
)


class CorrectedAbiError(ValueError):
    """The corrected-ABI plan failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def frozen_authority() -> dict[str, Any]:
    """Return the authority fields this Session cannot grant."""
    return {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "empiricalScreenPassed": False,
        "graphLoaded": False,
        "modelSessionCreated": False,
        "operatorApproval": "not-issued",
        "payloadBytesTransferred": 0,
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "weightedScore": None,
    }


def recompute_identities(root: Path | None = None) -> dict[str, Any]:
    """Recompute Track 12K source authority and the Track 12M ABI contract."""
    try:
        restored_ids = recompute_restored_identities(root)
        restored = load_restored_plan(root)
        contract = load_cpu_provider_abi_contract(root)
        review_k = load_track12k_implementation_review(root)
        review_l = load_track12l_implementation_review(root)
        review_m = load_track12m_implementation_review(root)
    except (
        RestoredPlanError,
        CpuProviderAbiError,
        Track12KReviewError,
        Track12LReviewError,
        Track12MReviewError,
    ) as exc:
        raise CorrectedAbiError("authority") from exc
    _require_runtime(restored_ids, restored)
    _require_contract(contract)
    _require_reviews(review_k, review_l, review_m, contract)
    _require_files(restored["files"])
    protocol = restored["protocol"]
    if protocol["protocolDigest"] != PROTOCOL_DIGEST:
        raise CorrectedAbiError("protocol")
    if protocol["canonicalTemplateSha256"] != TEMPLATE_SHA256:
        raise CorrectedAbiError("protocol")
    if restored_ids["inventoryDigest"] != INVENTORY_DIGEST:
        raise CorrectedAbiError("inventory")
    if restored_ids["protocolDigest"] != PROTOCOL_DIGEST:
        raise CorrectedAbiError("protocol")
    return {
        "contract": contract,
        "inventoryDigest": restored_ids["inventoryDigest"],
        "protocolDigest": restored_ids["protocolDigest"],
        "restored": restored,
        "reviewK": review_k,
        "reviewL": review_l,
        "reviewM": review_m,
        "sourceAuthorityDigest": restored["runtimeSource"]["sourceAuthorityDigest"],
    }


def build_plan(root: Path | None = None) -> dict[str, Any]:
    """Assemble the corrected-ABI plan. Machine-specific values stay excluded."""
    identities = recompute_identities(root)
    restored = cast(Mapping[str, Any], identities["restored"])
    contract = cast(Mapping[str, Any], identities["contract"])
    review_m = cast(Mapping[str, Any], identities["reviewM"])
    document = cast(dict[str, Any], _copy(restored))
    document.pop("planDigest", None)
    document.update(frozen_authority())
    document.update(
        {
            "acquisitionPlanCreated": True,
            "attemptConsumed": False,
            "attemptId": "not-issued",
            "binaryBodyBytesAccepted": 0,
            "bodyByteOneAuthorized": False,
            "ciExecutesHostPreflight": False,
            "cpuProviderAbi": _abi_binding(contract, review_m),
            "disposition": DISPOSITION,
            "externalRootCreated": False,
            "historicalRecordsModified": False,
            "octetStreamAcceptSent": False,
            "planStatus": "awaiting-operator-approval",
            "planVersion": SCHEMA_VERSION,
            "providerBindingDynamicallyVerified": False,
            "recordKind": PLAN_SCHEMA,
            "rootsCreated": False,
            "schemaVersion": SCHEMA_VERSION,
            "sessionId": SESSION_ID,
            "signedQueryPersisted": False,
        }
    )
    historical = cast(dict[str, Any], document["historicalPlans"])
    track12k = cast(dict[str, Any], historical["track12k"])
    track12k["reviewDigest"] = TRACK12K_REVIEW_DIGEST
    historical["track12l"] = {
        "attemptId": CONSUMED_ATTEMPT_ID,
        "attemptReusable": False,
        "failureCode": TRACK12L_FAILURE,
        "planDigest": RESTORED_PLAN_DIGEST,
        "recordModified": False,
        "reusableForThisSession": False,
        "reviewDigest": HISTORICAL_REVIEW_DIGEST,
    }
    historical["track12m"] = {
        "contractDigest": CONTRACT_DIGEST,
        "newAcquisitionPlanCreated": False,
        "recordModified": False,
        "reviewDigest": TRACK12M_REVIEW_DIGEST,
        "reviewStatus": "pending-principal-architect-review",
    }
    parameters = cast(dict[str, Any], document["parameterization"])
    parameters["abiBindingSource"] = "sealed-cpu-provider-abi-contract"
    parameters["runtimeBindingSource"] = "sealed-runtime-source-authority"
    proof = cast(dict[str, Any], document["loadProofPolicy"])
    proof["cpuRegistration"] = "global-c-export"
    proof["cpuRegistrationSymbol"] = VERSIONED_SYMBOL
    proof["customOpLibrary"] = "prohibited"
    proof["executed"] = False
    proof["ortApiCpuMemberRequired"] = False
    proof["provider"] = "CPUExecutionProvider"
    proof["providerPlugin"] = "prohibited"
    proof["run"] = "mechanically-prohibited"
    proof["seccompClaimed"] = False
    attempt = cast(dict[str, Any], document["attemptRoot"])
    attempt["attemptId"] = "not-issued"
    attempt["created"] = False
    attempt["deviceIdentityCommitted"] = False
    attempt["hostPathCommitted"] = False
    _require_bound_policy(document)
    _reject_sensitive(document)
    document["planDigest"] = sha256_text(canonical_dumps(document))
    if document["planDigest"] == RESTORED_PLAN_DIGEST:
        raise CorrectedAbiError("authority")
    _reject_sensitive(document)
    return document


def plan_schema() -> dict[str, Any]:
    """Closed schema for the corrected-ABI acquisition plan."""
    return closed_const_schema(
        PLAN_SCHEMA,
        "Corrected-ABI SmolLM3 acquisition plan",
        build_plan(),
    )


def load_plan(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_plan_uncached, root)


def _load_plan_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the corrected-ABI plan and refuse drift."""
    document = build_plan(root)
    if _read(_PLAN_RECORD, root) != document:
        raise CorrectedAbiError("record-drift")
    _validate(PLAN_SCHEMA, document)
    if document["operatorApproval"] != "not-issued" or document["attemptId"] != "not-issued":
        raise CorrectedAbiError("approval")
    if document["payloadTransferAuthorized"] is not False or document["rootsCreated"] is not False:
        raise CorrectedAbiError("transfer")
    if document["planDigest"] == RESTORED_PLAN_DIGEST:
        raise CorrectedAbiError("authority")
    return document


def register(commands: Any) -> None:
    """Add the plan validator. It does not contact a network or call Run."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: Any) -> dict[str, Any]:
    """Validate the corrected-ABI plan."""
    if command not in VALIDATION:
        raise KeyError(command)
    plan = load_plan()
    abi = cast(Mapping[str, Any], plan["cpuProviderAbi"])
    return {
        "abiContractDigest": abi["contractDigest"],
        "acquisitionAuthorized": False,
        "attemptId": "not-issued",
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "disposition": plan["disposition"],
        "dynamicVerificationPerformed": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "planDigest": plan["planDigest"],
        "productionReady": False,
        "providerBindingDynamicallyVerified": False,
        "selectionOutcome": "no-selection",
        "sourceAuthorityDigest": plan["runtimeSource"]["sourceAuthorityDigest"],
        "status": "ok",
    }


def _require_runtime(identities: Mapping[str, Any], restored: Mapping[str, Any]) -> None:
    authority = cast(Mapping[str, Any], identities["authority"])
    runtime = cast(Mapping[str, Any], restored["runtimeSource"])
    if authority["sourceAuthorityDigest"] != SOURCE_AUTHORITY_DIGEST:
        raise CorrectedAbiError("authority")
    if authority["evidenceSetDigest"] != EVIDENCE_SET_DIGEST:
        raise CorrectedAbiError("authority")
    if runtime["sourceAuthorityDigest"] != SOURCE_AUTHORITY_DIGEST:
        raise CorrectedAbiError("authority")
    if restored["evidenceSetDigest"] != EVIDENCE_SET_DIGEST:
        raise CorrectedAbiError("authority")
    if restored["planDigest"] != RESTORED_PLAN_DIGEST:
        raise CorrectedAbiError("authority")
    if restored["sessionId"] != "intelligence-track-12l":
        raise CorrectedAbiError("authority")
    if restored["attemptId"] != "not-issued" or restored["operatorApproval"] != "not-issued":
        raise CorrectedAbiError("approval")
    if restored["payloadTransferAuthorized"] is not False:
        raise CorrectedAbiError("transfer")
    if runtime["provider"] != "CPUExecutionProvider" or runtime["releaseImmutable"] is not False:
        raise CorrectedAbiError("runtime")
    if runtime["commit"] != "6af1a932e2286d5c58166085d24c68783033edee":
        raise CorrectedAbiError("runtime")
    if int(runtime["releaseId"]) != 424667771 or int(runtime["assetId"]) != 679207935:
        raise CorrectedAbiError("runtime")
    if int(runtime["archiveBytes"]) != 11_413_655:
        raise CorrectedAbiError("runtime")
    if runtime["archiveSha256"] != (
        "c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9"
    ):
        raise CorrectedAbiError("runtime")
    if runtime["librarySha256"] != (
        "a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea"
    ):
        raise CorrectedAbiError("runtime")
    if runtime["closureDigest"] != (
        "7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd"
    ):
        raise CorrectedAbiError("runtime")


def _require_contract(contract: Mapping[str, Any]) -> None:
    if contract["contractDigest"] != CONTRACT_DIGEST:
        raise CorrectedAbiError("abi")
    if contract["mechanism"] != "global-c-export":
        raise CorrectedAbiError("abi")
    if contract["versionedSymbol"] != VERSIONED_SYMBOL:
        raise CorrectedAbiError("abi")
    if contract["factoryHeaderSha256"] != FACTORY_HEADER_SHA256:
        raise CorrectedAbiError("abi")
    if contract["cApiHeaderSha256"] != C_API_HEADER_SHA256:
        raise CorrectedAbiError("abi")
    if FACTORY_HEADER_SHA256 != FACTORY_SHA256 or C_API_HEADER_SHA256 != C_API_SHA256:
        raise CorrectedAbiError("abi")
    if CXX_INLINE_HEADER_SHA256 != CXX_SHA256:
        raise CorrectedAbiError("abi")
    if contract["cpuTableMemberPresent"] is not False:
        raise CorrectedAbiError("abi")
    if int(contract["contractUseArena"]) != CONTRACT_USE_ARENA:
        raise CorrectedAbiError("abi")
    if contract["callingConvention"] != "system-v-amd64":
        raise CorrectedAbiError("abi")
    if contract["dynamicVerificationPerformed"] is not False:
        raise CorrectedAbiError("abi")
    if contract["newAcquisitionPlanCreated"] is not False:
        raise CorrectedAbiError("historical")
    if contract["reviewStatus"] != "pending-principal-architect-review":
        raise CorrectedAbiError("historical")
    if contract["libraryLoadedByThisContract"] is not False:
        raise CorrectedAbiError("execution")
    if contract["consumedAttemptId"] != CONSUMED_ATTEMPT_ID:
        raise CorrectedAbiError("attempt")
    reusable = contract["consumedAttemptReusable"] is not False
    resumable = contract["attemptMayResume"] is not False
    if reusable or resumable:
        raise CorrectedAbiError("attempt")
    if contract["runInvoked"] is not False or contract["runProhibited"] is not True:
        raise CorrectedAbiError("execution")
    if contract["sessionCreated"] is not False or contract["cpuOnly"] is not True:
        raise CorrectedAbiError("execution")
    if contract["arguments"] != ["OrtSessionOptions*", "int"]:
        raise CorrectedAbiError("abi")
    if contract["statusSuccessValue"] != "null":
        raise CorrectedAbiError("abi")


def _require_reviews(
    review_k: Mapping[str, Any],
    review_l: Mapping[str, Any],
    review_m: Mapping[str, Any],
    contract: Mapping[str, Any],
) -> None:
    if review_digest(dict(review_k)) != review_k["reviewDigest"]:
        raise CorrectedAbiError("authority")
    if review_k["reviewDigest"] != TRACK12K_REVIEW_DIGEST:
        raise CorrectedAbiError("authority")
    sealed = cast(Mapping[str, Any], review_k["sealedDigests"])
    if sealed["runtimeSourceAuthority"] != SOURCE_AUTHORITY_DIGEST:
        raise CorrectedAbiError("authority")
    if sealed["evidenceSet"] != EVIDENCE_SET_DIGEST:
        raise CorrectedAbiError("authority")
    if review_digest(dict(review_l)) != review_l["reviewDigest"]:
        raise CorrectedAbiError("historical")
    if review_l["reviewDigest"] != HISTORICAL_REVIEW_DIGEST:
        raise CorrectedAbiError("historical")
    if review_l["acquisitionDisposition"] != TRACK12L_DISPOSITION:
        raise CorrectedAbiError("historical")
    if review_l["failureCode"] != TRACK12L_FAILURE:
        raise CorrectedAbiError("historical")
    if review_l["attemptId"] != CONSUMED_ATTEMPT_ID:
        raise CorrectedAbiError("attempt")
    if review_l["attemptConsumed"] is not True or review_l["attemptResumable"] is not False:
        raise CorrectedAbiError("attempt")
    if review_l["attemptState"] != "transfer-rejected":
        raise CorrectedAbiError("attempt")
    if review_l["freshPlanRequired"] is not True:
        raise CorrectedAbiError("historical")
    if review_digest(dict(review_m)) != review_m["reviewDigest"]:
        raise CorrectedAbiError("abi")
    if review_m["reviewDigest"] != TRACK12M_REVIEW_DIGEST:
        raise CorrectedAbiError("abi")
    if review_m["contractDigest"] != contract["contractDigest"]:
        raise CorrectedAbiError("abi")
    if review_m["newAcquisitionPlanCreated"] is not False:
        raise CorrectedAbiError("historical")
    if review_m["providerBindingDynamicallyVerified"] is not False:
        raise CorrectedAbiError("abi")
    headers = cast(Mapping[str, Any], review_m["headerIdentities"])
    factory = cast(Mapping[str, Any], headers["cpuProviderFactory"])
    c_api = cast(Mapping[str, Any], headers["onnxruntimeCApi"])
    cxx = cast(Mapping[str, Any], headers["onnxruntimeCxxInline"])
    if factory["sha256"] != FACTORY_SHA256 or c_api["sha256"] != C_API_SHA256:
        raise CorrectedAbiError("abi")
    if cxx["sha256"] != CXX_SHA256:
        raise CorrectedAbiError("abi")
    abi = cast(Mapping[str, Any], review_m["abiContract"])
    if abi["signature"] != SIGNATURE or abi["requiredGlobalSymbol"] != VERSIONED_SYMBOL:
        raise CorrectedAbiError("abi")
    if abi["useArena"] != CONTRACT_USE_ARENA or abi["cpuProviderTableMember"] != "absent":
        raise CorrectedAbiError("abi")
    if abi["location"] != "global-c-export":
        raise CorrectedAbiError("abi")


def _require_files(files: object) -> None:
    if not isinstance(files, list) or len(files) != EXPECTED_FILE_COUNT:
        raise CorrectedAbiError("inventory")
    by_path: dict[str, Mapping[str, Any]] = {}
    for item in files:
        if not isinstance(item, Mapping):
            raise CorrectedAbiError("inventory")
        by_path[str(item["path"])] = item
    total = 0
    for path, size, digest, identity in _KNOWN_FILES:
        row = by_path.get(path)
        if row is None or int(row["expectedBytes"]) != size:
            raise CorrectedAbiError("inventory")
        total += size
        if row["localSha256Required"] is not True:
            raise CorrectedAbiError("inventory")
        if digest is None:
            if row["upstreamSha256"] is not None or identity != "local-sha256-required":
                raise CorrectedAbiError("inventory")
            continue
        if row["expectedLocalSha256"] != digest:
            raise CorrectedAbiError("inventory")
        if identity == "sha256" and row["upstreamSha256"] != digest:
            raise CorrectedAbiError("inventory")
        if identity == "canonical-template-digest":
            if row["upstreamIdentity"] != identity or row["upstreamSha256"] is not None:
                raise CorrectedAbiError("protocol")
    if total != EXPECTED_LOGICAL_BYTES or len(by_path) != EXPECTED_FILE_COUNT:
        raise CorrectedAbiError("inventory")


def _abi_binding(contract: Mapping[str, Any], review: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "abiContract": _copy(review["abiContract"]),
        "cApiHeaderSha256": contract["cApiHeaderSha256"],
        "callingConvention": contract["callingConvention"],
        "contractDigest": contract["contractDigest"],
        "cpuOnly": True,
        "cpuTableMemberPresent": False,
        "dynamicVerificationPerformed": False,
        "factoryHeaderSha256": contract["factoryHeaderSha256"],
        "headerIdentities": _copy(review["headerIdentities"]),
        "mechanism": "global-c-export",
        "provider": "CPUExecutionProvider",
        "reviewStatus": "pending-principal-architect-review",
        "runProhibited": True,
        "signature": SIGNATURE,
        "statusSuccessValue": "null",
        "useArena": CONTRACT_USE_ARENA,
        "versionedSymbol": VERSIONED_SYMBOL,
    }


def _require_bound_policy(document: Mapping[str, Any]) -> None:
    if document["sessionId"] != SESSION_ID or document["recordKind"] != PLAN_SCHEMA:
        raise CorrectedAbiError("authority")
    if document["disposition"] != DISPOSITION:
        raise CorrectedAbiError("authority")
    if document["operatorApproval"] != "not-issued" or document["attemptId"] != "not-issued":
        raise CorrectedAbiError("approval")
    transfer_blocked = document["payloadTransferAuthorized"] is not False
    acquisition_blocked = document["acquisitionAuthorized"] is not False
    if transfer_blocked or acquisition_blocked:
        raise CorrectedAbiError("transfer")
    if document["rootsCreated"] is not False or document["externalRootCreated"] is not False:
        raise CorrectedAbiError("root")
    if document["runInvoked"] is not False or document["graphLoaded"] is not False:
        raise CorrectedAbiError("execution")
    if document["modelSessionCreated"] is not False or document["candidateExecuted"] is not False:
        raise CorrectedAbiError("execution")
    if document["providerBindingDynamicallyVerified"] is not False:
        raise CorrectedAbiError("abi")
    storage = cast(Mapping[str, Any], document["storagePolicy"])
    if storage["actualFreeSpaceStatus"] != "pending":
        raise CorrectedAbiError("free-space")
    if storage["sameFilesystem"] is not True or storage["copyFallback"] != "prohibited":
        raise CorrectedAbiError("storage")
    transfer = cast(Mapping[str, Any], document["transferPolicy"])
    if transfer["automaticRetries"] != 0 or transfer["resume"] != "prohibited":
        raise CorrectedAbiError("transfer")
    promotion = cast(Mapping[str, Any], document["promotionPolicy"])
    if promotion["method"] != "same-filesystem-atomic-no-replace-rename":
        raise CorrectedAbiError("promotion")
    if promotion["copyFallback"] != "prohibited" or promotion["authorized"] is not False:
        raise CorrectedAbiError("promotion")
    cleanup = cast(Mapping[str, Any], document["cleanupPolicy"])
    if cleanup["scope"] != "attempt-root-only" or cleanup["performed"] is not False:
        raise CorrectedAbiError("cleanup")
    if cleanup["historicalCandidateDeletion"] != "prohibited":
        raise CorrectedAbiError("cleanup")
    if cleanup["historicalRuntimeDeletion"] != "prohibited":
        raise CorrectedAbiError("cleanup")
    abi = cast(Mapping[str, Any], document["cpuProviderAbi"])
    if abi["contractDigest"] != CONTRACT_DIGEST or abi["mechanism"] != "global-c-export":
        raise CorrectedAbiError("abi")
    if abi["versionedSymbol"] != VERSIONED_SYMBOL:
        raise CorrectedAbiError("abi")
    if abi["dynamicVerificationPerformed"] is not False:
        raise CorrectedAbiError("abi")
    if abi["cpuTableMemberPresent"] is not False or int(abi["useArena"]) != 1:
        raise CorrectedAbiError("abi")
    historical = cast(Mapping[str, Any], document["historicalPlans"])
    track12l = cast(Mapping[str, Any], historical["track12l"])
    if track12l["attemptReusable"] is not False or track12l["reusableForThisSession"] is not False:
        raise CorrectedAbiError("attempt")
    if track12l["attemptId"] != CONSUMED_ATTEMPT_ID or track12l["recordModified"] is not False:
        raise CorrectedAbiError("attempt")
    track12m = cast(Mapping[str, Any], historical["track12m"])
    if track12m["newAcquisitionPlanCreated"] is not False:
        raise CorrectedAbiError("historical")
    if track12m["recordModified"] is not False:
        raise CorrectedAbiError("historical")
    boundary = cast(Mapping[str, Any], document["executionBoundary"])
    if boundary["runAuthorized"] is not False or boundary["inferenceAuthorized"] is not False:
        raise CorrectedAbiError("execution")
    if boundary["tokenizationAuthorized"] is not False:
        raise CorrectedAbiError("execution")
    if boundary["empiricalScreenAuthorized"] is not False:
        raise CorrectedAbiError("execution")
    if document["selectionOutcome"] != "no-selection" or document["productionReady"] is not False:
        raise CorrectedAbiError("frozen")
    if document["weightedScore"] is not None or document["comparisonWinner"] is not None:
        raise CorrectedAbiError("frozen")
    if document["calibrationStatus"] != "not-approved":
        raise CorrectedAbiError("frozen")
    if document["empiricalScreenPassed"] is not False:
        raise CorrectedAbiError("frozen")


def _copy(value: object) -> Any:
    return json.loads(json.dumps(value))


def _read(relative: Path, root: Path | None) -> dict[str, Any]:
    base = repo_root() if root is None else root
    loaded = json.loads((base / relative).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise CorrectedAbiError("record-type")
    return loaded


def _reject_sensitive(document: Mapping[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _BANNED):
        raise CorrectedAbiError("sensitive")
    if "actualFreeBytes" in text or '"deviceId"' in text or "observedAt" in text:
        raise CorrectedAbiError("machine-specific")


def _validate(schema_name: str, document: Mapping[str, Any]) -> None:
    try:
        validate(schema_name, document)
    except SchemaValidationError as exc:
        raise CorrectedAbiError("schema") from exc
