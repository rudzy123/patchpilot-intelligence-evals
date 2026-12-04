"""Track 12C rendering-protocol validators. They read committed records and do not call Run."""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.batch_one_padding_policy import load_batch_one_padding_policy
from patchpilot_intelligence_evals.bounded_renderer_contract import load_bounded_renderer_contract
from patchpilot_intelligence_evals.fixed_render_clock import load_fixed_render_clock
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import (
    load_patchpilot_protocol_rendering_identity,
)
from patchpilot_intelligence_evals.reasoning_mode_policy import load_reasoning_mode_policy
from patchpilot_intelligence_evals.rendering_protocol_override import (
    load_rendering_protocol_override,
)
from patchpilot_intelligence_evals.rendering_protocol_readiness import (
    load_rendering_protocol_readiness,
)
from patchpilot_intelligence_evals.track12c_implementation_review import (
    load_track12c_implementation_review,
)

VALIDATION = (
    "rendering-protocol-override-validation",
    "fixed-render-clock-validation",
    "reasoning-mode-policy-validation",
    "bounded-renderer-contract-validation",
    "batch-one-padding-policy-validation",
    "patchpilot-protocol-rendering-identity-validation",
    "rendering-protocol-readiness-validation",
    "track12c-implementation-review-validation",
)


def register(commands: Any) -> None:
    """Add the Track 12C validators. There is no execute command."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate one committed Track 12C record and return a path-free summary."""
    if command == "rendering-protocol-override-validation":
        document = load_rendering_protocol_override()
        return _ok(disposition=document["disposition"], precedenceRule=document["precedenceRule"])
    if command == "fixed-render-clock-validation":
        document = load_fixed_render_clock()
        return _ok(
            adopted=document["adopted"], hostFallbackPermitted=document["hostFallbackPermitted"]
        )
    if command == "reasoning-mode-policy-validation":
        document = load_reasoning_mode_policy()
        return _ok(authorizedReasoningMode=document["authorizedReasoningMode"])
    if command == "bounded-renderer-contract-validation":
        document = load_bounded_renderer_contract()
        return _ok(arbitraryJinjaClaimed=document["arbitraryJinjaClaimed"])
    if command == "batch-one-padding-policy-validation":
        document = load_batch_one_padding_policy()
        return _ok(generalPaddingAuthority=document["generalPaddingAuthority"])
    if command == "patchpilot-protocol-rendering-identity-validation":
        document = load_patchpilot_protocol_rendering_identity()
        return _ok(protocolDigest=document["protocolDigest"], protocolIdentitySealed=True)
    if command == "rendering-protocol-readiness-validation":
        document = load_rendering_protocol_readiness()
        return _ok(
            acquisitionPlanningReadiness=document["acquisitionPlanningReadiness"],
            renderingProtocolDisposition=document["renderingProtocolDisposition"],
        )
    if command == "track12c-implementation-review-validation":
        document = load_track12c_implementation_review()
        return _ok(verdict=document["verdict"])
    raise KeyError(command)


def _ok(**fields: object) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "status": "ok",
    }
    payload.update(fields)
    return payload
