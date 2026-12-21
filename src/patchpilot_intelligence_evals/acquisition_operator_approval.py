"""Independent operator-approval verification.

The verifier checks an Ed25519 signature over a canonical approval envelope.
It does not generate, store, or load a private key. An Agent-writable JSON
record and an Agent-owned TTY prompt are not independent approval.
"""

from __future__ import annotations

import base64
import hashlib
import os
import subprocess
import tempfile
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text

ALGORITHM = "Ed25519"
ALGORITHM_VERSION = "ed25519-approval-1.0.0"
ENVELOPE_VERSION = "operator-approval-envelope-1.0.0"
REPOSITORY = "rudzy123/patchpilot-intelligence-evals"
_DIGEST = frozenset("0123456789abcdef")
_SPKI_PREFIX = bytes.fromhex("302a300506032b6570032100")
_REQUIRED = (
    "algorithm",
    "algorithmVersion",
    "approvedRoutes",
    "attemptId",
    "candidatePrecision",
    "candidateRepository",
    "candidateRevision",
    "checkpointDigest",
    "cleanupScope",
    "deviceId",
    "envelopeVersion",
    "executorCommitSha",
    "expiresAt",
    "filesystemType",
    "freeBytes",
    "historicalManifestDigests",
    "issuedAt",
    "nonce",
    "operatorIdentity",
    "planDigest",
    "publicKeyId",
    "repository",
    "requiredFreeBytes",
    "rootPaths",
    "runtimeArchiveSha256",
    "runtimeCommit",
    "runtimeVersion",
    "sandboxPolicyDigest",
)
_SIGNED_EXCLUDES = frozenset({"signature"})


class ApprovalError(ValueError):
    """Approval verification failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def threat_model() -> dict[str, Any]:
    """Return the same-user threat model. Independence is not claimed."""
    return {
        "agentOwnedTtyPromptIsIndependent": False,
        "agentWritableApprovalFileIsIndependent": False,
        "cursorSharesOperatorUid": True,
        "independenceDemonstrated": False,
        "isolatedSignerObserved": False,
        "privateKeyInRepository": False,
        "sameUserProcessCanReadUserFiles": True,
        "selectedMechanism": "operator-held-ed25519",
        "status": "blocked",
    }


def public_key_id(public_key: bytes) -> str:
    """Return the SHA-256 identity of a raw 32-byte Ed25519 public key."""
    if len(public_key) != 32:
        raise ApprovalError("public-key")
    return hashlib.sha256(public_key).hexdigest()


def signed_payload(envelope: Mapping[str, Any]) -> bytes:
    """Return the canonical bytes covered by the signature."""
    body = {key: envelope[key] for key in envelope if key not in _SIGNED_EXCLUDES}
    return canonical_dumps(body).encode("utf-8")


def envelope_digest(envelope: Mapping[str, Any]) -> str:
    """Digest the unsigned canonical envelope."""
    body = {key: envelope[key] for key in envelope if key not in _SIGNED_EXCLUDES}
    return sha256_text(canonical_dumps(body))


def verify_approval(
    envelope: Mapping[str, Any],
    *,
    public_key: bytes,
    expected: Mapping[str, Any],
    now: str,
    nonce_store: Path,
    consumed_attempts: frozenset[str],
    identity: Mapping[str, Any],
) -> dict[str, Any]:
    """Verify one signed envelope and consume its nonce before side effects."""
    _require_envelope(envelope)
    if envelope.get("signature") in {None, ""}:
        raise ApprovalError("missing-signature")
    if not isinstance(envelope.get("signature"), str):
        raise ApprovalError("missing-signature")
    if public_key_id(public_key) != envelope.get("publicKeyId"):
        raise ApprovalError("wrong-key")
    signature = _decode_signature(str(envelope["signature"]))
    if not _verify_ed25519(public_key, signed_payload(envelope), signature):
        raise ApprovalError("bad-signature")
    _require_binding(envelope, expected)
    _require_fresh(envelope, now)
    _require_identity(identity, str(envelope["executorCommitSha"]))
    attempt = str(envelope["attemptId"])
    if attempt in consumed_attempts:
        raise ApprovalError("consumed-attempt")
    consume_nonce(nonce_store, str(envelope["nonce"]))
    return {
        "algorithm": ALGORITHM,
        "attemptId": attempt,
        "envelopeDigest": envelope_digest(envelope),
        "nonceConsumed": True,
        "verified": True,
    }


def consume_nonce(store: Path, nonce: str) -> None:
    """Consume one nonce with exclusive create. Replay fails closed."""
    if not isinstance(nonce, str) or len(nonce) != 64 or set(nonce) - _DIGEST:
        raise ApprovalError("nonce")
    if store.exists() and store.is_symlink():
        raise ApprovalError("nonce-store")
    store.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = store / nonce
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    try:
        descriptor = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise ApprovalError("replay") from exc
    except OSError as exc:
        raise ApprovalError("nonce-store") from exc
    try:
        os.write(descriptor, nonce.encode("ascii"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    directory = os.open(store, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def reject_unsigned_record(record: Mapping[str, Any]) -> None:
    """Reject an Agent-writable approval record that has no signature."""
    if record.get("signature") in {None, ""}:
        raise ApprovalError("forged-unsigned-record")
    raise ApprovalError("unsigned-record-is-not-independent")


def policy_document() -> dict[str, Any]:
    """Return the approval contract. No private key or host path is stored."""
    model = threat_model()
    return {
        "agentOwnedTtyPromptIsIndependent": False,
        "agentWritableApprovalFileIsIndependent": False,
        "algorithm": ALGORITHM,
        "algorithmVersion": ALGORITHM_VERSION,
        "bindsAttempt": True,
        "bindsCandidateIdentity": True,
        "bindsCheckpoint": True,
        "bindsCleanupScope": True,
        "bindsExactMergedExecutorSha": True,
        "bindsHistoricalManifests": True,
        "bindsPlan": True,
        "bindsRoots": True,
        "bindsRoutes": True,
        "bindsRuntimeIdentity": True,
        "bindsSandboxPolicy": True,
        "bindsStorageObservation": True,
        "envelopeVersion": ENVELOPE_VERSION,
        "independenceDemonstrated": model["independenceDemonstrated"],
        "isolatedSignerObserved": False,
        "nonceReplayProtection": True,
        "operatorPublicKeyStatus": "not-issued",
        "privateKeyGeneratedInSession": False,
        "realOperatorApprovalIssued": False,
        "repository": REPOSITORY,
        "selectedMechanism": "operator-held-ed25519",
        "status": "blocked",
        "verifier": "openssl-ed25519",
    }


def _require_envelope(envelope: Mapping[str, Any]) -> None:
    missing = [key for key in _REQUIRED if key not in envelope]
    if missing:
        raise ApprovalError("envelope")
    if envelope.get("algorithm") != ALGORITHM:
        raise ApprovalError("algorithm")
    if envelope.get("algorithmVersion") != ALGORITHM_VERSION:
        raise ApprovalError("algorithm")
    if envelope.get("envelopeVersion") != ENVELOPE_VERSION:
        raise ApprovalError("envelope")
    if envelope.get("repository") != REPOSITORY:
        raise ApprovalError("repository")
    sha = envelope.get("executorCommitSha")
    if not isinstance(sha, str) or len(sha) != 40 or set(sha) - _DIGEST:
        raise ApprovalError("executor-sha")
    for field in (
        "planDigest",
        "checkpointDigest",
        "attemptId",
        "nonce",
        "runtimeArchiveSha256",
        "sandboxPolicyDigest",
        "publicKeyId",
    ):
        value = envelope.get(field)
        if not isinstance(value, str) or len(value) != 64 or set(value) - _DIGEST:
            raise ApprovalError("envelope")
    if envelope.get("candidateRevision") != expected_revision_shape(
        envelope.get("candidateRevision")
    ):
        raise ApprovalError("candidate")
    if not isinstance(envelope.get("approvedRoutes"), list) or not envelope["approvedRoutes"]:
        raise ApprovalError("routes")
    if not isinstance(envelope.get("rootPaths"), Mapping) or not envelope["rootPaths"]:
        raise ApprovalError("roots")
    if not isinstance(envelope.get("historicalManifestDigests"), Mapping):
        raise ApprovalError("manifests")
    if envelope.get("cleanupScope") != "attempt-root-only":
        raise ApprovalError("cleanup")
    if not isinstance(envelope.get("operatorIdentity"), str) or not envelope["operatorIdentity"]:
        raise ApprovalError("operator")
    if not isinstance(envelope.get("freeBytes"), int) or not isinstance(
        envelope.get("requiredFreeBytes"), int
    ):
        raise ApprovalError("storage")
    if int(envelope["freeBytes"]) < int(envelope["requiredFreeBytes"]):
        raise ApprovalError("storage")


def expected_revision_shape(value: object) -> object:
    """Return the revision when it is a 40-character digest, else a sentinel."""
    if isinstance(value, str) and len(value) == 40 and set(value) <= _DIGEST:
        return value
    return None


def _require_binding(envelope: Mapping[str, Any], expected: Mapping[str, Any]) -> None:
    for field in (
        "executorCommitSha",
        "planDigest",
        "checkpointDigest",
        "attemptId",
        "candidateRepository",
        "candidateRevision",
        "candidatePrecision",
        "runtimeVersion",
        "runtimeCommit",
        "runtimeArchiveSha256",
        "filesystemType",
        "deviceId",
        "sandboxPolicyDigest",
        "cleanupScope",
    ):
        if envelope.get(field) != expected.get(field):
            raise ApprovalError("binding-drift")
    if envelope.get("approvedRoutes") != expected.get("approvedRoutes"):
        raise ApprovalError("binding-drift")
    if envelope.get("rootPaths") != expected.get("rootPaths"):
        raise ApprovalError("binding-drift")
    if envelope.get("historicalManifestDigests") != expected.get("historicalManifestDigests"):
        raise ApprovalError("binding-drift")
    if envelope.get("requiredFreeBytes") != expected.get("requiredFreeBytes"):
        raise ApprovalError("binding-drift")


def _require_fresh(envelope: Mapping[str, Any], now: str) -> None:
    issued = _parse_time(str(envelope["issuedAt"]))
    expires = _parse_time(str(envelope["expiresAt"]))
    current = _parse_time(now)
    if expires <= issued:
        raise ApprovalError("expiry")
    if current < issued or current >= expires:
        raise ApprovalError("expired")


def _require_identity(identity: Mapping[str, Any], sha: str) -> None:
    if identity.get("commitSha") != sha or identity.get("checkCommitSha") != sha:
        raise ApprovalError("unverified-executor")
    if identity.get("dirty") is not False or identity.get("uncommittedExecutor") is not False:
        raise ApprovalError("dirty-executor")
    checks = identity.get("requiredChecks")
    if not isinstance(checks, Mapping) or not checks:
        raise ApprovalError("unverified-ci")
    if any(value != "success" for value in checks.values()):
        raise ApprovalError("unverified-ci")


def _parse_time(value: str) -> datetime:
    if not value.endswith("Z"):
        raise ApprovalError("timestamp")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ApprovalError("timestamp") from exc
    return parsed.astimezone(UTC)


def _decode_signature(value: str) -> bytes:
    try:
        raw = base64.b64decode(value, validate=True)
    except (ValueError, TypeError) as exc:
        raise ApprovalError("missing-signature") from exc
    if len(raw) != 64:
        raise ApprovalError("bad-signature")
    return raw


def _verify_ed25519(public_key: bytes, message: bytes, signature: bytes) -> bool:
    if len(public_key) != 32 or len(signature) != 64:
        return False
    pem = _public_pem(public_key)
    with tempfile.TemporaryDirectory(prefix="patchpilot-approval-") as directory:
        root = Path(directory)
        key_path = root / "public.pem"
        message_path = root / "message.bin"
        signature_path = root / "signature.bin"
        key_path.write_text(pem, encoding="ascii")
        message_path.write_bytes(message)
        signature_path.write_bytes(signature)
        completed = subprocess.run(
            [
                "openssl",
                "pkeyutl",
                "-verify",
                "-pubin",
                "-inkey",
                str(key_path),
                "-sigfile",
                str(signature_path),
                "-rawin",
                "-in",
                str(message_path),
            ],
            check=False,
            shell=False,
            capture_output=True,
            text=True,
        )
    return completed.returncode == 0


def _public_pem(public_key: bytes) -> str:
    der = _SPKI_PREFIX + public_key
    encoded = base64.encodebytes(der).decode("ascii")
    return "-----BEGIN PUBLIC KEY-----\n" + encoded + "-----END PUBLIC KEY-----\n"
