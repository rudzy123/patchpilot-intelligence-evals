"""Sealed PatchPilot rendering-protocol identity for the pinned SmolLM3 q4 candidate.

The digest is SHA-256 of the canonical protocol inputs. It is not hand-edited.
The Track 12B protocol-rendering-identity record stays unsealed.
"""

from __future__ import annotations

import hashlib
import json
from functools import cache
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.batch_one_padding_policy import assemble_batch_one_padding_policy
from patchpilot_intelligence_evals.bounded_renderer_contract import (
    assemble_bounded_renderer_contract,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.dual_template_rendering import render_fixture_rows
from patchpilot_intelligence_evals.fixed_render_clock import assemble_fixed_render_clock
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import GOVERNANCE_VERSION
from patchpilot_intelligence_evals.pinned_template_evidence import DIGEST, REVISION
from patchpilot_intelligence_evals.reasoning_mode_policy import assemble_reasoning_mode_policy
from patchpilot_intelligence_evals.response_contract_governance import (
    load_response_contract_governance,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12c_authority import (
    CANONICAL_TEMPLATE_PATH,
    EXPECTED_OUTPUT_DIGESTS,
    OUTPUT_SCHEMA_ID,
    PROTOCOL_VERSION,
    exact_digest,
    seal_track12c,
    track12c_fields,
)
from patchpilot_intelligence_evals.track12c_authority import (
    Track12CError as IdentityError,
)

SCHEMA_NAME = "patchpilot-protocol-rendering-identity"
_RECORD = Path("candidates/discovery/patchpilot-protocol-rendering-identity.json")
_OUTPUT_SCHEMA = Path("schemas/finding-explanation-output.schema.json")


@cache
def rendered_output_digests() -> list[dict[str, str]]:
    """Reproduce the twelve Track 12B standalone output digests."""
    rows = render_fixture_rows()
    observed = [
        (row["fixtureId"], row["standalone"]["outputSha256"], row["outputsByteIdentical"])
        for row in rows
    ]
    expected = list(EXPECTED_OUTPUT_DIGESTS)
    if [(item[0], item[1]) for item in observed] != expected:
        raise IdentityError("fixture")
    if any(item[2] is not True for item in observed):
        raise IdentityError("fixture")
    return [
        {"fixtureId": fixture_id, "outputSha256": digest, "role": "rendering-regression-only"}
        for fixture_id, digest in expected
    ]


def output_schema_digest() -> str:
    """SHA-256 of the committed finding-explanation output schema bytes."""
    return hashlib.sha256((repo_root() / _OUTPUT_SCHEMA).read_bytes()).hexdigest()


def protocol_inputs() -> dict[str, Any]:
    """Return the canonical inputs covered by the protocol digest."""
    clock = assemble_fixed_render_clock()
    mode = assemble_reasoning_mode_policy()
    renderer = assemble_bounded_renderer_contract()
    padding = assemble_batch_one_padding_policy()
    governance = load_response_contract_governance()
    if clock["adopted"] is not True or mode["adopted"] is not True:
        raise IdentityError("protocol")
    if padding["sufficientForBatchSizeOnePlanning"] is not True:
        raise IdentityError("padding")
    if padding["tokenLevelProof"] is not False or renderer["arbitraryJinjaClaimed"] is not False:
        raise IdentityError("protocol")
    return {
        "bosPolicy": {
            "classification": "unresolved",
            "injected": False,
            "token": "<|begin_of_text|>",
            "tokenId": 128000,
        },
        "candidateIdentity": {
            "format": "onnx",
            "precision": "q4",
            "publisher": "HuggingFaceTB",
            "repository": "HuggingFaceTB/SmolLM3-3B-ONNX",
            "revision": REVISION,
        },
        "clockPolicy": {
            "approvedFormats": clock["approvedFormats"],
            "fixedInstant": clock["fixedInstant"],
            "hostFallback": False,
            "locale": clock["locale"],
            "output": clock["expectedClockOutput"],
            "policyVersion": clock["policyVersion"],
            "timezone": clock["timezone"],
        },
        "eosPolicy": {"token": "<|im_end|>", "tokenId": 128012},
        "fixtureSetIdentity": clock["fixtureSetDigest"],
        "governanceVersion": GOVERNANCE_VERSION,
        "jinjaSubsetIdentity": renderer["jinjaSubsetIdentity"],
        "paddingPolicy": {
            "attentionMask": "all-ones",
            "batchSize": 1,
            "generalAuthority": "unresolved",
            "generalEosAsPadAdopted": False,
            "padIdWritten": False,
        },
        "precedenceRule": clock["precedenceRule"],
        "protocolVersion": PROTOCOL_VERSION,
        "reasoningMode": "/no_think",
        "renderedOutputDigests": rendered_output_digests(),
        "rendererIdentity": {
            "approvedFilters": renderer["approvedFilters"],
            "contractVersion": renderer["contractVersion"],
            "module": renderer["rendererModule"],
            "sourceDigest": renderer["rendererSourceDigest"],
        },
        "responseSchema": {
            "governanceDigest": governance["identityDigest"],
            "governanceVersion": GOVERNANCE_VERSION,
            "outputSchemaDigest": output_schema_digest(),
            "outputSchemaId": OUTPUT_SCHEMA_ID,
        },
        "template": {
            "bytes": 5_575,
            "path": CANONICAL_TEMPLATE_PATH,
            "sha256": clock["canonicalTemplateSha256"],
        },
        "undefinedBehavior": {
            "conditional": "false",
            "interpolation": "fail-closed",
        },
    }


def protocol_digest(inputs: dict[str, Any] | None = None) -> str:
    """SHA-256 of the canonical protocol inputs. The digest field is not an input."""
    body = protocol_inputs() if inputs is None else inputs
    return sha256_text(canonical_dumps(body))


def assemble_patchpilot_protocol_rendering_identity() -> dict[str, Any]:
    """Return the unsigned sealed-protocol identity."""
    inputs = protocol_inputs()
    digest = protocol_digest(inputs)
    if protocol_digest(inputs) != digest:
        raise IdentityError("digest")
    if exact_digest(canonical_dumps(inputs).encode("utf-8")) != digest:
        raise IdentityError("digest")
    copied = json.loads(canonical_dumps(inputs))
    copied["template"]["sha256"] = "0" * 64
    if protocol_digest(copied) == digest:
        raise IdentityError("digest")
    return {
        **track12c_fields(),
        "fixtureRole": "rendering-regression-only",
        "productPromptAuthorized": False,
        "protocolDigest": digest,
        "protocolIdentitySealed": True,
        "protocolInputs": inputs,
        "systemOverrideFixtureId": "system-override",
        "systemOverrideOrdinaryUse": "prohibited",
        "track12bProtocolIdentitySealed": False,
    }


def build_patchpilot_protocol_rendering_identity() -> dict[str, Any]:
    """Seal the protocol identity."""
    document = assemble_patchpilot_protocol_rendering_identity()
    require_patchpilot_protocol_rendering_identity(document, sealed=False)
    return seal_track12c(document, SCHEMA_NAME)


def load_patchpilot_protocol_rendering_identity(root: Path | None = None) -> dict[str, Any]:
    """Load the committed protocol identity and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_patchpilot_protocol_rendering_identity():
        raise MeasurementError("record-drift")
    return loaded


def require_patchpilot_protocol_rendering_identity(
    document: dict[str, Any], *, sealed: bool = True
) -> None:
    """Refuse a hand-edited digest or a claim that the Track 12B identity was sealed."""
    if document["protocolDigest"] != protocol_digest(document["protocolInputs"]):
        raise IdentityError("digest")
    if document["protocolIdentitySealed"] is not True:
        raise IdentityError("protocol")
    if document["track12bProtocolIdentitySealed"] is not False:
        raise IdentityError("history")
    if document["productPromptAuthorized"] is not False:
        raise IdentityError("fixture")
    if document["fixtureRole"] != "rendering-regression-only":
        raise IdentityError("fixture")
    if document["systemOverrideOrdinaryUse"] != "prohibited":
        raise IdentityError("system-override")
    digests = [
        (item["fixtureId"], item["outputSha256"])
        for item in document["protocolInputs"]["renderedOutputDigests"]
    ]
    if digests != list(EXPECTED_OUTPUT_DIGESTS):
        raise IdentityError("fixture")
    if sealed:
        seal_track12c({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
