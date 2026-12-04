"""Storage and memory arithmetic. Non-observed resident values stay estimated."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP, MEMORY_CAP
from patchpilot_intelligence_evals.candidate_resource_estimate import (
    ALLOCATOR_MARGIN_BYTES,
    EXECUTION_BUFFER_BYTES,
    RUNTIME_BASELINE_BYTES,
    kv_cache_bytes,
)
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.rejected_artifact_retention import (
    load_rejected_artifact_retention,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.storage_budget import checked_add, verification_overhead_bytes
from patchpilot_intelligence_evals.track12a_authority import (
    REQUIRED_LOGICAL_BYTES,
    base_fields,
    seal,
)

SCHEMA_NAME = "acquisition-resource-budget"
_RECORD = Path("candidates/discovery/acquisition-resource-budget.json")
_PROFILE = Path("candidates/authorization/evaluation-hardware-profile.json")
_BUDGET = Path("candidates/authorization/candidate-artifact-budget.json")
_JOURNAL = 65_536
_MANIFEST = 1_048_576
_RECEIPT = 65_536
_DIRECTORY_ENTRY = 4_096
_REQUIRED_FILES = 8
_LAYERS = 36
_QUERY_HEADS = 16
_KV_HEADS = 4
_HIDDEN = 2048
_HEAD_DIM = _HIDDEN // _QUERY_HEADS


class Track12AResourceError(ValueError):
    """A resource budget failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def metadata_and_seal_bytes(file_count: int = _REQUIRED_FILES) -> int:
    """Journal, manifest, receipt, and directory reservations for one attempt."""
    overhead = verification_overhead_bytes(file_count)
    directory = _DIRECTORY_ENTRY * (file_count + 1)
    expected = checked_add(checked_add(_JOURNAL, _MANIFEST), checked_add(_RECEIPT, directory))
    if overhead != expected:
        raise Track12AResourceError("overhead")
    return overhead


def storage_terms() -> dict[str, int]:
    """Return the rename and copy peaks. Copy fallback stays prohibited."""
    logical = REQUIRED_LOGICAL_BYTES
    overhead = metadata_and_seal_bytes()
    quarantine = checked_add(logical, overhead)
    retention = load_rejected_artifact_retention()["storage"]
    candidate = int(retention["logicalInventoryBytes"])
    runtime = checked_add(
        int(retention["promotedRuntimeBytes"]), int(retention["runtimeArchiveBytes"])
    )
    if checked_add(candidate, runtime) != int(retention["retainedLogicalBytes"]):
        raise Track12AResourceError("retained")
    safety = _JOURNAL
    rename_peak = checked_add(checked_add(quarantine, candidate), checked_add(runtime, safety))
    copy_peak = checked_add(rename_peak, logical)
    verified_metadata = checked_add(_MANIFEST, _DIRECTORY_ENTRY * (_REQUIRED_FILES + 1))
    steady = checked_add(checked_add(logical, verified_metadata), _RECEIPT)
    return {
        "copyPeakBytes": copy_peak,
        "metadataAndSealBytes": overhead,
        "quarantinePeakBytes": quarantine,
        "renameTransitionPeakBytes": rename_peak,
        "retainedCandidateBytes": candidate,
        "retainedRuntimeBytes": runtime,
        "safetyMarginBytes": safety,
        "sealBytes": _RECEIPT,
        "verifiedMetadataBytes": verified_metadata,
        "verifiedSteadyStateBytes": steady,
    }


def memory_contexts() -> list[dict[str, Any]]:
    """Estimated KV components. Resident weight stays unbounded."""
    rows = []
    for context in (4096, 8192):
        rows.append(
            {
                "classification": "insufficient-evidence",
                "contextTokens": context,
                "formula": "2 * layers * kvHeads * headDim * contextTokens * bytesPerElement",
                "kvBytesAtFloat16": kv_cache_bytes(_LAYERS, _KV_HEADS, _HEAD_DIM, context, 2),
                "kvBytesAtFloat32": kv_cache_bytes(_LAYERS, _KV_HEADS, _HEAD_DIM, context, 4),
                "kvDtype": "unresolved",
                "residentLowerBytes": None,
                "residentUpperBytes": None,
                "valueKind": "estimated",
                "weightResidencyBytes": None,
                "weightResidencyStatus": "unbounded-no-exact-parameter-count",
            }
        )
    return rows


def assemble_acquisition_resource_budget() -> dict[str, Any]:
    """Return the unsigned resource budget."""
    terms = storage_terms()
    profile = json.loads((repo_root() / _PROFILE).read_text(encoding="utf-8"))
    budget = json.loads((repo_root() / _BUDGET).read_text(encoding="utf-8"))
    available = int(profile["availableStorageBytes"])
    multiple = int(budget["minimumFreeStorageMultiple"])
    if available != int(budget["availableStorageBytes"]) or multiple != 2:
        raise Track12AResourceError("profile")
    peak = terms["renameTransitionPeakBytes"]
    feasible = peak * multiple <= available and REQUIRED_LOGICAL_BYTES <= ARTIFACT_CAP
    if feasible is not True:
        raise Track12AResourceError("storage")
    return {
        **base_fields(),
        "allocatorMarginBytes": ALLOCATOR_MARGIN_BYTES,
        "artifactCapBytes": ARTIFACT_CAP,
        "availableStorageBytes": available,
        "batchSize": 1,
        "contexts": memory_contexts(),
        "copyFallbackProhibited": True,
        "currentFreeSpaceObserved": False,
        "executionBufferBytes": EXECUTION_BUFFER_BYTES,
        "freeSpaceFloorBytes": peak,
        "headDim": _HEAD_DIM,
        "headDimStatus": "derived-from-config",
        "hiddenSize": _HIDDEN,
        "kvHeads": _KV_HEADS,
        "layers": _LAYERS,
        "logicalBytesWithinCeiling": True,
        "memoryCapBytes": MEMORY_CAP,
        "memoryRiskBounded": True,
        "parameterCount": None,
        "parameterCountStatus": "card-says-3b-not-exact",
        "queryHeads": _QUERY_HEADS,
        "requiredFileCount": _REQUIRED_FILES,
        "requiredLogicalBytes": REQUIRED_LOGICAL_BYTES,
        "runtimeBaselineBytes": RUNTIME_BASELINE_BYTES,
        "storageFeasible": True,
        "storageMultiple": multiple,
        "transferTemporaryBytes": 0,
        "transferTemporaryStatus": "streaming-into-quarantine-assumed",
        **terms,
    }


def build_acquisition_resource_budget() -> dict[str, Any]:
    """Seal the resource budget."""
    document = assemble_acquisition_resource_budget()
    require_acquisition_resource_budget(document, sealed=False)
    return seal(document, SCHEMA_NAME)


def load_acquisition_resource_budget(root: Path | None = None) -> dict[str, Any]:
    """Load the committed budget and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_acquisition_resource_budget():
        raise MeasurementError("record-drift")
    return loaded


def require_acquisition_resource_budget(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse equating q4 file size with resident memory or a live free-space claim."""
    if document["requiredLogicalBytes"] != REQUIRED_LOGICAL_BYTES:
        raise Track12AResourceError("logical")
    if document["parameterCount"] is not None or document["currentFreeSpaceObserved"] is not False:
        raise Track12AResourceError("observed")
    for row in document["contexts"]:
        if row["classification"] != "insufficient-evidence" or row["valueKind"] != "estimated":
            raise Track12AResourceError("memory")
        if row["residentLowerBytes"] is not None or row["weightResidencyBytes"] is not None:
            raise Track12AResourceError("weight")
        if row["kvDtype"] != "unresolved":
            raise Track12AResourceError("kv")
    expected = storage_terms()
    for key, value in expected.items():
        if document[key] != value:
            raise Track12AResourceError("arithmetic")
    if document["copyFallbackProhibited"] is not True:
        raise Track12AResourceError("copy")
    if document["freeSpaceFloorBytes"] != document["renameTransitionPeakBytes"]:
        raise Track12AResourceError("floor")
    if sealed:
        seal(
            {key: value for key, value in document.items() if key != "identityDigest"}, SCHEMA_NAME
        )
