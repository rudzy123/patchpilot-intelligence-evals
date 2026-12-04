"""Shared Track 12C identity, sealing, and frozen authority.

Validators read committed records. This module does not transfer a payload,
clone a repository, load a graph, or call Run.
"""

from __future__ import annotations

import hashlib
from functools import cache
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import (
    APPROVED_CLOCK_FORMAT,
    APPROVED_CLOCK_OUTPUT,
)
from patchpilot_intelligence_evals.pinned_template_evidence import (
    EMBEDDED_SHA256,
    STANDALONE_SHA256,
    Track12BError,
    common_fields,
    seal_track12b,
)
from patchpilot_intelligence_evals.schemas import repo_root

SESSION_ID = "intelligence-track-12c"
PROTOCOL_VERSION = "patchpilot-rendering-protocol-1.0.0"
CLOCK_POLICY_VERSION = "fixed-render-clock-1.0.0"
RENDERER_CONTRACT_VERSION = "bounded-renderer-contract-1.0.0"
FIXED_INSTANT = "2026-01-01T00:00:00Z"
PRECEDENCE_RULE = "patchpilot-standalone-first"
DISPOSITION = "patchpilot-rendering-protocol-adopted"
READINESS = "controlled-acquisition-planning-authorized-in-principle"
RENDERER_MODULE = "patchpilot_intelligence_evals.bounded_template_renderer"
RENDERER_PATH = Path("src/patchpilot_intelligence_evals/bounded_template_renderer.py")
CANONICAL_TEMPLATE_PATH = "candidates/discovery/pinned-standalone-chat-template.jinja"
OUTPUT_SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:finding-explanation-output:v1"
REVIEW_STATUS = "pending-principal-architect-review"
EXPECTED_OUTPUT_DIGESTS: tuple[tuple[str, str], ...] = (
    ("user-only", "0c77c5ef3e2168c8824c58aa385839fbc3280135665e55381d73242bd6a659d8"),
    ("system-and-user", "763083c99ac4fc810f8666bd8d84f5b5d68bb97a94704e5e022ecf8a1bfa5207"),
    ("explicit-think", "eb983f6803274d303fc2d10c7cbffc28ff152e15edc82f8d0b059b71fc338983"),
    ("explicit-no-think", "433d2c5b338f8df59320d8f3d9433b6def083fad7802b9e28f41bbdaf4049ea9"),
    ("system-override", "801b92f6a707a945ecd7369bc887a155de346ff9ce3048147a32f2b56e531495"),
    ("tool-definition", "06c8b02a7e7cc1264e979bde9a28d8cc524681a4bf250276485b449a6f9c9c48"),
    ("tool-call", "500d6f55038183bde8583a568f45e0da0c0bc992db0c6d9f14db8f76cda748ce"),
    ("tool-response", "835a1d2169a95fb2e113dd0dd420a02ab64066991391d831f975dff18af9c7b5"),
    ("response-contract", "a4aa56d21bec064c807d4c2d5813f807cc87d083fdf5c85564f4417114970b97"),
    ("missing-system", "ad8b87b853df94b0783b764760787f9fb415e6688a80e1830ff236cfed8963aa"),
    ("empty-tools", "3a6064e044c1d42cd98f53e11869d172129a6e5a5d2bb93810ae319c4332855a"),
    (
        "date-sensitive-default",
        "28cd715c4e56ac058a7ae2b4eb780cf1a59c19a09ed656ade675a02dde2b1ae4",
    ),
)


class Track12CError(ValueError):
    """A Track 12C record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@cache
def renderer_source_digest() -> str:
    """SHA-256 of the exact renderer source bytes."""
    payload = (repo_root() / RENDERER_PATH).read_bytes()
    return hashlib.sha256(payload).hexdigest()


@cache
def fixture_set_digest() -> str:
    """Identity digest of the sealed Track 12B fixture set."""
    from patchpilot_intelligence_evals.template_rendering_fixtures import (
        load_template_rendering_fixtures,
    )

    return str(load_template_rendering_fixtures()["identityDigest"])


def track12c_fields() -> dict[str, Any]:
    """Frozen authority plus the adopted PatchPilot protocol bindings."""
    fields = common_fields()
    fields.update(
        {
            "adoptedAsPublisherProtocol": False,
            "approvedFormat": APPROVED_CLOCK_FORMAT,
            "authorizedReasoningMode": "/no_think",
            "bosClassification": "unresolved",
            "bosInjected": False,
            "bosTokenId": 128000,
            "canonicalTemplateBytes": 5_575,
            "canonicalTemplatePath": CANONICAL_TEMPLATE_PATH,
            "canonicalTemplateSelected": True,
            "canonicalTemplateSha256": STANDALONE_SHA256,
            "clockPolicyAdopted": True,
            "clockPolicyVersion": CLOCK_POLICY_VERSION,
            "eosToken": "<|im_end|>",
            "eosTokenId": 128012,
            "expectedClockOutput": APPROVED_CLOCK_OUTPUT,
            "fixtureCount": 12,
            "fixtureSetDigest": fixture_set_digest(),
            "fixedInstant": FIXED_INSTANT,
            "generalPaddingAuthority": "unresolved",
            "historicalRecordsChanged": False,
            "hostClockPermitted": False,
            "hostFallbackPermitted": False,
            "hostLocalePermitted": False,
            "hostTimezonePermitted": False,
            "locale": "C",
            "normalizationPerformed": False,
            "padIdWrittenForBatchSizeOne": False,
            "padTokenId": 128004,
            "paddingSide": "unresolved",
            "policyAuthority": "patchpilot-controlled",
            "precedenceRule": PRECEDENCE_RULE,
            "protocolVersion": PROTOCOL_VERSION,
            "publisherDefaultMode": "/think",
            "publisherIntentClaimed": False,
            "publisherPrecedence": "not-established",
            "reasoningModeFixed": True,
            "rendererModule": RENDERER_MODULE,
            "rendererSourceDigest": renderer_source_digest(),
            "sessionId": SESSION_ID,
            "timezone": "UTC",
            "tokenLevelEquivalenceClaimed": False,
        }
    )
    return fields


def require_frozen(document: dict[str, Any]) -> None:
    """Refuse payload authority, publisher-intent claims, or a rewritten template."""
    if document["sessionId"] != SESSION_ID or document["historicalRecordsChanged"] is not False:
        raise Track12CError("history")
    if (
        document["acquisitionAuthorized"] is not False
        or document["payloadTransferAuthorized"] is not False
    ):
        raise Track12CError("authority")
    if document["empiricalScreenPassed"] is not False or document["weightedScore"] is not None:
        raise Track12CError("authority")
    if (
        document["selectionOutcome"] != "no-selection"
        or document["calibrationStatus"] != "not-approved"
    ):
        raise Track12CError("authority")
    if document["comparisonWinner"] is not None or document["productionReady"] is not False:
        raise Track12CError("authority")
    if document["planDigest"] != "not-issued" or document["operatorApproval"] != "not-issued":
        raise Track12CError("plan")
    if document["containsAcquisitionInstructions"] is not False:
        raise Track12CError("plan")
    if document["containsExecutionInstructions"] is not False:
        raise Track12CError("plan")
    if document["payloadBytesSaved"] != 0 or document["tokenizerPayloadDownloaded"] is not False:
        raise Track12CError("payload")
    if document["repositoryCloned"] is not False or document["graphLoaded"] is not False:
        raise Track12CError("payload")
    if document["modelSessionCreated"] is not False or document["runInvoked"] is not False:
        raise Track12CError("execution")
    if document["realModelExecuted"] is not False or document["selected"] is not False:
        raise Track12CError("authority")
    if document["cacheRootCreated"] is not False or document["quarantineRootCreated"] is not False:
        raise Track12CError("plan")
    if document["verifiedRootCreated"] is not False or document["resultRootCreated"] is not False:
        raise Track12CError("plan")
    if (
        document["adoptedAsPublisherProtocol"] is not False
        or document["publisherIntentClaimed"] is not False
    ):
        raise Track12CError("precedence")
    if document["publisherPrecedence"] != "not-established":
        raise Track12CError("precedence")
    if document["policyAuthority"] != "patchpilot-controlled":
        raise Track12CError("precedence")
    if document["precedenceRule"] != PRECEDENCE_RULE:
        raise Track12CError("precedence")
    if document["canonicalTemplateSelected"] is not True:
        raise Track12CError("template")
    if document["canonicalTemplateSha256"] != STANDALONE_SHA256:
        raise Track12CError("template")
    if document["canonicalTemplateSha256"] != document["standaloneTemplateSha256"]:
        raise Track12CError("template")
    if document["embeddedTemplateSha256"] != EMBEDDED_SHA256:
        raise Track12CError("template")
    if document["canonicalTemplateBytes"] != 5_575 or document["fixtureCount"] != 12:
        raise Track12CError("template")
    if document["normalizationPerformed"] is not False:
        raise Track12CError("normalization")
    if document["clockPolicyAdopted"] is not True or document["reasoningModeFixed"] is not True:
        raise Track12CError("protocol")
    if (
        document["authorizedReasoningMode"] != "/no_think"
        or document["publisherDefaultMode"] != "/think"
    ):
        raise Track12CError("mode")
    if (
        document["tokenLevelEquivalenceClaimed"] is not False
        or document["bosInjected"] is not False
    ):
        raise Track12CError("tokenizer")
    if (
        document["generalPaddingAuthority"] != "unresolved"
        or document["bosClassification"] != "unresolved"
    ):
        raise Track12CError("pad")
    if (
        document["padIdWrittenForBatchSizeOne"] is not False
        or document["paddingSide"] != "unresolved"
    ):
        raise Track12CError("pad")
    if document["eosTokenId"] != 128012 or document["eosToken"] != "<|im_end|>":
        raise Track12CError("eos")
    if document["bosTokenId"] != 128000 or document["padTokenId"] != 128004:
        raise Track12CError("eos")
    if (
        document["hostClockPermitted"] is not False
        or document["hostFallbackPermitted"] is not False
    ):
        raise Track12CError("clock")
    if (
        document["hostTimezonePermitted"] is not False
        or document["hostLocalePermitted"] is not False
    ):
        raise Track12CError("clock")
    if document["rendererSourceDigest"] != renderer_source_digest():
        raise Track12CError("renderer")
    if document["fixtureSetDigest"] != fixture_set_digest():
        raise Track12CError("fixture")
    if document["protocolVersion"] != PROTOCOL_VERSION:
        raise Track12CError("protocol")


def seal_track12c(document: dict[str, Any], schema_name: str) -> dict[str, Any]:
    """Add identityDigest with the Track 12B sealer and refuse a frozen-authority drift."""
    try:
        sealed = seal_track12b(document, schema_name)
    except Track12BError as exc:
        raise Track12CError(exc.code) from exc
    require_frozen(sealed)
    return sealed


def exact_digest(payload: bytes) -> str:
    """SHA-256 of exact bytes. No trimming, newline conversion, or Unicode normalization."""
    return hashlib.sha256(payload).hexdigest()
