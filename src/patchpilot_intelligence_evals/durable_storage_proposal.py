"""Track 12P-2 durable-storage proposal for the operator workstation.

The proposed path is not approved and was not created. Observations are sealed
session facts. This module does not create, chmod, move, or delete a root.
"""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.durable_storage_readiness import recomputed_capacity

POLICY_VERSION = "durable-storage-proposal-1.0.0"
PROPOSED_PATH = "/srv/patchpilot-evals-artifacts"
PARENT_PATH = "/srv"
OBSERVED_FREE_BYTES = 1255345926144
OBSERVED_DEVICE = 64513
OBSERVED_FILESYSTEM = "ext4"
OBSERVED_SOURCE = "/dev/mapper/ubuntu--vg-ubuntu--lv"
OPERATOR_SETUP_COMMAND = (
    "sudo install -d -o rudzy123 -g rudzy123 -m 0700 /srv/patchpilot-evals-artifacts"
)


def policy_document() -> dict[str, Any]:
    """Return the Gate C contract. Operator setup remains outstanding."""
    capacity = recomputed_capacity()
    return {
        "ageManaged": False,
        "approvedFilesystems": ["ext4", "xfs"],
        "cleanupCannotCrossAttemptBoundary": True,
        "deviceId": OBSERVED_DEVICE,
        "filesystemType": OBSERVED_FILESYSTEM,
        "historicalRootsUntouched": True,
        "modeRequired": "0700",
        "mountSource": OBSERVED_SOURCE,
        "observedFreeBytes": OBSERVED_FREE_BYTES,
        "operatorOwnedRequired": True,
        "operatorSetupAuthorization": "not-issued",
        "operatorSetupCommand": OPERATOR_SETUP_COMMAND,
        "parentMode": "0755",
        "parentOwner": "root",
        "parentPath": PARENT_PATH,
        "parentSymlinkFree": True,
        "parentUnrelatedContents": False,
        "policyVersion": POLICY_VERSION,
        "postSetupReadBack": "awaiting-operator-action",
        "proposedPath": PROPOSED_PATH,
        "proposedPathApproved": False,
        "proposedPathCreated": False,
        "proposedPathExists": False,
        "requiredFreeBytes": capacity["requiredFreeBytes"],
        "rootCreatedOrModified": False,
        "sameDevicePromotionPairs": True,
        "status": "awaiting-operator-action",
        "symlinkFree": True,
        "tmpfilesParentRule": "q /srv 0755 - - -",
    }


def policy_digest() -> str:
    """Digest the Gate C policy document."""
    return sha256_text(canonical_dumps(policy_document()))
