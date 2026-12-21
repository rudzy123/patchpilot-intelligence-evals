"""Principal Architect acceptance of the Track 12A fail-closed readiness analysis.

The review reads committed records and does not call Run. It does not create
an acquisition plan, a plan digest, or an operator approval.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_plan import reject_sensitive
from patchpilot_intelligence_evals.acquisition_planning_readiness import (
    load_acquisition_planning_readiness,
)
from patchpilot_intelligence_evals.acquisition_proportionality import (
    load_acquisition_proportionality,
)
from patchpilot_intelligence_evals.acquisition_resource_budget import (
    load_acquisition_resource_budget,
)
from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP
from patchpilot_intelligence_evals.candidate_resource_estimate import kv_cache_bytes
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.graph_metadata_review import load_graph_metadata_review
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_artifact_inventory import load_pinned_artifact_inventory
from patchpilot_intelligence_evals.pinned_license_review import load_pinned_license_review
from patchpilot_intelligence_evals.runtime_compatibility_review import (
    load_runtime_compatibility_review,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.tokenizer_template_review import load_tokenizer_template_review
from patchpilot_intelligence_evals.track12_implementation_review import (
    build_track12_implementation_review,
)
from patchpilot_intelligence_evals.track12a_authority import (
    CANDIDATE_ID,
    DISPOSITION,
    EXTERNAL_DATA_PATH,
    GRAPH_PATH,
    PRECISION,
    REPOSITORY,
    REVISION,
    RUNTIME_CLASS,
    base_fields,
    body_digest,
    reject_track12a,
)
from patchpilot_intelligence_evals.zero_payload_delivery_review import (
    load_zero_payload_delivery_review,
)

SCHEMA_NAME = "track12a-implementation-review"
_RECORD = Path("candidates/authorization/track12a-implementation-review.json")
VERDICT = "FURTHER OFFICIAL EVIDENCE REQUIRED"
REVIEW_DATE = "2026-12-04"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
DECIDING_GATE = "template-conflict-and-unsupported-render"
_GRAPH_SHA = "bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d"
_DATA_SHA = "0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488"
_TOKENIZER_SHA = "900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2"
_EMBEDDED_SHA = "253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184"
_STANDALONE_SHA = "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec"
_REQUIRED_FILES: tuple[tuple[str, str, int, str | None], ...] = (
    ("onnx/model_q4.onnx", "required-runtime-payload", 300_023, _GRAPH_SHA),
    ("onnx/model_q4.onnx_data", "required-runtime-payload", 2_842_501_120, _DATA_SHA),
    ("tokenizer.json", "required-tokenizer-payload", 11_574_059, _TOKENIZER_SHA),
    ("tokenizer_config.json", "required-configuration", 56_919, None),
    ("chat_template.jinja", "required-template", 5_575, None),
    ("config.json", "required-configuration", 2_056, None),
    ("special_tokens_map.json", "required-configuration", 289, None),
    ("generation_config.json", "required-configuration", 182, None),
)
_UNRESOLVED_REQUIRED = (
    "custom-domains",
    "input-names",
    "input-types",
    "kv-cache-dtype",
    "kv-cache-names",
    "onnx-opset",
    "output-names",
    "output-types",
    "quantization-operators",
    "relative-path-confinement",
    "required-execution-provider",
)
_SCOPE = (
    "This acceptance records the Track 12A fail-closed readiness analysis. "
    "It does not authorize an acquisition plan, a plan digest, an operator approval, "
    "payload transfer, a cache, a quarantine root, a verified root, a result root, "
    "runtime installation, conversion, quantization, empirical screening, execution, "
    "calibration, comparison, selection, or production use."
)
_FUTURE: tuple[tuple[str, str], ...] = (
    (
        "select-authoritative-template",
        "Select one authoritative template byte string using publisher-grounded evidence.",
    ),
    (
        "govern-template-priority",
        "Resolve or explicitly govern embedded-versus-standalone template priority.",
    ),
    (
        "prove-deterministic-rendering",
        "Prove deterministic synthetic rendering.",
    ),
    (
        "bind-or-avoid-strftime-now",
        "Bind a frozen clock if strftime_now remains reachable, or prove the "
        "authorized path does not reach it.",
    ),
    (
        "resolve-pad-token",
        "Resolve the pad-token ID and string disagreement.",
    ),
    (
        "no-payload-transfer-authority",
        "Create no payload-transfer authority.",
    ),
    (
        "mutable-main-nonauthoritative",
        "Preserve mutable main as nonauthoritative drift evidence only.",
    ),
)


def assemble_track12a_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    cited = _cited_records()
    inventory = cited["inventory"]
    template = cited["template"]
    graph = cited["graph"]
    runtime = cited["runtime"]
    delivery = cited["delivery"]
    resource = cited["resource"]
    proportion = cited["proportionality"]
    readiness = cited["readiness"]
    license_review = cited["license"]
    _require_analysis(inventory, template, graph, runtime, delivery, resource, readiness)
    _require_license(license_review)
    return {
        **base_fields(),
        "acquisitionPlanCreated": False,
        "analysisRecordsChanged": False,
        "analysisReviewStatus": readiness["reviewStatus"],
        "authorizedScope": _SCOPE,
        "cacheRootCreated": False,
        "candidateId": CANDIDATE_ID,
        "configurationEvidence": _configuration(resource, graph),
        "decidingGate": DECIDING_GATE,
        "deliveryDigest": delivery["identityDigest"],
        "deliveryEvidence": _delivery(delivery),
        "evidenceResolutionPlanCreated": False,
        "futureEvidenceResolution": _future(),
        "graphDigest": graph["identityDigest"],
        "historicalArtifactsChanged": False,
        "inventoryDigest": inventory["identityDigest"],
        "licenseDigest": license_review["identityDigest"],
        "licenseEvidence": _license(license_review),
        "memoryEvidence": _memory(resource),
        "modelPayloadDownloaded": False,
        "payloadTransferAuthorized": False,
        "proportionalityDigest": proportion["identityDigest"],
        "proportionalityEvidence": _proportionality(proportion),
        "quarantineRootCreated": False,
        "readinessDigest": readiness["identityDigest"],
        "readinessDisposition": DISPOSITION,
        "resourceDigest": resource["identityDigest"],
        "repositoryPublic": True,
        "requiredFiles": _required_files(inventory),
        "requiredLogicalBytes": resource["requiredLogicalBytes"],
        "resultRootCreated": False,
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": "accepted-by-principal-systems-architect",
        "runtimeDigest": runtime["identityDigest"],
        "runtimeEvidence": _runtime(runtime),
        "runtimePayloadDownloaded": False,
        "storageEvidence": _storage(resource),
        "templateDigest": template["identityDigest"],
        "templateEvidence": _template(template),
        "tokenizerEvidence": _tokenizer(template, graph),
        "track12ReviewChanged": False,
        "track12ReviewDigest": build_track12_implementation_review()["reviewDigest"],
        "verdict": VERDICT,
        "verifiedRootCreated": False,
    }


def build_track12a_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = assemble_track12a_review()
    require_track12a_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    try:
        reject_track12a(document)
    except ValueError as exc:
        raise MeasurementError("identity") from exc
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise MeasurementError("schema") from exc
    require_track12a_review(document)
    return document


def load_track12a_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12a_implementation_review_uncached, root)


def _load_track12a_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12a_implementation_review():
        raise MeasurementError("record-drift")
    return loaded


def require_track12a_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted fail-closed review and the cited sealed records."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12a_review():
        raise MeasurementError("review-drift")
    _require_authority(document)
    _require_cited(document)
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise MeasurementError("review-digest")


def _cited_records() -> dict[str, dict[str, Any]]:
    return {
        "delivery": load_zero_payload_delivery_review(),
        "graph": load_graph_metadata_review(),
        "inventory": load_pinned_artifact_inventory(),
        "license": load_pinned_license_review(),
        "proportionality": load_acquisition_proportionality(),
        "readiness": load_acquisition_planning_readiness(),
        "resource": load_acquisition_resource_budget(),
        "runtime": load_runtime_compatibility_review(),
        "template": load_tokenizer_template_review(),
    }


def _required_files(inventory: dict[str, Any]) -> list[dict[str, Any]]:
    by_path = {item["path"]: item for item in inventory["files"]}
    rows = []
    for path, classification, size, upstream in _REQUIRED_FILES:
        source = by_path[path]
        if source["publishedBytes"] != size or source["classification"] != classification:
            raise MeasurementError("inventory")
        if source["upstreamSha256"] != upstream or source["localSha256Required"] is not True:
            raise MeasurementError("digest")
        if source["includedInLogicalBytes"] is not True:
            raise MeasurementError("inventory")
        rows.append(
            {
                "classification": classification,
                "lfsSha256": upstream,
                "localSha256Required": True,
                "path": path,
                "publishedBytes": size,
            }
        )
    return rows


def _license(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "acceptableUsePolicy": document["acceptableUsePolicy"],
        "cardLicense": document["cardLicense"],
        "componentTermsDiffer": False,
        "gated": False,
        "licenseFilePresent": False,
        "licenseOutcome": "compatible",
        "noticeFilePresent": False,
        "noticePreservationRequired": True,
        "quantizationAdditionalTerms": "not-stated",
        "readmeLicense": document["readmeLicense"],
    }


def _template(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "canonicalTemplateByteStringSelected": False,
        "deterministicRenderingRequirement": "frozen-clock-or-publisher-grounded-path",
        "embeddedTemplateBytes": document["embeddedTemplateBytes"],
        "embeddedTemplateSha256": document["embeddedTemplateSha256"],
        "materialConflict": True,
        "observedDifference": "two-space-bytes",
        "protocolIdentityConflict": True,
        "semanticDifferenceDeclared": False,
        "standaloneTemplateBytes": document["standaloneTemplateBytes"],
        "standaloneTemplateSha256": document["standaloneTemplateSha256"],
        "strftimeNowOnDefaultPath": True,
        "templateBlocksPlanning": True,
        "templatesAgree": False,
    }


def _tokenizer(template: dict[str, Any], graph: dict[str, Any]) -> dict[str, Any]:
    return {
        "bosToken": template["bosToken"],
        "bosTokenId": template["bosTokenId"],
        "customKernelIdentified": False,
        "customOperatorIdentified": graph["customOperatorIdentified"],
        "eosToken": template["eosToken"],
        "eosTokenId": template["eosTokenId"],
        "maxPositionEmbeddings": template["maxPositionEmbeddings"],
        "modelMaxLength": template["modelMaxLength"],
        "padConfigToken": template["padConfigToken"],
        "padSourcesAgree": False,
        "padTokenId": template["padTokenId"],
        "padTokenizerToken": template["padTokenizerToken"],
        "pythonFileCount": template["pythonFileCount"],
        "responseTemplateEstablishesSchema": False,
        "responseTemplatePresent": True,
        "tokenizerClass": template["tokenizerClass"],
        "tokenizerPayloadDownloaded": False,
        "trustRemoteCodeRequired": False,
    }


def _configuration(resource: dict[str, Any], graph: dict[str, Any]) -> dict[str, Any]:
    names = [item["property"] for item in graph["properties"]]
    return {
        "codeExampleIsGraphEvidence": False,
        "derivedHeadDimension": resource["headDim"],
        "evidenceClass": "pinned-config-not-graph",
        "graphLoaded": False,
        "hiddenSize": resource["hiddenSize"],
        "kvHeads": resource["kvHeads"],
        "layers": resource["layers"],
        "otherPrecisionIsGraphAuthority": False,
        "queryHeads": resource["queryHeads"],
        "torchDtype": "bfloat16",
        "unresolvedCount": graph["unresolvedCount"],
        "unresolvedProperties": names,
        "useCache": False,
        "useExternalDataFormat": graph["useExternalDataFormat"],
        "vocabularySize": 128_256,
    }


def _runtime(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "executionProvider": document["executionProvider"],
        "graphInspectionRequiredBeforePromotion": True,
        "loadProofRequired": True,
        "newRuntimeRequired": False,
        "noRunLoadProofRequiredBeforePromotion": True,
        "pinnedRuntimeVersionVerified": False,
        "runtimeClass": document["runtimeClass"],
        "runtimeName": document["runtimeName"],
        "runtimeVersionTag": document["runtimeVersionTag"],
    }


def _delivery(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "acceptRanges": "bytes",
        "contentLengthsMatchPublished": True,
        "deliveryHost": document["deliveryHost"],
        "deliveryStatus": 200,
        "initialHost": document["initialHost"],
        "initialStatus": 302,
        "linkedEtagMatchesLfsSha256": True,
        "payloadBytesSaved": 0,
        "redirectCount": document["redirectCount"],
        "regionalHostResidual": True,
        "scheme": document["scheme"],
        "signedQueryStored": False,
        "tokenizerPayloadDownloaded": False,
    }


def _storage(resource: dict[str, Any]) -> dict[str, Any]:
    logical = int(resource["requiredLogicalBytes"])
    return {
        "artifactCeilingBytes": ARTIFACT_CAP,
        "artifactHeadroomBytes": ARTIFACT_CAP - logical,
        "copyFallbackProhibited": True,
        "copyPeakBytes": resource["copyPeakBytes"],
        "currentFreeSpaceObserved": False,
        "freeSpaceFloorBytes": resource["freeSpaceFloorBytes"],
        "historicalArtifactsChanged": False,
        "metadataAndSealBytes": resource["metadataAndSealBytes"],
        "promotedRuntimePlusArchiveBytes": resource["retainedRuntimeBytes"],
        "quarantinePeakBytes": resource["quarantinePeakBytes"],
        "renameTransitionPeakBytes": resource["renameTransitionPeakBytes"],
        "requiredLogicalBytes": logical,
        "retainedCandidateBytes": resource["retainedCandidateBytes"],
        "transferTemporaryBytes": resource["transferTemporaryBytes"],
        "transferTemporaryStatus": resource["transferTemporaryStatus"],
        "verifiedSteadyStateBytes": resource["verifiedSteadyStateBytes"],
    }


def _memory(resource: dict[str, Any]) -> dict[str, Any]:
    short, long = resource["contexts"]
    return {
        "context4096Classification": short["classification"],
        "context4096KvFloat16Bytes": short["kvBytesAtFloat16"],
        "context4096KvFloat32Bytes": short["kvBytesAtFloat32"],
        "context8192Classification": long["classification"],
        "context8192KvFloat16Bytes": long["kvBytesAtFloat16"],
        "context8192KvFloat32Bytes": long["kvBytesAtFloat32"],
        "kvDtype": short["kvDtype"],
        "laterLoadAndMemoryProofRequired": True,
        "parameterCount": resource["parameterCount"],
        "q4FileSizeTreatedAsResidentWeight": False,
    }


def _proportionality(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "acquisitionPlanningAuthorized": False,
        "empiricalScreenValue": document["empiricalScreenValue"],
        "graphUncertainty": document["graphUncertainty"],
        "manifestCompleteness": document["manifestCompleteness"],
        "memoryRisk": document["memoryRisk"],
        "proportionalityOutcome": document["proportionalityOutcome"],
        "runtimeRisk": document["runtimeRisk"],
        "storageRisk": document["storageRisk"],
    }


def _future() -> dict[str, Any]:
    return {
        "acquisitionPlanCreated": False,
        "mutableMainAuthoritative": False,
        "payloadTransferAuthorized": False,
        "prerequisites": [
            {
                "prerequisiteId": item_id,
                "satisfied": False,
                "sequence": index,
                "statement": statement,
            }
            for index, (item_id, statement) in enumerate(_FUTURE, start=1)
        ],
    }


def _require_analysis(
    inventory: dict[str, Any],
    template: dict[str, Any],
    graph: dict[str, Any],
    runtime: dict[str, Any],
    delivery: dict[str, Any],
    resource: dict[str, Any],
    readiness: dict[str, Any],
) -> None:
    if inventory["requiredLogicalBytes"] != 2_854_440_223:
        raise MeasurementError("inventory")
    if inventory["revision"] != REVISION or inventory["repository"] != REPOSITORY:
        raise MeasurementError("identity")
    if template["embeddedTemplateBytes"] != 5_573 or template["standaloneTemplateBytes"] != 5_575:
        raise MeasurementError("template")
    if template["embeddedTemplateSha256"] != _EMBEDDED_SHA:
        raise MeasurementError("template")
    if template["standaloneTemplateSha256"] != _STANDALONE_SHA:
        raise MeasurementError("template")
    if template["templatesAgree"] is not False or template["materialConflict"] is not True:
        raise MeasurementError("template")
    if template["templateBlocksPlanning"] is not True:
        raise MeasurementError("template")
    if template["strftimeNowOnDefaultPath"] is not True:
        raise MeasurementError("template")
    if template["eosTokenId"] != 128_012 or template["bosTokenId"] != 128_000:
        raise MeasurementError("tokenizer")
    if template["padTokenId"] != 128_004 or template["padSourcesAgree"] is not False:
        raise MeasurementError("tokenizer")
    if template["trustRemoteCodeRequired"] is not False or template["pythonFileCount"] != 0:
        raise MeasurementError("remote-code")
    if graph["graphLoaded"] is not False or graph["unresolvedCount"] != 22:
        raise MeasurementError("graph")
    if graph["codeExampleIsGraphEvidence"] is not False:
        raise MeasurementError("graph")
    names = {item["property"] for item in graph["properties"]}
    if not set(_UNRESOLVED_REQUIRED).issubset(names):
        raise MeasurementError("graph")
    if runtime["runtimeClass"] != RUNTIME_CLASS:
        raise MeasurementError("runtime")
    if runtime["pinnedRuntimeVersionVerified"] is not False:
        raise MeasurementError("runtime")
    if runtime["loadProofRequired"] is not True or runtime["newRuntimeRequired"] is not False:
        raise MeasurementError("runtime")
    if delivery["payloadBytesSaved"] != 0 or delivery["signedQueryStored"] is not False:
        raise MeasurementError("delivery")
    if delivery["redirectCount"] != 1 or delivery["regionalHostResidual"] is not True:
        raise MeasurementError("delivery")
    for hop in delivery["hops"]:
        if hop["initialStatus"] != 302 or hop["deliveryStatus"] != 200:
            raise MeasurementError("delivery")
        if hop["acceptRanges"] != "bytes" or hop["linkedEtagIsSha256"] is not True:
            raise MeasurementError("delivery")
        if hop["bodyBytesSaved"] != 0 or hop["contentLengthMatchesPublished"] is not True:
            raise MeasurementError("delivery")
    if resource["requiredLogicalBytes"] != 2_854_440_223:
        raise MeasurementError("storage")
    if resource["metadataAndSealBytes"] != 1_216_512 or resource["transferTemporaryBytes"] != 0:
        raise MeasurementError("storage")
    if resource["quarantinePeakBytes"] != 2_855_656_735:
        raise MeasurementError("storage")
    if resource["verifiedSteadyStateBytes"] != 2_855_591_199:
        raise MeasurementError("storage")
    if resource["renameTransitionPeakBytes"] != 7_614_409_548:
        raise MeasurementError("storage")
    if resource["copyPeakBytes"] != 10_468_849_771:
        raise MeasurementError("storage")
    if resource["copyFallbackProhibited"] is not True:
        raise MeasurementError("storage")
    if resource["currentFreeSpaceObserved"] is not False:
        raise MeasurementError("storage")
    if resource["retainedCandidateBytes"] != 4_717_588_977:
        raise MeasurementError("retention")
    if resource["retainedRuntimeBytes"] != 41_098_300:
        raise MeasurementError("retention")
    short, long = resource["contexts"]
    if short["classification"] != "insufficient-evidence":
        raise MeasurementError("memory")
    if long["classification"] != "insufficient-evidence" or short["kvDtype"] != "unresolved":
        raise MeasurementError("memory")
    if short["kvBytesAtFloat16"] != kv_cache_bytes(36, 4, 128, 4096, 2):
        raise MeasurementError("memory")
    if short["kvBytesAtFloat32"] != 603_979_776 or long["kvBytesAtFloat16"] != 603_979_776:
        raise MeasurementError("memory")
    if long["kvBytesAtFloat32"] != 1_207_959_552 or resource["parameterCount"] is not None:
        raise MeasurementError("memory")
    if readiness["disposition"] != DISPOSITION or readiness["decidingGate"] != DECIDING_GATE:
        raise MeasurementError("readiness")
    if readiness["acquisitionPlanCreated"] is not False or readiness["planDigest"] != "not-issued":
        raise MeasurementError("readiness")
    if ARTIFACT_CAP - 2_854_440_223 != 5_735_494_369:
        raise MeasurementError("storage")


def _require_license(document: dict[str, Any]) -> None:
    if document["licenseOutcome"] != "compatible" or document["gated"] is not False:
        raise MeasurementError("license")
    if document["licenseFilePresent"] is not False or document["noticeFilePresent"] is not False:
        raise MeasurementError("license")
    if document["noticePreservationRequired"] is not True:
        raise MeasurementError("license")
    if document["cardLicense"] != "apache-2.0" or document["readmeLicense"] != "apache-2.0":
        raise MeasurementError("license")
    if document["privateRepository"] is not False or document["componentTermsDiffer"] is not False:
        raise MeasurementError("license")
    if document["quantizationAdditionalTerms"] != "not-stated":
        raise MeasurementError("license")
    if document["acceptableUsePolicy"] != "not-stated":
        raise MeasurementError("license")


def _require_authority(document: dict[str, Any]) -> None:
    if document["verdict"] != VERDICT or document["reviewDate"] != REVIEW_DATE:
        raise MeasurementError("authority")
    if document["reviewAuthority"] != REVIEW_AUTHORITY:
        raise MeasurementError("authority")
    if document["reviewStatus"] != "accepted-by-principal-systems-architect":
        raise MeasurementError("authority")
    if document["readinessDisposition"] != DISPOSITION or document["decidingGate"] != DECIDING_GATE:
        raise MeasurementError("authority")
    if document["repository"] != REPOSITORY or document["revision"] != REVISION:
        raise MeasurementError("identity")
    if document["precision"] != PRECISION or document["artifactFormat"] != "onnx":
        raise MeasurementError("identity")
    if document["graphPath"] != GRAPH_PATH or document["externalDataPath"] != EXTERNAL_DATA_PATH:
        raise MeasurementError("identity")
    if document["acquisitionAuthorized"] is not False:
        raise MeasurementError("authority")
    if document["empiricalScreenPassed"] is not False:
        raise MeasurementError("authority")
    if document["pinnedRuntimeVersionVerified"] is not False:
        raise MeasurementError("authority")
    if document["weightedScore"] is not None:
        raise MeasurementError("authority")
    if document["selectionOutcome"] != "no-selection" or document["selected"] is not False:
        raise MeasurementError("authority")
    if document["calibrationStatus"] != "not-approved" or document["comparisonWinner"] is not None:
        raise MeasurementError("authority")
    if document["productionReady"] is not False or document["planDigest"] != "not-issued":
        raise MeasurementError("authority")
    if document["operatorApproval"] != "not-issued":
        raise MeasurementError("authority")
    if document["acquisitionPlanCreated"] is not False:
        raise MeasurementError("authority")
    if document["payloadTransferAuthorized"] is not False:
        raise MeasurementError("authority")
    if document["evidenceResolutionPlanCreated"] is not False:
        raise MeasurementError("authority")
    for field in (
        "cacheRootCreated",
        "graphLoaded",
        "historicalArtifactsChanged",
        "modelPayloadDownloaded",
        "modelSessionCreated",
        "quarantineRootCreated",
        "repositoryCloned",
        "resultRootCreated",
        "runInvoked",
        "runtimePayloadDownloaded",
        "tokenizerPayloadDownloaded",
        "verifiedRootCreated",
    ):
        if document[field] is not False:
            raise MeasurementError("authority")
    if document["templateEvidence"]["semanticDifferenceDeclared"] is not False:
        raise MeasurementError("template")
    if document["templateEvidence"]["protocolIdentityConflict"] is not True:
        raise MeasurementError("template")
    if document["templateEvidence"]["canonicalTemplateByteStringSelected"] is not False:
        raise MeasurementError("template")
    future = document["futureEvidenceResolution"]["prerequisites"]
    if any(item["satisfied"] is not False for item in future):
        raise MeasurementError("authority")
    if document["futureEvidenceResolution"]["payloadTransferAuthorized"] is not False:
        raise MeasurementError("authority")
    if document["futureEvidenceResolution"]["mutableMainAuthoritative"] is not False:
        raise MeasurementError("authority")


def _require_cited(document: dict[str, Any]) -> None:
    cited = _cited_records()
    pairs = (
        ("deliveryDigest", "delivery"),
        ("graphDigest", "graph"),
        ("inventoryDigest", "inventory"),
        ("licenseDigest", "license"),
        ("proportionalityDigest", "proportionality"),
        ("readinessDigest", "readiness"),
        ("resourceDigest", "resource"),
        ("runtimeDigest", "runtime"),
        ("templateDigest", "template"),
    )
    for field, key in pairs:
        loaded = cited[key]
        digest = loaded["identityDigest"]
        unsigned = {
            item_key: value for item_key, value in loaded.items() if item_key != "identityDigest"
        }
        if document[field] != digest or body_digest(loaded) != digest:
            raise MeasurementError("cited-drift")
        if sha256_text(canonical_dumps(unsigned)) != digest:
            raise MeasurementError("cited-drift")
    track12 = build_track12_implementation_review()
    if document["track12ReviewDigest"] != track12["reviewDigest"]:
        raise MeasurementError("historical-authority")
    if document["track12ReviewDigest"] != review_digest(track12):
        raise MeasurementError("historical-authority")
    if document["track12ReviewChanged"] is not False:
        raise MeasurementError("historical-authority")
    if document["analysisRecordsChanged"] is not False:
        raise MeasurementError("historical-authority")
    if cited["readiness"]["reviewStatus"] != "pending-principal-architect-review":
        raise MeasurementError("historical-authority")
