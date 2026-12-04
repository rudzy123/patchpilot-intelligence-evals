"""Runtime classification for the pinned q4 pair. Verification stays false."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12a_authority import (
    EXECUTION_PROVIDER,
    RUNTIME_CLASS,
    RUNTIME_VERSION,
    base_fields,
    seal,
)

SCHEMA_NAME = "runtime-compatibility-review"
_RECORD = Path("candidates/discovery/runtime-compatibility-review.json")
_CLASSES = frozenset(
    {
        "conflicting",
        "custom-operator-required",
        "insufficient-evidence",
        "new-runtime-required",
        "plausible-requires-load-proof",
        "supported",
    }
)


class Track12ARuntimeError(ValueError):
    """A runtime review failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_runtime_compatibility_review() -> dict[str, Any]:
    """Return the unsigned runtime classification."""
    return {
        **base_fields(),
        "cpuProviderNamedByCard": False,
        "customOperatorRequired": False,
        "executionProvider": EXECUTION_PROVIDER,
        "loadProofRequired": True,
        "newRuntimeRequired": False,
        "runtimeClass": RUNTIME_CLASS,
        "runtimeName": "ONNX Runtime",
        "runtimeVersionNamedByCard": False,
        "runtimeVersionTag": RUNTIME_VERSION,
    }


def build_runtime_compatibility_review() -> dict[str, Any]:
    """Seal the runtime classification."""
    document = assemble_runtime_compatibility_review()
    require_runtime_compatibility_review(document, sealed=False)
    return seal(document, SCHEMA_NAME)


def load_runtime_compatibility_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed runtime review and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_runtime_compatibility_review():
        raise MeasurementError("record-drift")
    return loaded


def require_runtime_compatibility_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a verified runtime pin without a load proof."""
    if document["runtimeClass"] not in _CLASSES:
        raise Track12ARuntimeError("class")
    if document["pinnedRuntimeVersionVerified"] is not False:
        raise Track12ARuntimeError("verified")
    if document["runtimeClass"] == "supported":
        raise Track12ARuntimeError("supported")
    if document["runtimeClass"] != RUNTIME_CLASS or document["loadProofRequired"] is not True:
        raise Track12ARuntimeError("class")
    if (
        document["customOperatorRequired"] is not False
        or document["newRuntimeRequired"] is not False
    ):
        raise Track12ARuntimeError("operator")
    if sealed:
        seal(
            {key: value for key, value in document.items() if key != "identityDigest"}, SCHEMA_NAME
        )
