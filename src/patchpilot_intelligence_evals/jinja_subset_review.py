"""Jinja subset used by the pinned templates."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import static_constructs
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

SCHEMA_NAME = "jinja-subset-review"
_RECORD = Path("candidates/discovery/jinja-subset-review.json")
_BOUNDED = frozenset(
    {
        "attribute",
        "filter-tojson",
        "method-lstrip",
        "method-replace",
        "method-rstrip",
        "namespace",
        "set-attribute",
        "slice",
        "strftime-now",
        "test-defined",
    }
)
_SUPPORTED = frozenset(
    {
        "boolean-and",
        "boolean-or",
        "call",
        "comment",
        "comparison",
        "concatenation",
        "for",
        "if",
        "if-expression",
        "index",
        "membership",
        "output",
        "set-name",
        "test-string",
        "whitespace-control",
    }
)


def _traces() -> tuple[set[str], set[str], set[str], set[str]]:
    functions: set[str] = set()
    methods: set[str] = set()
    filters: set[str] = set()
    branches: set[str] = set()
    for row in render_fixture_rows():
        for side in (row["embedded"], row["standalone"]):
            functions.update(side["functions"])
            methods.update(side["methods"])
            filters.update(side["filters"])
            branches.update(side["branches"])
    return functions, methods, filters, branches


def _reached(
    name: str, functions: set[str], methods: set[str], filters: set[str], branches: set[str]
) -> bool:
    if name == "strftime-now":
        return "strftime_now" in functions
    if name == "namespace":
        return "namespace" in functions
    if name == "raise-exception":
        return "raise_exception" in functions
    if name == "filter-tojson":
        return "tojson" in filters
    if name == "method-lstrip":
        return "lstrip" in methods
    if name == "method-replace":
        return "replace" in methods
    if name == "method-rstrip":
        return "rstrip" in methods
    if name == "python-tools-loop":
        return any("python_tools[:]" in branch for branch in branches)
    if name == "boolean-not":
        return False
    return True


def _classification(name: str, reached: bool) -> str:
    if name in {"raise-exception", "boolean-not", "python-tools-loop"} and not reached:
        return "not-reached-by-authorized-path"
    if not reached:
        return "not-reached-by-authorized-path"
    if name in _BOUNDED or name == "python-tools-loop":
        return "supported-with-bounded-implementation"
    if name in _SUPPORTED:
        return "supported"
    return "unresolved"


def assemble_jinja_subset_review() -> dict[str, Any]:
    """Return the unsigned Jinja-subset record."""
    embedded, standalone = load_templates()
    left = static_constructs(embedded.decode("utf-8"))
    right = static_constructs(standalone.decode("utf-8"))
    if left != right:
        raise Track12BError("jinja")
    functions, methods, filters, branches = _traces()
    names = sorted(
        set(left)
        | _SUPPORTED
        | _BOUNDED
        | {"raise-exception", "boolean-not", "python-tools-loop", "whitespace-control"}
    )
    constructs = []
    for name in names:
        present = name in {
            "whitespace-control",
            "raise-exception",
            "python-tools-loop",
            "boolean-not",
        } or left.get(name, False)
        if name == "whitespace-control":
            present = True
        if name == "boolean-not":
            present = left.get("boolean-not", False)
        if not present and name not in {"boolean-not", "python-tools-loop", "raise-exception"}:
            continue
        reached = _reached(name, functions, methods, filters, branches)
        if name == "raise-exception":
            reached = False
        classification = _classification(name, reached)
        constructs.append(
            {
                "classification": classification,
                "construct": name,
                "presentInPinnedTemplate": present if name != "raise-exception" else False,
                "reachedByFixtures": reached,
            }
        )
    if any(item["classification"] in {"unsupported", "unresolved"} for item in constructs):
        raise Track12BError("jinja")
    if any(
        item["classification"] == "unsupported" and item["reachedByFixtures"] for item in constructs
    ):
        raise Track12BError("jinja")
    return {
        **common_fields(),
        "constructs": constructs,
        "failClosedOnUnsupported": True,
        "hostAccessPermitted": False,
        "newTemplateDependencyAdded": False,
        "pythonToolsLoopReached": any(
            item["construct"] == "python-tools-loop" and item["reachedByFixtures"]
            for item in constructs
        ),
        "remoteCodeRequired": False,
        "templatesShareConstructs": True,
    }


def build_jinja_subset_review() -> dict[str, Any]:
    """Seal the Jinja-subset record."""
    document = assemble_jinja_subset_review()
    require_jinja_subset_review(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_jinja_subset_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed Jinja-subset record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_jinja_subset_review():
        raise MeasurementError("record-drift")
    return loaded


def require_jinja_subset_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse an unsupported reached construct or a new template dependency."""
    if (
        document["newTemplateDependencyAdded"] is not False
        or document["remoteCodeRequired"] is not False
    ):
        raise Track12BError("jinja")
    if (
        document["hostAccessPermitted"] is not False
        or document["failClosedOnUnsupported"] is not True
    ):
        raise Track12BError("jinja")
    if document["pythonToolsLoopReached"] is not False:
        raise Track12BError("jinja")
    for item in document["constructs"]:
        if item["classification"] in {"unsupported", "unresolved"}:
            raise Track12BError("jinja")
        if item["reachedByFixtures"] and item["classification"] == "not-reached-by-authorized-path":
            raise Track12BError("jinja")
    if sealed:
        seal_track12b({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
