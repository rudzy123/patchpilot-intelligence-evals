"""Pre-acquisition structured-output classification for Track 12.

Official evidence is not an empirical screen pass. Provider enforcement is not
model-native compatibility.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import (
    ANALYSIS_ROWS,
    RETRIEVAL_DATE,
    authority_fields,
    reject_forbidden_text,
    require_digest,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate

SCHEMA_NAME = "structured-output-evidence"
_RECORD = Path("candidates/discovery/structured-output-evidence.json")
DIGEST = "identityDigest"
EVIDENCE_CLASSES: tuple[str, ...] = (
    "model-native-official-evidence",
    "official-prompted-json-evidence",
    "official-function-or-tool-calling-evidence",
    "runtime-constrained-schema-evidence",
    "provider-enforced-schema-evidence",
    "no-official-evidence",
    "conflicting-evidence",
)
OUTCOME_SUPPORTED = "supported-in-principle"
OUTCOME_EMPIRICAL = "requires-empirical-screening"
OUTCOME_UNSUPPORTED = "unsupported"
OUTCOME_BLOCKED = "blocked-by-conflicting-authority"
_FINALIST_OUTCOMES = frozenset({OUTCOME_SUPPORTED, OUTCOME_EMPIRICAL})
_PROVIDER = "provider-enforced-schema-evidence"
_NATIVE = "model-native-official-evidence"
_CONFLICT = "conflicting-evidence"


class StructuredOutputError(ValueError):
    """A structured-output record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def classify_structured_output(
    classes: frozenset[str],
    *,
    explicitly_unsupported: bool,
) -> str:
    """Return one pre-acquisition outcome. Absence is not a pass."""
    unknown = classes - set(EVIDENCE_CLASSES)
    if unknown:
        raise StructuredOutputError("evidence-class")
    if _CONFLICT in classes:
        return OUTCOME_BLOCKED
    if explicitly_unsupported:
        return OUTCOME_UNSUPPORTED
    if _NATIVE in classes:
        return OUTCOME_SUPPORTED
    return OUTCOME_EMPIRICAL


def provider_enforced_only(classes: frozenset[str]) -> bool:
    """True when hosted enforcement is the only structured-output evidence."""
    return classes == frozenset({_PROVIDER})


def finalist_outcome_allowed(outcome: str, classes: frozenset[str]) -> bool:
    """A finalist may still owe the six-run screen. Provider-only evidence may not."""
    if provider_enforced_only(classes):
        return False
    return outcome in _FINALIST_OUTCOMES


def build_structured_output_evidence() -> dict[str, Any]:
    """Seal per-candidate classifications. This does not run a screen."""
    rows = [_row(item) for item in ANALYSIS_ROWS if item["fullyAnalyzed"] is True]
    document = {
        **authority_fields(),
        "classifications": rows,
        "empiricalScreenPassed": False,
        "officialEvidenceEstablishesObservedSchemaCompatibility": False,
        "passThreshold": "six-of-six",
        "retrievalDate": RETRIEVAL_DATE,
        "schemaVersion": "1.0.0",
        "screenRunCount": 6,
    }
    return _seal(document)


def load_structured_output_evidence(root: Path | None = None) -> dict[str, Any]:
    """Load the committed record and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_structured_output_evidence():
        raise MeasurementError("record-drift")
    return loaded


def validate_structured_output_evidence(instance: object) -> None:
    """Validate one document against the schema file in this repository."""
    validate(SCHEMA_NAME, instance)


def _row(item: dict[str, Any]) -> dict[str, Any]:
    classes = frozenset(item["evidenceClasses"])
    outcome = classify_structured_output(
        classes,
        explicitly_unsupported=item["explicitlyUnsupported"] is True,
    )
    return {
        "candidateId": item["candidateId"],
        "empiricalScreenPassed": False,
        "evidenceClasses": sorted(classes),
        "finalistOutcomeAllowed": finalist_outcome_allowed(outcome, classes),
        "preAcquisitionOutcome": outcome,
        "providerEnforcedOnly": provider_enforced_only(classes),
        "screenStillRequired": True,
    }


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != DIGEST}
    payload[DIGEST] = sha256_text(canonical_dumps(payload))
    sealed = {key: payload[key] for key in sorted(payload)}
    reject_forbidden_text(sealed, StructuredOutputError)
    require_digest(sealed, StructuredOutputError)
    try:
        validate_structured_output_evidence(sealed)
    except SchemaValidationError as exc:
        raise StructuredOutputError("schema") from exc
    return sealed
