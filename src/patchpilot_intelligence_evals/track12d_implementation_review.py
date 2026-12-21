"""Principal Architect acceptance of the Track 12D acquisition plan.

The review reads sealed records and does not transfer a payload, create a root,
load a graph, create a session, or call Run. The terminology clarification is
recorded here and does not change the plan digest or the checkpoint digest.
"""

from __future__ import annotations

import inspect
import json
from functools import cache
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_attempt_state import (
    FAILURE_STATES,
    SUCCESS_STATES,
    StateError,
    derive_attempt_id,
    register_attempt,
    transition_rows,
)
from patchpilot_intelligence_evals.acquisition_operator_checkpoint import assemble_checkpoint
from patchpilot_intelligence_evals.acquisition_promotion import (
    PromotionError,
    copy_fallback,
    promote_no_replace,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.filesystem_identity import RENAME_NOREPLACE, rename_noreplace
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.no_run_graph_inspection import (
    external_data_confined,
    judge_inspection,
)
from patchpilot_intelligence_evals.no_run_load_proof import (
    LoadProofError,
    authorize_operation,
    execute_load_proof,
)
from patchpilot_intelligence_evals.official_source_evidence import authority_fields
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_builder, cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    _BANNED,
    ALLOWED_EXTERNAL_LOCATIONS,
    assemble_plan,
    closed_const_schema,
    frozen_authority,
    reject_sensitive,
)
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    SCHEMA_NAME as PLAN_SCHEMA_NAME,
)
from patchpilot_intelligence_evals.track12a_authority import Track12AError, reject_track12a
from patchpilot_intelligence_evals.track12c_implementation_review import (
    build_track12c_implementation_review,
)

SCHEMA_NAME = "track12d-implementation-review"
_RECORD = Path("candidates/authorization/track12d-implementation-review.json")
_ARCHITECTURE = Path("docs/architecture/no-run-graph-and-load-proof.md")
_QUARANTINE = Path("docs/architecture/quarantine-verification-and-sealing.md")
VERDICT = "ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL"
REVIEW_DATE = "2026-12-04"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
DISPOSITION = "acquisition-plan-sealed-awaiting-operator-approval"
PLAN_DIGEST = "908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0"
CHECKPOINT_DIGEST = "a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240"
PROTOCOL_DIGEST = "0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd"
TRACK12C_REVIEW_DIGEST = "a10d88cf6eefc9ba8c6198a2bfb8db823e945f8726b49952c46098cecca6ea12"
CANDIDATE_STATE = "verified-unsealed quarantine candidate"
_ORDER = (
    "transfer",
    "byte verification",
    "verified-unsealed quarantine state",
    "graph inspection",
    "no-Run load proof",
    "verification seal",
    "promotion-ready",
    "atomic promotion",
)
_NOTES = (
    (
        "nonempty-custom-domains-fail-closed",
        "nonempty custom domains fail closed",
    ),
    (
        "bounded-marker-list",
        (
            "reject_sensitive is a bounded marker-list check over constant committed "
            "records and is not represented as a general secret scanner"
        ),
    ),
    (
        "transitions-bound-by-plan-digest",
        "transition arrays are bound through the plan digest",
    ),
    (
        "seal-before-promotion",
        "seal-before-promotion is enforced by the state machine",
    ),
    (
        "external-data-allowlist",
        "the external-data allowlist contains exactly the two approved location strings",
    ),
)
_SCOPE = (
    "This acceptance records the sealed Track 12D acquisition plan and withholds "
    "operator approval. It does not authorize payload transfer, an external root, "
    "a graph load, a model session, Run, candidate selection, calibration, or production use."
)
_JSON_RULE = "JSON is parsed without rewriting bytes."
_ESCAPES = (
    "/onnx/model_q4.onnx_data",
    "../model_q4.onnx_data",
    "onnx:/model_q4.onnx_data",
    "onnx//model_q4.onnx_data",
    "weights.bin",
)


class ReviewError(ValueError):
    """A Track 12D review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@cache
def assemble_track12d_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    plan = assemble_plan()
    checkpoint = assemble_checkpoint()
    track12c = build_track12c_implementation_review()
    _require_sources(plan, checkpoint, track12c)
    _require_behavior(plan, checkpoint)
    document: dict[str, Any] = {**authority_fields(), **frozen_authority()}
    document.update(
        {
            "acquisitionPlanCreated": True,
            "acquisitionPlanDisposition": DISPOSITION,
            "actualFilesystemIdentity": "pending",
            "actualFreeBytes": None,
            "artifactFormat": plan["candidateIdentity"]["format"],
            "authorizedScope": _SCOPE,
            "boundedCorrections": "terminology-clarification-only",
            "candidateStateDuringGraphInspection": CANDIDATE_STATE,
            "candidateStateDuringLoadProof": CANDIDATE_STATE,
            "candidateStateOrder": list(_ORDER),
            "checkpointDigest": checkpoint["checkpointDigest"],
            "checkpointStatus": checkpoint["checkpointStatus"],
            "cleanupBoundary": _cleanup_boundary(plan),
            "cleanupPolicy": _snapshot(plan["cleanupPolicy"]),
            "externalRootCreated": False,
            "failureStates": _snapshot(plan["failureStates"]),
            "fileCount": plan["fileCount"],
            "files": _snapshot(plan["files"]),
            "graphInspectionAuthority": _graph_authority(plan),
            "graphInspectionPolicy": _snapshot(plan["graphInspectionPolicy"]),
            "historicalAcquisitionPlanCreated": track12c["acquisitionPlanCreated"],
            "historicalPlanDigest": track12c["planDigest"],
            "independentReviewNotes": [
                {"noteId": note_id, "statement": statement} for note_id, statement in _NOTES
            ],
            "loadProofAuthority": _load_authority(plan),
            "loadProofPolicy": _snapshot(plan["loadProofPolicy"]),
            "logicalBytes": plan["requiredLogicalBytes"],
            "networkPolicy": _snapshot(plan["networkPolicy"]),
            "observedDeliveryHost": "pending",
            "operatorCheckpointDigest": checkpoint["checkpointDigest"],
            "planDigest": plan["planDigest"],
            "planSchema": PLAN_SCHEMA_NAME,
            "planStatus": plan["planStatus"],
            "planVersion": plan["planVersion"],
            "precision": plan["candidateIdentity"]["precision"],
            "protocolDigest": plan["protocol"]["protocolDigest"],
            "protocolVersion": plan["protocol"]["protocolVersion"],
            "promotionBoundary": _promotion_boundary(plan),
            "promotionPerformed": False,
            "promotionPolicy": _snapshot(plan["promotionPolicy"]),
            "recoveryBoundary": _recovery_boundary(),
            "recoveryPolicy": _snapshot(plan["recoveryPolicy"]),
            "repository": plan["candidateIdentity"]["repository"],
            "requiredLogicalBytes": plan["requiredLogicalBytes"],
            "reviewAuthority": REVIEW_AUTHORITY,
            "reviewDate": REVIEW_DATE,
            "reviewStatus": "accepted-by-principal-systems-architect",
            "revision": plan["candidateIdentity"]["revision"],
            "schemaVersion": "1.0.0",
            "sealBoundary": _seal_boundary(plan),
            "sealPolicy": _snapshot(plan["sealPolicy"]),
            "sessionId": plan["sessionId"],
            "sourceUrlTemplate": plan["sourceUrlTemplate"],
            "storagePolicy": _snapshot(plan["storagePolicy"]),
            "successStates": _snapshot(plan["successStates"]),
            "terminologyChangesCheckpointDigest": False,
            "terminologyChangesPlanDigest": False,
            "track12cReviewDigest": track12c["reviewDigest"],
            "transferPolicy": _snapshot(plan["transferPolicy"]),
            "transitions": _snapshot(plan["transitions"]),
            "verificationBoundary": _verification_boundary(),
            "verdict": VERDICT,
        }
    )
    _require_recorded(document, plan, checkpoint)
    return document


def build_track12d_implementation_review() -> dict[str, Any]:
    """Return the sealed document."""
    return cached_sealed_builder(_build_track12d_implementation_review_uncached)


def _build_track12d_implementation_review_uncached() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12d_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12d_review(document)
    return document


def seal_track12d_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12d_implementation_review())
    require_track12d_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    _reject(document)
    return document


def load_track12d_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12d_implementation_review_uncached, root)


def _load_track12d_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12d_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12d_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12d_implementation_review():
        raise ReviewError("review-drift")
    _require_recorded(document, assemble_plan(), assemble_checkpoint())
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12D implementation review",
        seal_track12d_implementation_review(),
    )


def _require_sources(
    plan: dict[str, Any],
    checkpoint: dict[str, Any],
    track12c: dict[str, Any],
) -> None:
    if plan["planDigest"] != PLAN_DIGEST or checkpoint["checkpointDigest"] != CHECKPOINT_DIGEST:
        raise ReviewError("digest")
    if checkpoint["planDigest"] != plan["planDigest"]:
        raise ReviewError("digest")
    if sha256_text(canonical_dumps({k: v for k, v in plan.items() if k != "planDigest"})) != (
        PLAN_DIGEST
    ):
        raise ReviewError("digest")
    unsigned = {k: v for k, v in checkpoint.items() if k != "checkpointDigest"}
    if sha256_text(canonical_dumps(unsigned)) != CHECKPOINT_DIGEST:
        raise ReviewError("digest")
    if track12c["reviewDigest"] != TRACK12C_REVIEW_DIGEST:
        raise ReviewError("track12c")
    if review_digest(track12c) != TRACK12C_REVIEW_DIGEST:
        raise ReviewError("track12c")
    if track12c["acquisitionPlanCreated"] is not False or track12c["planDigest"] != "not-issued":
        raise ReviewError("track12c")
    if track12c["verdict"] != "PATCHPILOT RENDERING PROTOCOL ADOPTED":
        raise ReviewError("track12c")
    if plan["protocol"]["protocolDigest"] != PROTOCOL_DIGEST:
        raise ReviewError("protocol")
    if plan["protocol"]["protocolDigest"] != track12c["protocolDigest"]:
        raise ReviewError("protocol")
    if plan["protocol"]["protocolVersion"] != "patchpilot-rendering-protocol-1.0.0":
        raise ReviewError("protocol")
    if plan["governance"]["governanceVersion"] != "response-contract-governance-1.0.0":
        raise ReviewError("governance")
    if plan["sessionId"] != "intelligence-track-12d":
        raise ReviewError("identity")
    if plan["planVersion"] != "1.0.0" or plan["schemaVersion"] != "1.0.0":
        raise ReviewError("plan")
    if plan["planStatus"] != "awaiting-operator-approval":
        raise ReviewError("approval")
    if plan["disposition"] != DISPOSITION or checkpoint["disposition"] != DISPOSITION:
        raise ReviewError("disposition")
    if (
        plan["acquisitionPlanCreated"] is not True
        or checkpoint["acquisitionPlanCreated"] is not True
    ):
        raise ReviewError("plan")


def _require_behavior(plan: dict[str, Any], checkpoint: dict[str, Any]) -> None:
    _require_inventory(plan, checkpoint)
    _require_network_and_storage(plan, checkpoint)
    _require_state_machine(plan, checkpoint)
    _require_inspection_and_load(plan)
    _require_seal_promotion_and_cleanup()
    _require_marker_list()
    root = repo_root()
    inspection = (root / _ARCHITECTURE).read_text(encoding="utf-8")
    quarantine = (root / _QUARANTINE).read_text(encoding="utf-8")
    if _JSON_RULE not in quarantine or CANDIDATE_STATE not in inspection:
        raise ReviewError("terminology")
    if "final verified root" in inspection:
        raise ReviewError("terminology")


def _require_inventory(plan: dict[str, Any], checkpoint: dict[str, Any]) -> None:
    files = plan["files"]
    if files != checkpoint["files"] or len(files) != 8 or plan["fileCount"] != 8:
        raise ReviewError("inventory")
    total = sum(int(item["expectedBytes"]) for item in files)
    if total != 2_854_440_223 or plan["requiredLogicalBytes"] != total:
        raise ReviewError("inventory")
    expected = {
        "onnx/model_q4.onnx": (
            300_023,
            "bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d",
            "sha256",
        ),
        "onnx/model_q4.onnx_data": (
            2_842_501_120,
            "0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488",
            "sha256",
        ),
        "tokenizer.json": (
            11_574_059,
            "900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2",
            "sha256",
        ),
        "tokenizer_config.json": (56_919, None, "unavailable"),
        "chat_template.jinja": (
            5_575,
            "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec",
            "canonical-template-digest",
        ),
        "config.json": (2_056, None, "unavailable"),
        "special_tokens_map.json": (289, None, "unavailable"),
        "generation_config.json": (182, None, "unavailable"),
    }
    seen: dict[str, tuple[int, str | None, str]] = {}
    for item in files:
        if item["localSha256Required"] is not True:
            raise ReviewError("inventory")
        if item["upstreamIdentity"] == "canonical-template-digest":
            identity: str | None = item["expectedLocalSha256"]
        else:
            identity = item["upstreamSha256"]
        seen[str(item["path"])] = (
            int(item["expectedBytes"]),
            identity,
            str(item["upstreamIdentity"]),
        )
    if seen != expected:
        raise ReviewError("inventory")
    if plan["transferPolicy"]["localStreamingSha256"] is not True:
        raise ReviewError("inventory")


def _require_network_and_storage(plan: dict[str, Any], checkpoint: dict[str, Any]) -> None:
    network = plan["networkPolicy"]
    transfer = plan["transferPolicy"]
    storage = plan["storagePolicy"]
    if network != checkpoint["networkPolicy"] or transfer != checkpoint["transferPolicy"]:
        raise ReviewError("network")
    if (
        network["allowedInitialHost"] != "huggingface.co"
        or network["allowedDeliveryHost"] != "us.aws.cdn.hf.co"
    ):
        raise ReviewError("network")
    if network["deliveryHostPreflightStatus"] != "not-observed":
        raise ReviewError("network")
    if network["deliveryHostDifference"] != "stop-before-body" or network["httpsOnly"] is not True:
        raise ReviewError("network")
    if network["maxRedirects"] != 1 or network["scheme"] != "https":
        raise ReviewError("network")
    for key in ("authentication", "cookies", "credentials", "signedUrlPersistence"):
        if network[key] != "prohibited":
            raise ReviewError("network")
    if transfer["serial"] is not True or transfer["automaticRetries"] != 0:
        raise ReviewError("transfer")
    if transfer["resume"] != "prohibited" or transfer["overwrite"] != "prohibited":
        raise ReviewError("transfer")
    if (
        transfer["connectTimeoutSeconds"] != 30
        or transfer["headerTimeoutSeconds"] != 120
        or transfer["idleTimeoutSeconds"] != 120
        or transfer["wholeTransferTimeoutSeconds"] != 2_700
    ):
        raise ReviewError("transfer")
    if transfer["perFileHardMaximum"] != "expected-bytes":
        raise ReviewError("transfer")
    if transfer["aggregateHardMaximumBytes"] != 2_854_440_223:
        raise ReviewError("transfer")
    if (
        storage["quarantinePeakBytes"] != 2_855_656_735
        or storage["verifiedSteadyStateBytes"] != 2_855_591_199
        or storage["freeSpaceFloorBytes"] != 7_614_409_548
        or storage["copyTransitionPeakBytes"] != 10_468_849_771
    ):
        raise ReviewError("storage")
    if storage["sameFilesystem"] is not True or storage["copyFallback"] != "prohibited":
        raise ReviewError("storage")
    if storage["actualFreeSpaceStatus"] != "pending":
        raise ReviewError("storage")
    if (
        checkpoint["actualFreeBytes"] is not None
        or checkpoint["actualFreeSpaceStatus"] != "pending"
    ):
        raise ReviewError("storage")
    if plan["externalRootCreated"] is not False or checkpoint["externalRootCreated"] is not False:
        raise ReviewError("root")
    if plan["attemptRoot"]["deviceIdentityCommitted"] is not False:
        raise ReviewError("storage")
    if (
        plan["attemptRoot"]["created"] is not False
        or plan["attemptRoot"]["uniqueNonreusable"] is not True
    ):
        raise ReviewError("attempt")


def _require_state_machine(plan: dict[str, Any], checkpoint: dict[str, Any]) -> None:
    if plan["successStates"] != list(SUCCESS_STATES) or plan["failureStates"] != list(
        FAILURE_STATES
    ):
        raise ReviewError("state")
    if plan["transitions"] != transition_rows():
        raise ReviewError("state")
    for key in ("successStates", "failureStates", "transitions"):
        if key in checkpoint:
            raise ReviewError("state")
    states = plan["successStates"]
    if states.index("verified-unsealed") >= states.index("inspecting"):
        raise ReviewError("state")
    if states.index("inspecting") >= states.index("load-proof-pending"):
        raise ReviewError("state")
    if states.index("load-proof-passed") >= states.index("sealed"):
        raise ReviewError("state")
    if states.index("sealed") >= states.index("promotion-ready"):
        raise ReviewError("state")
    if states.index("promotion-ready") >= states.index("promoted"):
        raise ReviewError("state")
    attempt = derive_attempt_id(PLAN_DIGEST, "A" * 32)
    try:
        register_attempt(register_attempt(set(), attempt), attempt)
    except StateError as exc:
        if exc.code != "attempt-reuse":
            raise ReviewError("attempt") from exc
    else:
        raise ReviewError("attempt")
    if plan["attemptRoot"]["attemptIdDerivation"] != "sha256-of-plan-digest-and-fresh-entropy":
        raise ReviewError("attempt")


def _require_inspection_and_load(plan: dict[str, Any]) -> None:
    locations = tuple(plan["graphInspectionPolicy"]["allowedExternalLocations"])
    if locations != ALLOWED_EXTERNAL_LOCATIONS or len(locations) != 2:
        raise ReviewError("external-data")
    report = _passing_report()
    if judge_inspection(report) != "pass":
        raise ReviewError("inspection")
    custom = dict(report)
    custom["customDomains"] = ["com.microsoft"]
    custom["customOperatorsResolved"] = True
    if judge_inspection(custom) != "custom-operator-unresolved":
        raise ReviewError("custom-domain")
    for location in _ESCAPES:
        if external_data_confined(location):
            raise ReviewError("external-data")
        escaped = dict(report)
        escaped["externalDataLocation"] = location
        if judge_inspection(escaped) != "external-data-escape":
            raise ReviewError("external-data")
    if plan["graphInspectionPolicy"]["run"] != "prohibited":
        raise ReviewError("inspection")
    if plan["graphInspectionPolicy"]["executed"] is not False:
        raise ReviewError("inspection")
    policy = plan["loadProofPolicy"]
    if policy["runtimeVersion"] != "v1.31.1" or policy["provider"] != "CPUExecutionProvider":
        raise ReviewError("load-proof")
    if policy["dependencyClosure"] != "exact" or policy["providerPlugin"] != "prohibited":
        raise ReviewError("load-proof")
    if policy["customOpLibrary"] != "prohibited" or policy["run"] != "mechanically-prohibited":
        raise ReviewError("load-proof")
    if policy["networkDenial"] != "bubblewrap-network-namespace":
        raise ReviewError("load-proof")
    if policy["sessionCreation"] != "only-after-inspection-pass":
        raise ReviewError("load-proof")
    if policy["sessionCreationEstablishesInference"] is not False:
        raise ReviewError("load-proof")
    if policy["sessionCreationEstablishesSelection"] is not False:
        raise ReviewError("load-proof")
    if plan["pinnedRuntimeVersionVerified"] is not False:
        raise ReviewError("load-proof")
    if authorize_operation("create-session") != "session-creation-only":
        raise ReviewError("load-proof")
    for name in ("Run", "run", "session.run"):
        try:
            authorize_operation(name)
        except LoadProofError as exc:
            if exc.code != "run-prohibited":
                raise ReviewError("load-proof") from exc
        else:
            raise ReviewError("load-proof")
    try:
        execute_load_proof()
    except LoadProofError as exc:
        if exc.code != "not-authorized":
            raise ReviewError("load-proof") from exc
    else:
        raise ReviewError("load-proof")


def _require_seal_promotion_and_cleanup() -> None:
    if "seal" in inspect.signature(promote_no_replace).parameters:
        raise ReviewError("promotion")
    promotion = inspect.getsource(promote_no_replace)
    if "0o500" not in promotion or "rename_noreplace(" not in promotion:
        raise ReviewError("promotion")
    if RENAME_NOREPLACE != 1 or "RENAME_NOREPLACE" not in inspect.getsource(rename_noreplace):
        raise ReviewError("promotion")
    try:
        copy_fallback()
    except PromotionError as exc:
        if exc.code != "copy-fallback-prohibited":
            raise ReviewError("promotion") from exc
    else:
        raise ReviewError("promotion")


def _require_marker_list() -> None:
    source = inspect.getsource(reject_sensitive)
    if "any(marker in text for marker in _BANNED)" not in source:
        raise ReviewError("sensitive-check")
    if not isinstance(_BANNED, tuple) or len(_BANNED) < 2:
        raise ReviewError("sensitive-check")
    sample = {"marker": _BANNED[1]}
    try:
        reject_sensitive(sample)
    except Exception as exc:
        code = getattr(exc, "code", "")
        if code != "identity":
            raise ReviewError("sensitive-check") from exc
    else:
        raise ReviewError("sensitive-check")


def _require_recorded(
    document: dict[str, Any],
    plan: dict[str, Any],
    checkpoint: dict[str, Any],
) -> None:
    if document["verdict"] != VERDICT or document["reviewDate"] != REVIEW_DATE:
        raise ReviewError("authority")
    if document["reviewAuthority"] != REVIEW_AUTHORITY:
        raise ReviewError("authority")
    if document["reviewStatus"] != "accepted-by-principal-systems-architect":
        raise ReviewError("authority")
    if document["sessionId"] != "intelligence-track-12d":
        raise ReviewError("identity")
    if document["acquisitionPlanDisposition"] != DISPOSITION:
        raise ReviewError("disposition")
    if document["planSchema"] != PLAN_SCHEMA_NAME or document["planVersion"] != "1.0.0":
        raise ReviewError("plan")
    if (
        document["planDigest"] != PLAN_DIGEST
        or document["operatorCheckpointDigest"] != CHECKPOINT_DIGEST
    ):
        raise ReviewError("digest")
    if document["checkpointDigest"] != checkpoint["checkpointDigest"]:
        raise ReviewError("digest")
    if document["planStatus"] != "awaiting-operator-approval":
        raise ReviewError("approval")
    if document["operatorApproval"] != "not-issued" or plan["operatorApproval"] != "not-issued":
        raise ReviewError("approval")
    if (
        document["payloadTransferAuthorized"] is not False
        or document["acquisitionAuthorized"] is not False
    ):
        raise ReviewError("authority")
    if document["candidateExecuted"] is not False or document["empiricalScreenPassed"] is not False:
        raise ReviewError("authority")
    if document["weightedScore"] is not None or document["comparisonWinner"] is not None:
        raise ReviewError("authority")
    if (
        document["selectionOutcome"] != "no-selection"
        or document["calibrationStatus"] != "not-approved"
    ):
        raise ReviewError("authority")
    if document["productionReady"] is not False:
        raise ReviewError("authority")
    if document["repository"] != "HuggingFaceTB/SmolLM3-3B-ONNX":
        raise ReviewError("identity")
    if document["revision"] != "583cadea149c60c0a737786f61ace5775e165d99":
        raise ReviewError("identity")
    if document["precision"] != "q4" or document["artifactFormat"] != "onnx":
        raise ReviewError("identity")
    if document["protocolVersion"] != "patchpilot-rendering-protocol-1.0.0":
        raise ReviewError("protocol")
    if document["protocolDigest"] != PROTOCOL_DIGEST:
        raise ReviewError("protocol")
    if document["governanceVersion"] != "response-contract-governance-1.0.0":
        raise ReviewError("governance")
    if document["fileCount"] != 8 or document["logicalBytes"] != 2_854_440_223:
        raise ReviewError("inventory")
    if document["candidateStateDuringGraphInspection"] != CANDIDATE_STATE:
        raise ReviewError("terminology")
    if document["candidateStateDuringLoadProof"] != CANDIDATE_STATE:
        raise ReviewError("terminology")
    if document["candidateStateOrder"] != list(_ORDER):
        raise ReviewError("terminology")
    if document["terminologyChangesPlanDigest"] is not False:
        raise ReviewError("terminology")
    if document["terminologyChangesCheckpointDigest"] is not False:
        raise ReviewError("terminology")
    if (
        document["observedDeliveryHost"] != "pending"
        or document["actualFilesystemIdentity"] != "pending"
    ):
        raise ReviewError("storage")
    if document["actualFreeBytes"] is not None or document["externalRootCreated"] is not False:
        raise ReviewError("root")
    if document["promotionPerformed"] is not False or document["runInvoked"] is not False:
        raise ReviewError("execution")
    if document["graphLoaded"] is not False or document["modelSessionCreated"] is not False:
        raise ReviewError("execution")
    if document["payloadBytesTransferred"] != 0:
        raise ReviewError("payload")
    notes = [(item["noteId"], item["statement"]) for item in document["independentReviewNotes"]]
    if notes != list(_NOTES):
        raise ReviewError("notes")
    if document["track12cReviewDigest"] != TRACK12C_REVIEW_DIGEST:
        raise ReviewError("track12c")
    if document["historicalAcquisitionPlanCreated"] is not False:
        raise ReviewError("track12c")
    if document["historicalPlanDigest"] != "not-issued":
        raise ReviewError("track12c")
    if document["boundedCorrections"] != "terminology-clarification-only":
        raise ReviewError("review")


def _graph_authority(plan: dict[str, Any]) -> dict[str, Any]:
    policy = plan["graphInspectionPolicy"]
    return {
        "afterByteVerification": True,
        "allowedExternalLocations": list(policy["allowedExternalLocations"]),
        "candidateState": CANDIDATE_STATE,
        "customOperatorUnresolved": policy["customOperatorUnresolved"],
        "externalDataEscapeFails": True,
        "performed": False,
        "providerUnresolved": policy["providerUnresolved"],
        "recordedEvidence": list(policy["requiredEvidence"]),
        "run": "prohibited",
    }


def _load_authority(plan: dict[str, Any]) -> dict[str, Any]:
    policy = plan["loadProofPolicy"]
    return {
        "candidateState": CANDIDATE_STATE,
        "customOpLibraries": policy["customOpLibrary"],
        "dependencyClosure": "exact-and-independently-verified",
        "network": "denied",
        "performed": False,
        "pinnedRuntimeVersionVerified": False,
        "provider": policy["provider"],
        "providerPlugins": policy["providerPlugin"],
        "run": "mechanically-prohibited",
        "runtime": "ONNX Runtime v1.31.1",
        "sessionCreationEstablishesInference": False,
        "sessionCreationEstablishesMemorySuitability": False,
        "sessionCreationEstablishesProductionReadiness": False,
        "sessionCreationEstablishesSchemaCompatibility": False,
        "sessionCreationEstablishesSelection": False,
        "sessionCreationOnly": True,
    }


def _seal_boundary(plan: dict[str, Any]) -> dict[str, Any]:
    return {
        "issued": False,
        "promotionRequiresValidSeal": True,
        "requiredBefore": list(plan["sealPolicy"]["requiredBefore"]),
    }


def _promotion_boundary(plan: dict[str, Any]) -> dict[str, Any]:
    return {
        "copyFallback": plan["promotionPolicy"]["copyFallback"],
        "existingDestination": plan["promotionPolicy"]["existingDestination"],
        "flag": "RENAME_NOREPLACE",
        "method": "renameat2",
        "performed": False,
        "promotedArtifactMode": "0500",
        "requiresValidSeal": True,
        "sameFilesystem": True,
    }


def _cleanup_boundary(plan: dict[str, Any]) -> dict[str, Any]:
    policy = plan["cleanupPolicy"]
    return {
        "committedEvidenceDeletion": policy["committedEvidenceDeletion"],
        "historicalCandidateDeletion": policy["historicalCandidateDeletion"],
        "historicalRuntimeDeletion": policy["historicalRuntimeDeletion"],
        "performed": False,
        "promotedDataDeletion": policy["promotedDataDeletion"],
        "scope": "exact-rejected-or-incomplete-attempt-root",
    }


def _recovery_boundary() -> dict[str, Any]:
    return {
        "ambiguousState": "operator-review",
        "consumedAttemptReuse": "prohibited",
        "failureEvidence": "preserved",
        "filePresenceEstablishesSuccess": False,
        "partialFiles": "rejected",
    }


def _verification_boundary() -> dict[str, Any]:
    return {
        "canonicalTemplateMatching": True,
        "deviceRejection": True,
        "exactFileCount": 8,
        "exactSizes": True,
        "fifoRejection": True,
        "hardlinkRejection": True,
        "jsonParsingWithoutByteRewriting": True,
        "localStreamingSha256ForAllFiles": True,
        "pathEscapeRejection": True,
        "socketRejection": True,
        "symlinkRejection": True,
        "unexpectedFileRejection": True,
        "upstreamIdentityMatchingWhereAvailable": True,
    }


def _passing_report() -> dict[str, Any]:
    return {
        "customDomains": [],
        "customOperators": [],
        "customOperatorsResolved": True,
        "dynamicDimensions": ["batch", "sequence"],
        "externalDataComplete": True,
        "externalDataCount": 1,
        "externalDataLocation": "onnx/model_q4.onnx_data",
        "graphComplete": True,
        "initializers": [],
        "inputs": [{"dtype": "int64", "name": "input_ids", "rank": 2}],
        "irVersion": 8,
        "kvCacheInterface": "present",
        "logitsOutput": True,
        "opsets": [{"domain": "", "version": 17}],
        "outputs": [{"dtype": "float32", "name": "logits", "rank": 3}],
        "parseSuccess": True,
        "providerResolved": True,
        "providers": ["CPUExecutionProvider"],
        "quantizationOperators": ["MatMulNBits"],
    }


def _snapshot(value: object) -> Any:
    return json.loads(canonical_dumps(value))


def _reject(document: dict[str, Any]) -> None:
    try:
        reject_sensitive(document)
        reject_track12a(document)
    except (ReviewError, Track12AError) as exc:
        raise ReviewError("identity") from exc
    except Exception as exc:
        code = getattr(exc, "code", "")
        if code != "identity":
            raise ReviewError("identity") from exc
        raise ReviewError("identity") from exc
