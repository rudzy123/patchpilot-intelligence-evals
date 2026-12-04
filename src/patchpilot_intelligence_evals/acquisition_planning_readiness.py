"""One readiness disposition. This module does not create an acquisition plan."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_resource_budget import (
    assemble_acquisition_resource_budget,
)
from patchpilot_intelligence_evals.graph_metadata_review import assemble_graph_metadata_review
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_artifact_inventory import (
    assemble_pinned_artifact_inventory,
)
from patchpilot_intelligence_evals.pinned_license_review import assemble_pinned_license_review
from patchpilot_intelligence_evals.runtime_compatibility_review import (
    assemble_runtime_compatibility_review,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.tokenizer_template_review import (
    assemble_tokenizer_template_review,
)
from patchpilot_intelligence_evals.track12a_authority import (
    CANDIDATE_ID,
    DIGEST,
    DISPOSITION,
    base_fields,
    body_digest,
    seal,
)
from patchpilot_intelligence_evals.zero_payload_delivery_review import (
    assemble_zero_payload_delivery_review,
)

SCHEMA_NAME = "acquisition-planning-readiness"
_RECORD = Path("candidates/authorization/acquisition-planning-readiness.json")
_AUTHORIZED = "controlled-acquisition-planning-authorized-in-principle"
_EVIDENCE = "further-official-evidence-required"
_RUNTIME = "new-runtime-review-required"
_INELIGIBLE = "candidate-artifact-ineligible"
_BLOCKED = "blocked-by-unresolved-authority"
_MEMORY_OK = frozenset({"borderline", "insufficient-evidence", "plausibly-within-ceiling"})
_PREREQUISITES: tuple[tuple[str, str], ...] = (
    (
        "bind-template-bytes",
        "Bind one pinned template byte string and close the two-byte whitespace disagreement.",
    ),
    (
        "freeze-render-clock",
        "Keep strftime_now off the rendered path or bind it to a frozen clock without remote code.",
    ),
    (
        "inspect-graph-before-promotion",
        "Record opset, tensors, operators, KV dtype, and external-data references first.",
    ),
    (
        "load-proof",
        "Require a no-Run load proof on ONNX Runtime v1.31.1 with the CPU provider.",
    ),
    (
        "bound-resident-memory",
        "Bound resident memory at 4096 and 8192 tokens before treating the ceiling as met.",
    ),
    (
        "rename-only-promotion",
        "Promote by same-filesystem rename. Copy fallback stays prohibited.",
    ),
    (
        "official-https-only",
        "Stop on an unexpected host, a downgrade, a missing length, or an identity mismatch.",
    ),
    (
        "empirical-schema-screen",
        "A later mandatory schema screen stays required. This review does not pass it.",
    ),
)


class Track12AReadinessError(ValueError):
    """A readiness record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def decide_readiness(gates: dict[str, Any]) -> str:
    """Return the one disposition the closed gates allow."""
    if gates["authorityConflict"] is True:
        return _BLOCKED
    if gates["runtimeClass"] == "custom-operator-required" or _ineligible(gates):
        return _INELIGIBLE
    if gates["runtimeClass"] == "new-runtime-required":
        return _RUNTIME
    if _planning_allowed(gates):
        return _AUTHORIZED
    return _EVIDENCE


def current_gates() -> dict[str, Any]:
    """Gates implied by the pinned reviews. The template block withholds planning."""
    resource = assemble_acquisition_resource_budget()
    template = assemble_tokenizer_template_review()
    runtime = assemble_runtime_compatibility_review()
    license_review = assemble_pinned_license_review()
    inventory = assemble_pinned_artifact_inventory()
    contexts = resource["contexts"]
    return {
        "authorityConflict": False,
        "coRevision": template["coRevision"],
        "customOperatorRequired": runtime["customOperatorRequired"],
        "identityExact": inventory["revision"] == base_fields()["revision"],
        "inventoryClosed": inventory["inventoryClosed"],
        "licenseOutcome": license_review["licenseOutcome"],
        "logicalBytesWithinCeiling": resource["logicalBytesWithinCeiling"],
        "materialConflict": template["materialConflict"],
        "memoryClass4096": contexts[0]["classification"],
        "memoryClass8192": contexts[1]["classification"],
        "memoryRiskBounded": resource["memoryRiskBounded"],
        "officialDelivery": True,
        "provenanceFailed": False,
        "remoteCodeRequired": template["trustRemoteCodeRequired"],
        "runtimeClass": runtime["runtimeClass"],
        "storageFeasible": resource["storageFeasible"],
        "templateBlocksPlanning": template["templateBlocksPlanning"],
    }


def assemble_acquisition_planning_readiness() -> dict[str, Any]:
    """Return the unsigned readiness record."""
    gates = current_gates()
    disposition = decide_readiness(gates)
    if disposition != DISPOSITION:
        raise Track12AReadinessError("disposition")
    return {
        **base_fields(),
        "acquisitionPlanCreated": False,
        "cacheRootCreated": False,
        "candidateId": CANDIDATE_ID,
        "decidingGate": "template-conflict-and-unsupported-render",
        "deliveryDigest": body_digest(assemble_zero_payload_delivery_review()),
        "discoveryDisposition": "one-finalist-recommended-for-acquisition-review",
        "discoveryScore": 94,
        "disposition": disposition,
        "graphDigest": body_digest(assemble_graph_metadata_review()),
        "inventoryDigest": body_digest(assemble_pinned_artifact_inventory()),
        "licenseDigest": body_digest(assemble_pinned_license_review()),
        "operatorCheckpoint": "not-issued",
        "preAcquisitionOutcome": "requires-empirical-screening",
        "prerequisites": [
            {"prerequisiteId": item_id, "statement": statement}
            for item_id, statement in _PREREQUISITES
        ],
        "proportionalityOutcome": "withheld-pending-template-resolution",
        "quarantineRootCreated": False,
        "resourceDigest": body_digest(assemble_acquisition_resource_budget()),
        "resultRootCreated": False,
        "reviewStatus": "pending-principal-architect-review",
        "runtimeDigest": body_digest(assemble_runtime_compatibility_review()),
        "templateDigest": body_digest(assemble_tokenizer_template_review()),
        "verifiedRootCreated": False,
    }


def build_acquisition_planning_readiness() -> dict[str, Any]:
    """Seal the readiness record."""
    document = assemble_acquisition_planning_readiness()
    require_acquisition_planning_readiness(document, sealed=False)
    return seal(document, SCHEMA_NAME)


def load_acquisition_planning_readiness(root: Path | None = None) -> dict[str, Any]:
    """Load the committed readiness record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_acquisition_planning_readiness():
        raise MeasurementError("record-drift")
    return loaded


def require_acquisition_planning_readiness(
    document: dict[str, Any], *, sealed: bool = True
) -> None:
    """Refuse a plan, a digest, an approval, or a verified runtime pin."""
    if document["disposition"] != DISPOSITION or document["acquisitionPlanCreated"] is not False:
        raise Track12AReadinessError("plan")
    if document["planDigest"] != "not-issued" or document["operatorApproval"] != "not-issued":
        raise Track12AReadinessError("approval")
    if document["acquisitionAuthorized"] is not False or document["productionReady"] is not False:
        raise Track12AReadinessError("authority")
    if document["selectionOutcome"] != "no-selection" or document["comparisonWinner"] is not None:
        raise Track12AReadinessError("selection")
    if document["calibrationStatus"] != "not-approved" or document["weightedScore"] is not None:
        raise Track12AReadinessError("score")
    if (
        document["empiricalScreenPassed"] is not False
        or document["pinnedRuntimeVersionVerified"] is not False
    ):
        raise Track12AReadinessError("screen")
    if document["quarantineRootCreated"] is not False or document["resultRootCreated"] is not False:
        raise Track12AReadinessError("root")
    if sealed:
        seal({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)


def _ineligible(gates: dict[str, Any]) -> bool:
    if gates["licenseOutcome"] == "incompatible" or gates["remoteCodeRequired"] is True:
        return True
    if gates["customOperatorRequired"] is True or gates["provenanceFailed"] is True:
        return True
    if gates["logicalBytesWithinCeiling"] is False:
        return True
    exceeds_short = gates["memoryClass4096"] == "likely-exceeds-ceiling"
    exceeds_long = gates["memoryClass8192"] == "likely-exceeds-ceiling"
    return bool(exceeds_short or exceeds_long)


def _memory_clause(gates: dict[str, Any]) -> bool:
    classes = (gates["memoryClass4096"], gates["memoryClass8192"])
    if all(item == "plausibly-within-ceiling" for item in classes):
        return True
    if gates["memoryRiskBounded"] is not True:
        return False
    return all(item in _MEMORY_OK for item in classes)


def _planning_allowed(gates: dict[str, Any]) -> bool:
    if gates["identityExact"] is not True or gates["licenseOutcome"] != "compatible":
        return False
    if gates["inventoryClosed"] is not True or gates["officialDelivery"] is not True:
        return False
    if gates["coRevision"] is not True or gates["remoteCodeRequired"] is not False:
        return False
    if gates["templateBlocksPlanning"] is not False or gates["materialConflict"] is not False:
        return False
    if gates["storageFeasible"] is not True or _memory_clause(gates) is not True:
        return False
    return gates["runtimeClass"] in {"supported", "plausible-requires-load-proof"}
