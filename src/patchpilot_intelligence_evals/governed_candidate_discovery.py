"""Track 12 discovery session, identity normalization, and the bounded landscape.

The Track 11A prerequisite record stays closed. This session record is separate.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.artifact_budget import MEMORY_CAP
from patchpilot_intelligence_evals.candidate_discovery import DENIED_FAMILIES, LFM_MODEL_ID
from patchpilot_intelligence_evals.candidate_resource_estimate import (
    artifact_ceiling_status,
    build_candidate_resource_estimate,
    classify_ceiling,
    estimate_resident_bytes,
    kv_cache_bytes,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.discovery_ranking import category_points, discovery_score
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import (
    ANALYSIS_ROWS,
    HISTORICAL_ONNX_REPOSITORY,
    RETRIEVAL_DATE,
    authority_fields,
    normalize_identity,
    reject_forbidden_text,
    require_digest,
    tokenizer_and_configuration_bytes,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.structured_output_evidence import (
    OUTCOME_BLOCKED,
    OUTCOME_UNSUPPORTED,
    classify_structured_output,
)

SCHEMA_NAME = "discovery-candidate"
_RECORD = Path("candidates/discovery/landscape.json")
DIGEST = "identityDigest"
LANDSCAPE_LIMIT = 8
CONTEXT_FLOOR = 8192
GENERATION_FLOOR = 256
_REVISION = re.compile(r"^[0-9a-f]{40}$")
MANDATORY: tuple[str, ...] = (
    "license-not-blocked",
    "immutable-revision",
    "official-artifact-path",
    "offline-load",
    "no-unreviewed-remote-code",
    "no-network-at-load",
    "response-contract-open",
    "tokenizer-and-template",
    "context-floor",
    "generation-floor",
    "resource-bound",
    "not-historical-candidate",
    "not-prior-family",
)
_ARTIFACT_OK = frozenset(
    {"official-ready", "official-runtime-specific", "official-export-required"}
)
_LICENSE_RANKABLE = frozenset({"compatible", "conditionally-compatible"})


class DiscoveryRecordError(ValueError):
    """A landscape record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def mandatory_results(
    row: dict[str, Any], estimate: dict[str, Any], outcome: str
) -> dict[str, str]:
    """Pass or fail each discovery-stage mandatory criterion. Names stay neutral."""
    historical = row["repository"] in {LFM_MODEL_ID, HISTORICAL_ONNX_REPOSITORY}
    resource_ok = estimate["artifactCeilingStatus"] == "within-ceiling" and estimate[
        "memoryClass"
    ] in {"plausibly-within-ceiling", "borderline"}
    results = {
        "license-not-blocked": _pass(row["licenseOutcome"] in _LICENSE_RANKABLE),
        "immutable-revision": _pass(_REVISION.fullmatch(row["revision"]) is not None),
        "official-artifact-path": _pass(row["artifactSupport"] in _ARTIFACT_OK),
        "offline-load": _pass(row["hostedOnly"] is False),
        "no-unreviewed-remote-code": _pass(row["remoteCode"] == "not-required"),
        "no-network-at-load": _pass(row["networkAtLoad"] == "not-required"),
        "response-contract-open": _pass(outcome not in {OUTCOME_UNSUPPORTED, OUTCOME_BLOCKED}),
        "tokenizer-and-template": _pass(
            row["tokenizerPresent"] is True and row["templatePresent"] is True
        ),
        "context-floor": _pass(row["contextTokens"] >= CONTEXT_FLOOR),
        "generation-floor": _pass(row["generationTokens"] >= GENERATION_FLOOR),
        "resource-bound": _pass(resource_ok),
        "not-historical-candidate": _pass(not historical),
        "not-prior-family": _pass(row["familyId"] not in DENIED_FAMILIES),
    }
    if set(results) != set(MANDATORY):
        raise DiscoveryRecordError("mandatory-shape")
    return results


def build_discovery_landscape() -> dict[str, Any]:
    """Seal the session landscape. Research is open only in this Track 12 record."""
    candidates = [_candidate(item) for item in ANALYSIS_ROWS if item["fullyAnalyzed"] is True]
    if len(candidates) > LANDSCAPE_LIMIT:
        raise DiscoveryRecordError("landscape-limit")
    identities = [item["normalizedIdentity"] for item in candidates]
    if len(identities) != len(set(identities)):
        raise DiscoveryRecordError("identity")
    document = {
        **authority_fields(),
        "candidateCount": len(candidates),
        "candidates": candidates,
        "historicalCandidateExcluded": True,
        "maximumCandidates": LANDSCAPE_LIMIT,
        "namedSuccessorBeforeResearch": False,
        "researchBegun": True,
        "retrievalDate": RETRIEVAL_DATE,
        "schemaVersion": "1.0.0",
    }
    return _seal(document)


def load_discovery_landscape(root: Path | None = None) -> dict[str, Any]:
    """Load the committed landscape and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_discovery_landscape():
        raise MeasurementError("record-drift")
    return loaded


def validate_discovery_landscape(instance: object) -> None:
    """Validate one document against the schema file in this repository."""
    validate(SCHEMA_NAME, instance)


def _candidate(item: dict[str, Any]) -> dict[str, Any]:
    classes = frozenset(item["evidenceClasses"])
    outcome = classify_structured_output(
        classes,
        explicitly_unsupported=item["explicitlyUnsupported"] is True,
    )
    graph = item["graphBytes"]
    external = item["externalDataBytes"]
    if not isinstance(graph, int) or not isinstance(external, int):
        raise DiscoveryRecordError("listing")
    tokenizer = tokenizer_and_configuration_bytes()
    published = graph + external + tokenizer
    cache = kv_cache_bytes(
        item["layers"],
        item["kvHeads"],
        item["headDim"],
        8192,
        item["kvBytesPerElement"],
    )
    resident = estimate_resident_bytes(
        external_data_bytes=external,
        graph_bytes=graph,
        kv_bytes=cache,
        tokenizer_bytes=tokenizer,
    )
    estimate = {
        "artifactCeilingStatus": artifact_ceiling_status(published),
        "memoryClass": classify_ceiling(resident, resident, MEMORY_CAP),
    }
    mandatory = mandatory_results(item, estimate, outcome)
    eligible = all(value == "pass" for value in mandatory.values())
    if eligible:
        points = category_points({**item, **estimate, "preAcquisitionOutcome": outcome})
        score = discovery_score(points, ranking_eligible=True)
    else:
        points = None
        score = None
    return {
        "artifactFormat": item["artifactFormat"],
        "artifactSupport": item["artifactSupport"],
        "candidateId": item["candidateId"],
        "categoryScores": points,
        "conflictStatus": item["conflictStatus"],
        "contextTokens": item["contextTokens"],
        "discoveryScore": score,
        "familyId": item["familyId"],
        "generationTokens": item["generationTokens"],
        "licenseOutcome": item["licenseOutcome"],
        "limitationsDocumented": item["limitationsDocumented"],
        "mandatoryCriteria": mandatory,
        "memoryClass": estimate["memoryClass"],
        "networkAtLoad": item["networkAtLoad"],
        "normalizedIdentity": normalize_identity(
            item["publisher"],
            item["repository"],
            item["revision"],
            item["precision"],
            item["artifactFormat"],
        ),
        "parameterCount": item["parameterCount"],
        "preAcquisitionOutcome": outcome,
        "precision": item["precision"],
        "publishedArtifactBytes": published,
        "publisher": item["publisher"],
        "rankingEligible": eligible,
        "remoteCode": item["remoteCode"],
        "repository": item["repository"],
        "residentBytesAt8192": resident,
        "revision": item["revision"],
        "runtimeEvidence": item["runtimeEvidence"],
        "sourceIds": list(item["sourceIds"]),
    }


def _pass(value: bool) -> str:
    return "pass" if value else "fail"


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != DIGEST}
    payload[DIGEST] = sha256_text(canonical_dumps(payload))
    sealed = {key: payload[key] for key in sorted(payload)}
    reject_forbidden_text(sealed, DiscoveryRecordError)
    require_digest(sealed, DiscoveryRecordError)
    try:
        validate_discovery_landscape(sealed)
    except SchemaValidationError as exc:
        raise DiscoveryRecordError("schema") from exc
    build_candidate_resource_estimate()
    return sealed
