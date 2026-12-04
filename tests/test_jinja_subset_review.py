"""Jinja subset review. Unsupported calls fail closed and add no dependency."""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import (
    BoundedTemplateError,
    render_bounded,
    render_pinned,
)
from patchpilot_intelligence_evals.jinja_subset_review import (
    build_jinja_subset_review,
    load_jinja_subset_review,
)
from patchpilot_intelligence_evals.schemas import repo_root


def _frozen(document: dict[str, Any]) -> None:
    assert document["acquisitionAuthorized"] is False
    assert document["payloadBytesSaved"] == 0
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["newTemplateDependencyAdded"] is False
    assert document["remoteCodeRequired"] is False
    assert document["hostAccessPermitted"] is False


def test_subset_reaches_the_template_and_rejects_unknown_calls() -> None:
    document = load_jinja_subset_review()
    assert document == build_jinja_subset_review()
    _frozen(document)
    assert document["failClosedOnUnsupported"] is True
    assert document["pythonToolsLoopReached"] is False
    assert document["templatesShareConstructs"] is True
    by_name = {item["construct"]: item for item in document["constructs"]}
    assert by_name["strftime-now"]["classification"] == "supported-with-bounded-implementation"
    assert by_name["strftime-now"]["reachedByFixtures"] is True
    assert by_name["filter-tojson"]["reachedByFixtures"] is True
    assert by_name["namespace"]["reachedByFixtures"] is True
    assert by_name["python-tools-loop"]["presentInPinnedTemplate"] is True
    assert by_name["python-tools-loop"]["reachedByFixtures"] is False
    assert by_name["python-tools-loop"]["classification"] == "not-reached-by-authorized-path"
    assert by_name["raise-exception"]["presentInPinnedTemplate"] is False
    assert by_name["raise-exception"]["reachedByFixtures"] is False
    assert by_name["boolean-not"]["reachedByFixtures"] is False
    assert all(item["classification"] != "unsupported" for item in document["constructs"])
    assert all(item["classification"] != "unresolved" for item in document["constructs"])
    messages = [{"role": "user", "content": "SYN-1"}]
    unset = render_bounded(
        "{% if custom_instructions is not defined %}unset{% endif %}",
        messages,
    )
    assert unset["outputText"] == "unset"
    falsy = render_bounded(
        "{% if custom_instructions %}yes{% else %}no{% endif %}",
        messages,
    )
    assert falsy["outputText"] == "no"
    try:
        render_bounded("{{ custom_instructions }}", messages)
    except BoundedTemplateError as exc:
        assert exc.code == "rendering-failure"
    else:
        raise AssertionError("undefined interpolation was accepted")
    try:
        render_bounded("{{ lipsum() }}", messages)
    except BoundedTemplateError as exc:
        assert exc.code == "unsupported-template-language"
    else:
        raise AssertionError("unknown function was accepted")
    try:
        render_bounded("{{ raise_exception('closed') }}", messages)
    except BoundedTemplateError as exc:
        assert exc.code == "template-exception"
    else:
        raise AssertionError("raise_exception was accepted")
    try:
        render_pinned("not-a-pinned-template", messages)
    except BoundedTemplateError as exc:
        assert exc.code == "identity-mismatch"
    else:
        raise AssertionError("unpinned template was accepted")
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/bounded_template_renderer.py"
    ).read_text(encoding="utf-8")
    lowered = source.lower()
    assert "import jinja" not in lowered
    assert "jinja2" not in lowered
    project = (repo_root() / "pyproject.toml").read_text(encoding="utf-8").lower()
    assert "jinja2" not in project
