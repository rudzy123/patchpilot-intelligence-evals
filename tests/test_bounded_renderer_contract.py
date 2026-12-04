"""The bounded renderer identity fails closed on undefined and unsupported input."""

from __future__ import annotations

from patchpilot_intelligence_evals.bounded_renderer_contract import (
    build_bounded_renderer_contract,
    load_bounded_renderer_contract,
)
from patchpilot_intelligence_evals.bounded_template_renderer import (
    BoundedTemplateError,
    render_bounded,
)
from patchpilot_intelligence_evals.track12c_authority import (
    RENDERER_CONTRACT_VERSION,
    renderer_source_digest,
)


def test_renderer_contract_seals_identity_and_undefined_behavior() -> None:
    document = load_bounded_renderer_contract()
    assert document == build_bounded_renderer_contract()
    assert document["rendererModule"] == "patchpilot_intelligence_evals.bounded_template_renderer"
    assert document["rendererSourceDigest"] == renderer_source_digest()
    assert document["contractVersion"] == RENDERER_CONTRACT_VERSION
    assert document["arbitraryJinjaClaimed"] is False
    assert document["transformersEquivalenceClaimed"] is False
    assert document["undefinedConditionalValue"] is False
    assert document["undefinedInterpolation"] == "fail-closed"
    assert document["exceptionBehavior"] == "fail-closed"
    assert document["approvedFilters"] == ["tojson"]
    assert document["approvedTests"] == ["defined", "string"]
    assert document["approvedMethods"] == ["lstrip", "replace", "rstrip"]
    for key in (
        "environmentAccess",
        "filesystemAccess",
        "hostClockAccess",
        "importAccess",
        "networkAccess",
        "reflectionAccess",
        "subprocessAccess",
    ):
        assert document[key] is False
    assert document["jinjaSubsetIdentity"]
    assert "strftime-now" in document["supportedConstructs"]
    assert "if" in document["supportedConstructs"]
    messages = [{"role": "user", "content": "Explain synthetic item SYN-1."}]
    try:
        render_bounded("{{ missing }}", messages)
    except BoundedTemplateError as exc:
        assert exc.code == "rendering-failure"
    else:
        raise AssertionError("undefined")
    rendered = render_bounded("{% if missing %}yes{% else %}no{% endif %}", messages)
    assert rendered["outputText"] == "no"
    try:
        render_bounded("{% include 'x' %}", messages)
    except BoundedTemplateError as exc:
        assert exc.code == "unsupported-template-language"
    else:
        raise AssertionError("jinja")
