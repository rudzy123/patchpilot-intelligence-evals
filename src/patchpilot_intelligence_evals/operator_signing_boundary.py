"""Track 12P-2 independent operator-signing boundary.

The merged Track 12P-1 Ed25519 envelope and verifier stay unchanged. This
module adds fail-closed revocation and nonce-state checks and records the
same-user isolation result. It does not generate, load, or request a real
private key.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_operator_approval import (
    ALGORITHM,
    ALGORITHM_VERSION,
    ENVELOPE_VERSION,
    REPOSITORY,
    ApprovalError,
    public_key_id,
    verify_approval,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text

POLICY_VERSION = "operator-signing-boundary-1.0.0"
PROPOSED_SIGNER_USER = "patchpilot-signer"
PROPOSED_PRIVATE_KEY = "/opt/patchpilot-evals/signer/ed25519.pem"
PROPOSED_PUBLIC_KEY = "/etc/patchpilot-evals/operator-approval.pub"
PROPOSED_REVOCATION = "/etc/patchpilot-evals/operator-approval.revoked"


class SigningBoundaryError(ValueError):
    """A signing-boundary check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def threat_model() -> dict[str, Any]:
    """Return the observed same-user threat model. Independence is not claimed."""
    return {
        "cursorEffectiveUid": 1000,
        "cursorEffectiveUser": "rudzy123",
        "cursorSharesOperatorUid": True,
        "dedicatedSignerUserPresent": False,
        "dockerGroupMember": True,
        "dockerSocketGroupAccessible": True,
        "hardwareSignerObserved": False,
        "independenceDemonstrated": False,
        "isolatedSignerObserved": False,
        "lxdGroupMember": True,
        "passwordlessSudo": "unresolved",
        "privateKeyGeneratedInSession": False,
        "realSignatureIssued": False,
        "sshAgentPresentInCursorEnvironment": True,
        "sudoersReadableByCursor": False,
        "sudoGroupMember": True,
        "sudoInvoked": False,
    }


def proposed_architecture() -> dict[str, Any]:
    """Return the operator-controlled signer design. Setup is not executed."""
    return {
        "algorithm": ALGORITHM,
        "algorithmVersion": ALGORITHM_VERSION,
        "ceremony": "manual-operator-action-outside-cursor",
        "envelopeVersion": ENVELOPE_VERSION,
        "hardwareBackedAlternative": "physical-user-presence-token",
        "privateKeyCustody": "signer-account-or-hardware-token",
        "proposedPrivateKeyPath": PROPOSED_PRIVATE_KEY,
        "proposedPublicTrustAnchor": PROPOSED_PUBLIC_KEY,
        "proposedRevocationList": PROPOSED_REVOCATION,
        "proposedSignerUser": PROPOSED_SIGNER_USER,
        "publicKeyMode": "0444",
        "publicKeyOwner": "root",
        "repository": REPOSITORY,
        "signedEnvelopeTransferOnly": True,
        "verifier": "openssl-ed25519",
    }


def policy_document() -> dict[str, Any]:
    """Return the Gate A contract. Isolation remains undemonstrated."""
    model = threat_model()
    architecture = proposed_architecture()
    return {
        "architecture": architecture,
        "bindsAttempt": True,
        "bindsCandidateIdentity": True,
        "bindsCheckpoint": True,
        "bindsExactMergedExecutorSha": True,
        "bindsPlan": True,
        "bindsRoots": True,
        "bindsRuntimeIdentity": True,
        "bindsStorageObservation": True,
        "envelopeSemanticsUnchanged": True,
        "independenceDemonstrated": False,
        "mergedVerifier": "openssl-ed25519",
        "operatorPublicKeyStatus": "not-issued",
        "operatorSetupAuthorization": "not-issued",
        "policyVersion": POLICY_VERSION,
        "privateKeyGeneratedInSession": False,
        "realOperatorApprovalIssued": False,
        "revocationStateRequired": True,
        "status": "blocked",
        "threatModel": model,
    }


def policy_digest() -> str:
    """Digest the Gate A policy document."""
    return sha256_text(canonical_dumps(policy_document()))


def verify_operator_envelope(
    envelope: Mapping[str, Any],
    *,
    public_key: bytes,
    expected: Mapping[str, Any],
    now: str,
    nonce_store: Path | None,
    consumed_attempts: frozenset[str],
    identity: Mapping[str, Any],
    revoked_key_ids: frozenset[str] | None,
) -> dict[str, Any]:
    """Verify one envelope after requiring revocation and nonce state."""
    revoked = _require_revocation_state(revoked_key_ids)
    store = _require_nonce_store(nonce_store)
    key_id = public_key_id(public_key)
    if key_id in revoked:
        raise SigningBoundaryError("revoked-key")
    envelope_key = envelope.get("publicKeyId")
    if isinstance(envelope_key, str) and envelope_key in revoked:
        raise SigningBoundaryError("revoked-key")
    try:
        result = verify_approval(
            envelope,
            public_key=public_key,
            expected=expected,
            now=now,
            nonce_store=store,
            consumed_attempts=consumed_attempts,
            identity=identity,
        )
    except ApprovalError as exc:
        raise SigningBoundaryError(exc.code) from exc
    result = dict(result)
    result["revocationChecked"] = True
    return result


def _require_revocation_state(revoked_key_ids: frozenset[str] | None) -> frozenset[str]:
    if revoked_key_ids is None:
        raise SigningBoundaryError("missing-revocation-state")
    if not isinstance(revoked_key_ids, frozenset):
        raise SigningBoundaryError("missing-revocation-state")
    return revoked_key_ids


def _require_nonce_store(nonce_store: Path | None) -> Path:
    if nonce_store is None:
        raise SigningBoundaryError("missing-nonce-state")
    if nonce_store.exists() and nonce_store.is_symlink():
        raise SigningBoundaryError("nonce-store")
    return nonce_store
