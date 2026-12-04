"""Track 12A implementation-review tests. The review does not call Run."""

from __future__ import annotations

from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.track12a_implementation_review import (
    DECIDING_GATE,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    VERDICT,
    build_track12a_implementation_review,
    load_track12a_implementation_review,
)
from patchpilot_intelligence_evals.track12a_review_cli import VALIDATION


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12a_implementation_review()
    assert document == build_track12a_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert document["reviewDate"] == REVIEW_DATE
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == VERDICT
    assert document["readinessDisposition"] == "further-official-evidence-required"
    assert document["decidingGate"] == DECIDING_GATE
    assert document["repository"] == "HuggingFaceTB/SmolLM3-3B-ONNX"
    assert document["revision"] == "583cadea149c60c0a737786f61ace5775e165d99"
    assert document["precision"] == "q4"
    assert document["artifactFormat"] == "onnx"
    assert document["graphPath"] == "onnx/model_q4.onnx"
    assert document["externalDataPath"] == "onnx/model_q4.onnx_data"
    assert document["acquisitionAuthorized"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["pinnedRuntimeVersionVerified"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["acquisitionPlanCreated"] is False
    assert document["evidenceResolutionPlanCreated"] is False
    assert document["payloadTransferAuthorized"] is False
    assert document["analysisRecordsChanged"] is False
    assert document["track12ReviewChanged"] is False
    assert "track12a-implementation-review-validation" in VALIDATION
    assert all("execute" not in name for name in VALIDATION)


def test_inventory_template_and_runtime_stay_fail_closed() -> None:
    document = load_track12a_implementation_review()
    files = {item["path"]: item for item in document["requiredFiles"]}
    assert files["onnx/model_q4.onnx"]["publishedBytes"] == 300_023
    assert files["onnx/model_q4.onnx"]["lfsSha256"].startswith("bbb931d4")
    assert files["onnx/model_q4.onnx_data"]["publishedBytes"] == 2_842_501_120
    assert files["tokenizer.json"]["publishedBytes"] == 11_574_059
    assert all(item["localSha256Required"] is True for item in files.values())
    assert document["requiredLogicalBytes"] == 2_854_440_223
    template = document["templateEvidence"]
    assert template["embeddedTemplateBytes"] == 5_573
    assert template["standaloneTemplateBytes"] == 5_575
    assert template["templatesAgree"] is False
    assert template["materialConflict"] is True
    assert template["templateBlocksPlanning"] is True
    assert template["semanticDifferenceDeclared"] is False
    assert template["protocolIdentityConflict"] is True
    assert template["canonicalTemplateByteStringSelected"] is False
    assert template["strftimeNowOnDefaultPath"] is True
    assert template["observedDifference"] == "two-space-bytes"
    tokenizer = document["tokenizerEvidence"]
    assert tokenizer["tokenizerClass"] == "PreTrainedTokenizerFast"
    assert tokenizer["tokenizerPayloadDownloaded"] is False
    assert tokenizer["eosTokenId"] == 128_012
    assert tokenizer["eosToken"] == "<|im_end|>"
    assert tokenizer["bosToken"] is None
    assert tokenizer["padSourcesAgree"] is False
    assert tokenizer["responseTemplateEstablishesSchema"] is False
    assert tokenizer["pythonFileCount"] == 0
    assert tokenizer["customKernelIdentified"] is False
    assert tokenizer["customOperatorIdentified"] is False
    graph = document["configurationEvidence"]
    assert graph["graphLoaded"] is False
    assert graph["unresolvedCount"] == 22
    assert graph["otherPrecisionIsGraphAuthority"] is False
    assert graph["codeExampleIsGraphEvidence"] is False
    assert graph["vocabularySize"] == 128_256
    assert graph["torchDtype"] == "bfloat16"
    assert graph["useCache"] is False
    runtime = document["runtimeEvidence"]
    assert runtime["runtimeClass"] == "plausible-requires-load-proof"
    assert runtime["runtimeName"] == "ONNX Runtime"
    assert runtime["runtimeVersionTag"] == "v1.31.1"
    assert runtime["executionProvider"] == "CPUExecutionProvider"
    assert runtime["loadProofRequired"] is True
    assert runtime["newRuntimeRequired"] is False
    assert runtime["noRunLoadProofRequiredBeforePromotion"] is True


def test_delivery_storage_memory_and_later_session() -> None:
    document = load_track12a_implementation_review()
    delivery = document["deliveryEvidence"]
    assert delivery["initialHost"] == "huggingface.co"
    assert delivery["deliveryHost"] == "us.aws.cdn.hf.co"
    assert delivery["scheme"] == "https"
    assert delivery["redirectCount"] == 1
    assert delivery["payloadBytesSaved"] == 0
    assert delivery["signedQueryStored"] is False
    assert delivery["regionalHostResidual"] is True
    storage = document["storageEvidence"]
    assert storage["artifactCeilingBytes"] == ARTIFACT_CAP
    assert storage["artifactHeadroomBytes"] == 5_735_494_369
    assert storage["metadataAndSealBytes"] == 1_216_512
    assert storage["transferTemporaryBytes"] == 0
    assert storage["quarantinePeakBytes"] == 2_855_656_735
    assert storage["verifiedSteadyStateBytes"] == 2_855_591_199
    assert storage["renameTransitionPeakBytes"] == 7_614_409_548
    assert storage["freeSpaceFloorBytes"] == storage["renameTransitionPeakBytes"]
    assert storage["copyPeakBytes"] == 10_468_849_771
    assert storage["copyFallbackProhibited"] is True
    assert storage["currentFreeSpaceObserved"] is False
    assert storage["retainedCandidateBytes"] == 4_717_588_977
    assert storage["promotedRuntimePlusArchiveBytes"] == 41_098_300
    assert storage["historicalArtifactsChanged"] is False
    memory = document["memoryEvidence"]
    assert memory["context4096Classification"] == "insufficient-evidence"
    assert memory["context4096KvFloat16Bytes"] == 301_989_888
    assert memory["context4096KvFloat32Bytes"] == 603_979_776
    assert memory["context8192Classification"] == "insufficient-evidence"
    assert memory["context8192KvFloat16Bytes"] == 603_979_776
    assert memory["context8192KvFloat32Bytes"] == 1_207_959_552
    assert memory["parameterCount"] is None
    assert memory["kvDtype"] == "unresolved"
    assert memory["q4FileSizeTreatedAsResidentWeight"] is False
    proportion = document["proportionalityEvidence"]
    assert proportion["proportionalityOutcome"] == "withheld-pending-template-resolution"
    assert proportion["acquisitionPlanningAuthorized"] is False
    assert proportion["empiricalScreenValue"] == "required-not-passed"
    future = document["futureEvidenceResolution"]
    assert future["payloadTransferAuthorized"] is False
    assert future["acquisitionPlanCreated"] is False
    assert future["mutableMainAuthoritative"] is False
    assert len(future["prerequisites"]) == 7
    assert all(item["satisfied"] is False for item in future["prerequisites"])
    license_evidence = document["licenseEvidence"]
    assert license_evidence["licenseOutcome"] == "compatible"
    assert license_evidence["licenseFilePresent"] is False
    assert license_evidence["noticeFilePresent"] is False
    assert license_evidence["noticePreservationRequired"] is True
    assert document["repositoryPublic"] is True
