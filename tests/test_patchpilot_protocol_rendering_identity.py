"""The protocol digest is reproducible and the Track 12B identity stays unsealed."""

from __future__ import annotations

import json
from pathlib import Path

from patchpilot_intelligence_evals.corpus import canonical_dumps
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import (
    build_patchpilot_protocol_rendering_identity,
    load_patchpilot_protocol_rendering_identity,
    protocol_digest,
)
from patchpilot_intelligence_evals.protocol_rendering_identity import (
    load_protocol_rendering_identity,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12c_authority import EXPECTED_OUTPUT_DIGESTS


def test_protocol_digest_reproduces_and_preserves_track12b() -> None:
    document = load_patchpilot_protocol_rendering_identity()
    assert document == build_patchpilot_protocol_rendering_identity()
    inputs = document["protocolInputs"]
    assert document["protocolDigest"] == protocol_digest(inputs)
    assert protocol_digest(inputs) == protocol_digest(json.loads(canonical_dumps(inputs)))
    copied = json.loads(canonical_dumps(inputs))
    copied["template"]["bytes"] = 5_573
    assert protocol_digest(copied) != document["protocolDigest"]
    assert document["protocolIdentitySealed"] is True
    assert document["track12bProtocolIdentitySealed"] is False
    assert document["productPromptAuthorized"] is False
    assert document["fixtureRole"] == "rendering-regression-only"
    assert document["systemOverrideOrdinaryUse"] == "prohibited"
    observed = [
        (item["fixtureId"], item["outputSha256"]) for item in inputs["renderedOutputDigests"]
    ]
    assert observed == list(EXPECTED_OUTPUT_DIGESTS)
    assert inputs["reasoningMode"] == "/no_think"
    assert inputs["precedenceRule"] == "patchpilot-standalone-first"
    assert inputs["template"]["bytes"] == 5_575
    assert inputs["clockPolicy"]["hostFallback"] is False
    assert inputs["undefinedBehavior"] == {"conditional": "false", "interpolation": "fail-closed"}
    assert inputs["paddingPolicy"]["generalAuthority"] == "unresolved"
    assert inputs["paddingPolicy"]["padIdWritten"] is False
    assert inputs["bosPolicy"]["injected"] is False
    assert inputs["eosPolicy"]["tokenId"] == 128012
    assert inputs["responseSchema"]["outputSchemaId"].endswith("finding-explanation-output:v1")
    historical = load_protocol_rendering_identity()
    assert historical["protocolIdentitySealed"] is False
    assert historical["canonicalTemplateSelected"] is False
    assert historical["clockAdopted"] is False
    assert historical["reasoningModeFixed"] is False
    assert historical["authorizedReasoningMode"] == "not-fixed"
    note = repo_root() / "docs/provenance/track12c-rendering-protocol-review.md"
    assert document["protocolDigest"] in note.read_text(encoding="utf-8")
    assert Path(note).is_file()
