"""Exact byte difference between the pinned templates. No normalization is applied."""

from __future__ import annotations

import json
import unicodedata
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.dual_template_rendering import render_fixture_rows
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    DIGEST,
    Track12BError,
    common_fields,
    load_templates,
    seal_track12b,
)
from patchpilot_intelligence_evals.schemas import repo_root

SCHEMA_NAME = "template-byte-difference"
_RECORD = Path("candidates/discovery/template-byte-difference.json")
_DIFFERENCE_CLASS = "identity-significant-not-rendering-significant"


def _line_column(data: bytes, offset: int) -> tuple[int, int]:
    line = data[:offset].count(b"\n") + 1
    previous = data.rfind(b"\n", 0, offset)
    return line, offset - previous


def _context(data: bytes, offset: int) -> str:
    start = max(0, offset - 24)
    end = min(len(data), offset + 24)
    return data[start:end].decode("utf-8")


def locate_byte_difference(embedded: bytes, standalone: bytes) -> dict[str, Any]:
    """Locate the one insertion that separates the two pinned byte strings."""
    if embedded == standalone:
        raise Track12BError("templates-equal")
    shared = 0
    limit = min(len(embedded), len(standalone))
    while shared < limit and embedded[shared] == standalone[shared]:
        shared += 1
    if standalone[shared : shared + 2] != b"  " or embedded[shared:] != standalone[shared + 2 :]:
        raise Track12BError("unexpected-difference")
    embedded_text = embedded.decode("utf-8")
    standalone_text = standalone.decode("utf-8")
    line, column = _line_column(standalone, shared)
    return {
        "alreadyNfc": (
            embedded_text == unicodedata.normalize("NFC", embedded_text)
            and standalone_text == unicodedata.normalize("NFC", standalone_text)
        ),
        "bomPresent": embedded.startswith(b"\xef\xbb\xbf")
        or standalone.startswith(b"\xef\xbb\xbf"),
        "byteValues": [32, 32],
        "carriageReturnCount": embedded.count(b"\r") + standalone.count(b"\r"),
        "column": column,
        "differenceClass": _DIFFERENCE_CLASS,
        "differenceCount": 1,
        "embeddedContext": _context(embedded, shared),
        "embeddedFinalNewline": embedded.endswith(b"\n"),
        "embeddedLineFeedCount": embedded.count(b"\n"),
        "embeddedOffset": shared,
        "identitySignificant": True,
        "insertedByteCount": 2,
        "jsonDecodingRemovesDifference": False,
        "line": line,
        "lineEnding": "lf",
        "nfcEqual": unicodedata.normalize("NFC", embedded_text)
        == unicodedata.normalize("NFC", standalone_text),
        "operation": "insert-into-standalone",
        "renderedBytesAffected": False,
        "renderingSignificant": False,
        "standaloneContext": _context(standalone, shared),
        "standaloneFinalNewline": standalone.endswith(b"\n"),
        "standaloneLineFeedCount": standalone.count(b"\n"),
        "standaloneOffset": shared,
    }


def assemble_template_byte_difference() -> dict[str, Any]:
    """Return the unsigned byte-difference record."""
    embedded, standalone = load_templates()
    located = locate_byte_difference(embedded, standalone)
    rows = render_fixture_rows()
    located["renderedBytesAffected"] = not all(row["outputsByteIdentical"] is True for row in rows)
    if (
        located["embeddedOffset"] != 1_229
        or located["line"] != 35
        or located["column"] != 1
        or located["byteValues"] != [32, 32]
        or located["renderedBytesAffected"] is not False
    ):
        raise Track12BError("difference-location")
    return {**common_fields(), **located}


def build_template_byte_difference() -> dict[str, Any]:
    """Seal the byte-difference record."""
    document = assemble_template_byte_difference()
    require_template_byte_difference(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_template_byte_difference(root: Path | None = None) -> dict[str, Any]:
    """Load the committed byte-difference record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_template_byte_difference():
        raise MeasurementError("record-drift")
    return loaded


def require_template_byte_difference(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse normalization or a claim that the byte strings match."""
    if (
        document["normalizationPerformed"] is not False
        or document["identitySignificant"] is not True
    ):
        raise Track12BError("normalization")
    if (
        document["renderingSignificant"] is not False
        or document["renderedBytesAffected"] is not False
    ):
        raise Track12BError("rendering")
    if document["jsonDecodingRemovesDifference"] is not False or document["nfcEqual"] is not False:
        raise Track12BError("normalization")
    if (
        document["differenceClass"] != _DIFFERENCE_CLASS
        or document["operation"] != "insert-into-standalone"
    ):
        raise Track12BError("difference")
    if document["embeddedOffset"] != 1_229 or document["line"] != 35 or document["column"] != 1:
        raise Track12BError("difference-location")
    if sealed:
        seal_track12b({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
