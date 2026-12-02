"""Track 11A governance validators. They read committed records and do not call Run."""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.future_discovery_prerequisites import (
    load_future_discovery_prerequisites,
)
from patchpilot_intelligence_evals.historical_governance_applicability import (
    load_historical_governance_applicability,
)
from patchpilot_intelligence_evals.mandatory_schema_screen import load_mandatory_schema_screen
from patchpilot_intelligence_evals.pre_acquisition_structured_output import (
    load_pre_acquisition_structured_output,
)
from patchpilot_intelligence_evals.protocol_change_classification import (
    load_protocol_change_classification,
)
from patchpilot_intelligence_evals.response_contract_governance import (
    load_response_contract_governance,
)
from patchpilot_intelligence_evals.track11a_implementation_review import (
    load_track11a_implementation_review,
)

VALIDATION = (
    "response-contract-governance-validation",
    "pre-acquisition-structured-output-evidence-validation",
    "mandatory-schema-screen-validation",
    "protocol-change-classification-validation",
    "historical-governance-applicability-validation",
    "future-discovery-prerequisites-validation",
    "track11a-implementation-review-validation",
)


def register(commands: Any) -> None:
    """Add the Track 11A governance validators. There is no execute command."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate one committed Track 11A record and return a path-free summary."""
    if command == "response-contract-governance-validation":
        document = load_response_contract_governance()
        return _ok(governanceDisposition=document["governanceDisposition"])
    if command == "pre-acquisition-structured-output-evidence-validation":
        document = load_pre_acquisition_structured_output()
        return _ok(exceptionCommitted=document["exceptionCommitted"])
    if command == "mandatory-schema-screen-validation":
        document = load_mandatory_schema_screen()
        return _ok(screenOutcome=document["screenOutcome"])
    if command == "protocol-change-classification-validation":
        document = load_protocol_change_classification()
        return _ok(
            materialChangeCreatesNewProtocolIdentity=document[
                "materialChangeCreatesNewProtocolIdentity"
            ]
        )
    if command == "historical-governance-applicability-validation":
        document = load_historical_governance_applicability()
        return _ok(
            applicability=document["applicability"],
            candidateDisposition=document["candidateDisposition"],
        )
    if command == "future-discovery-prerequisites-validation":
        document = load_future_discovery_prerequisites()
        return _ok(futureDiscoveryReadiness=document["futureDiscoveryReadiness"])
    if command == "track11a-implementation-review-validation":
        document = load_track11a_implementation_review()
        return _ok(
            governanceDisposition=document["governanceDisposition"],
            reviewDigest=document["reviewDigest"],
            reviewStatus=document["reviewStatus"],
            verdict=document["verdict"],
        )
    raise KeyError(command)


def _ok(**fields: object) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "status": "ok",
    }
    payload.update(fields)
    return payload
