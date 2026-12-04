"""Contract for the repository bounded renderer. It is not arbitrary Jinja."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import (
    BoundedTemplateError,
    render_bounded,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.jinja_subset_review import assemble_jinja_subset_review
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import DIGEST
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12c_authority import (
    RENDERER_CONTRACT_VERSION,
    RENDERER_PATH,
    seal_track12c,
    track12c_fields,
)
from patchpilot_intelligence_evals.track12c_authority import (
    Track12CError as RendererError,
)

SCHEMA_NAME = "bounded-renderer-contract"
_RECORD = Path("candidates/discovery/bounded-renderer-contract.json")
_GLOBALS = (
    "add_generation_prompt",
    "enable_thinking",
    "messages",
    "namespace",
    "strftime_now",
    "tools",
)
_FILTERS = ("tojson",)
_TESTS = ("defined", "string")
_METHODS = ("lstrip", "replace", "rstrip")
_ALLOWED_IMPORTS = frozenset({"__future__", "dataclasses", "hashlib", "json", "re", "typing"})
_PROHIBITED_CALLS = frozenset({"__import__", "compile", "eval", "exec", "getattr", "open"})


def jinja_subset_identity() -> tuple[str, list[str]]:
    """Return the subset digest and the supported construct names."""
    review = assemble_jinja_subset_review()
    body = [
        {"classification": item["classification"], "construct": item["construct"]}
        for item in review["constructs"]
    ]
    if review["failClosedOnUnsupported"] is not True or review["hostAccessPermitted"] is not False:
        raise RendererError("jinja")
    if (
        review["remoteCodeRequired"] is not False
        or review["newTemplateDependencyAdded"] is not False
    ):
        raise RendererError("jinja")
    supported = [
        item["construct"] for item in body if str(item["classification"]).startswith("supported")
    ]
    if not supported:
        raise RendererError("jinja")
    return sha256_text(canonical_dumps(body)), supported


def _prove_imports() -> None:
    source = (repo_root() / RENDERER_PATH).read_text(encoding="utf-8")
    tree = ast.parse(source)
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            modules.add(node.module.split(".", 1)[0])
    if not modules <= _ALLOWED_IMPORTS:
        raise RendererError("renderer")
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in _PROHIBITED_CALLS:
                raise RendererError("renderer")
    if "datetime.now" in source or "os.environ" in source or "subprocess." in source:
        raise RendererError("renderer")


def _prove_undefined() -> None:
    messages = [{"role": "user", "content": "Explain synthetic item SYN-1."}]
    try:
        render_bounded("{{ missing }}", messages)
    except BoundedTemplateError as exc:
        if exc.code != "rendering-failure":
            raise RendererError("undefined") from exc
    else:
        raise RendererError("undefined")
    rendered = render_bounded("{% if missing %}yes{% else %}no{% endif %}", messages)
    if rendered["outputText"] != "no":
        raise RendererError("undefined")
    try:
        render_bounded("{% include 'x' %}", messages)
    except BoundedTemplateError as exc:
        if exc.code != "unsupported-template-language":
            raise RendererError("jinja") from exc
    else:
        raise RendererError("jinja")


def assemble_bounded_renderer_contract() -> dict[str, Any]:
    """Return the unsigned renderer contract."""
    identity, supported = jinja_subset_identity()
    _prove_imports()
    _prove_undefined()
    return {
        **track12c_fields(),
        "approvedFilters": list(_FILTERS),
        "approvedGlobals": list(_GLOBALS),
        "approvedMethods": list(_METHODS),
        "approvedTests": list(_TESTS),
        "arbitraryJinjaClaimed": False,
        "contractVersion": RENDERER_CONTRACT_VERSION,
        "environmentAccess": False,
        "exceptionBehavior": "fail-closed",
        "filesystemAccess": False,
        "hostClockAccess": False,
        "importAccess": False,
        "jinjaSubsetIdentity": identity,
        "networkAccess": False,
        "reflectionAccess": False,
        "subprocessAccess": False,
        "supportedConstructs": supported,
        "transformersEquivalenceClaimed": False,
        "undefinedConditionalValue": False,
        "undefinedInterpolation": "fail-closed",
    }


def build_bounded_renderer_contract() -> dict[str, Any]:
    """Seal the renderer contract."""
    document = assemble_bounded_renderer_contract()
    require_bounded_renderer_contract(document, sealed=False)
    return seal_track12c(document, SCHEMA_NAME)


def load_bounded_renderer_contract(root: Path | None = None) -> dict[str, Any]:
    """Load the committed renderer contract and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_bounded_renderer_contract():
        raise MeasurementError("record-drift")
    return loaded


def require_bounded_renderer_contract(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse host access, arbitrary Jinja, or rendering of an undefined value."""
    if (
        document["arbitraryJinjaClaimed"] is not False
        or document["transformersEquivalenceClaimed"] is not False
    ):
        raise RendererError("renderer")
    if (
        document["undefinedConditionalValue"] is not False
        or document["undefinedInterpolation"] != "fail-closed"
    ):
        raise RendererError("undefined")
    if document["exceptionBehavior"] != "fail-closed":
        raise RendererError("renderer")
    for key in (
        "environmentAccess",
        "filesystemAccess",
        "hostClockAccess",
        "importAccess",
        "networkAccess",
        "reflectionAccess",
        "subprocessAccess",
    ):
        if document[key] is not False:
            raise RendererError("renderer")
    if document["approvedFilters"] != list(_FILTERS) or document["approvedTests"] != list(_TESTS):
        raise RendererError("jinja")
    if document["approvedMethods"] != list(_METHODS) or document["approvedGlobals"] != list(
        _GLOBALS
    ):
        raise RendererError("jinja")
    if document["contractVersion"] != RENDERER_CONTRACT_VERSION:
        raise RendererError("renderer")
    if not document["jinjaSubsetIdentity"] or not document["supportedConstructs"]:
        raise RendererError("jinja")
    if sealed:
        seal_track12c({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
