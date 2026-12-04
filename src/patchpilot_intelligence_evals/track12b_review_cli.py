"""Track 12B template-authority validators. They read committed records and do not call Run."""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.deterministic_clock_policy import load_deterministic_clock_policy
from patchpilot_intelligence_evals.dual_template_rendering import load_dual_template_render_results
from patchpilot_intelligence_evals.jinja_subset_review import load_jinja_subset_review
from patchpilot_intelligence_evals.pinned_template_evidence import load_pinned_template_evidence
from patchpilot_intelligence_evals.protocol_rendering_identity import (
    load_protocol_rendering_identity,
)
from patchpilot_intelligence_evals.special_token_authority import load_special_token_authority
from patchpilot_intelligence_evals.template_authority_decision import (
    load_template_authority_decision,
)
from patchpilot_intelligence_evals.template_byte_difference import load_template_byte_difference
from patchpilot_intelligence_evals.template_readiness_decision import (
    load_template_readiness_decision,
)
from patchpilot_intelligence_evals.template_rendering_fixtures import (
    load_template_rendering_fixtures,
)
from patchpilot_intelligence_evals.track12b_implementation_review import (
    load_track12b_implementation_review,
)

VALIDATION = (
    "pinned-template-evidence-validation",
    "template-byte-difference-validation",
    "template-authority-decision-validation",
    "deterministic-clock-policy-validation",
    "template-rendering-fixture-validation",
    "dual-template-render-result-validation",
    "jinja-subset-review-validation",
    "special-token-authority-validation",
    "protocol-rendering-identity-validation",
    "template-readiness-decision-validation",
    "track12b-implementation-review-validation",
)


def register(commands: Any) -> None:
    """Add the Track 12B validators. There is no execute command."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate one committed Track 12B record and return a path-free summary."""
    if command == "pinned-template-evidence-validation":
        document = load_pinned_template_evidence()
        return _ok(payloadBytesSaved=document["payloadBytesSaved"])
    if command == "template-byte-difference-validation":
        document = load_template_byte_difference()
        return _ok(differenceClass=document["differenceClass"])
    if command == "template-authority-decision-validation":
        document = load_template_authority_decision()
        return _ok(disposition=document["disposition"])
    if command == "deterministic-clock-policy-validation":
        document = load_deterministic_clock_policy()
        return _ok(adopted=document["adopted"])
    if command == "template-rendering-fixture-validation":
        document = load_template_rendering_fixtures()
        return _ok(fixtureCount=document["fixtureCount"])
    if command == "dual-template-render-result-validation":
        document = load_dual_template_render_results()
        return _ok(resultCount=document["resultCount"])
    if command == "jinja-subset-review-validation":
        document = load_jinja_subset_review()
        return _ok(remoteCodeRequired=document["remoteCodeRequired"])
    if command == "special-token-authority-validation":
        document = load_special_token_authority()
        return _ok(padClassification=document["padClassification"])
    if command == "protocol-rendering-identity-validation":
        document = load_protocol_rendering_identity()
        return _ok(overrideRequired=document["overrideRequired"])
    if command == "template-readiness-decision-validation":
        document = load_template_readiness_decision()
        return _ok(disposition=document["disposition"])
    if command == "track12b-implementation-review-validation":
        document = load_track12b_implementation_review()
        return _ok(verdict=document["verdict"])
    raise KeyError(command)


def _ok(**fields: object) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "status": "ok",
    }
    payload.update(fields)
    return payload
