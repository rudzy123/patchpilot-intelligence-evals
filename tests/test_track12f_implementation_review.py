"""Track 12F implementation-review tests. The review does not transfer a payload."""

from __future__ import annotations

import json

from patchpilot_intelligence_evals.acquisition_preflight import inventory_digest
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import protocol_digest
from patchpilot_intelligence_evals.runtime_dependency_closure import closure_digest
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.smollm3_acquisition_plan import load_smollm3_acquisition_plan
from patchpilot_intelligence_evals.track12f_implementation_review import (
    CHECKPOINT_DIGEST,
    DISPOSITION_DIGEST,
    OLD_PLAN_DIGEST,
    PLAN_DIGEST,
    POLICY_DIGEST,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    ROUTE_EVIDENCE_DIGEST,
    RUNTIME_DIGEST,
    SCHEMA_NAME,
    VERDICT,
    build_track12f_implementation_review,
    load_track12f_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12f_review_cli import VALIDATION


def test_accepted_review_matches_the_sealed_builder() -> None:
    document = load_track12f_implementation_review()
    assert document == build_track12f_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert document["reviewDate"] == REVIEW_DATE
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == VERDICT
    assert document["sessionId"] == "intelligence-track-12f"
    assert document["disposition"] == "corrected-acquisition-plan-sealed-awaiting-operator-approval"
    assert document["planSchema"] == "corrected-acquisition-plan"
    assert document["planVersion"] == "1.0.0"
    assert document["planDigest"] == PLAN_DIGEST
    assert document["replacementPlanDigest"] == PLAN_DIGEST
    assert document["checkpointDigest"] == CHECKPOINT_DIGEST
    assert document["routeEvidenceDigest"] == ROUTE_EVIDENCE_DIGEST
    assert document["historicalIntegrityPolicyDigest"] == POLICY_DIGEST
    assert document["runtimeDurabilityDigest"] == RUNTIME_DIGEST
    assert document["oldPlanDispositionDigest"] == DISPOSITION_DIGEST
    assert document["operatorApproval"] == "not-issued"
    assert document["attemptId"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["candidateExecuted"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["payloadBodyBytesAccepted"] == 0
    assert document["payloadBytesTransferred"] == 0
    assert document["externalRootCreated"] is False
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["freshRuntimeAcquired"] is False
    assert document["routeObservationAuthorizesTransfer"] is False
    assert document["routeObservationMethod"] == "HEAD"
    assert document["arbitrarySubdomainSuffixMatching"] is False
    identity = document["candidateIdentity"]
    assert identity["repository"] == "HuggingFaceTB/SmolLM3-3B-ONNX"
    assert identity["revision"] == "583cadea149c60c0a737786f61ace5775e165d99"
    assert identity["precision"] == "q4"
    assert identity["format"] == "onnx"
    assert identity["inventoryFileCount"] == 8
    assert identity["logicalBytes"] == 2_854_440_223
    assert identity["inventoryDigest"] == inventory_digest()
    assert identity["protocolVersion"] == "patchpilot-rendering-protocol-1.0.0"
    assert identity["protocolDigest"] == protocol_digest()
    assert identity["responseGovernanceVersion"] == "response-contract-governance-1.0.0"
    old = document["oldPlan"]
    assert old["planDigest"] == OLD_PLAN_DIGEST
    assert old["status"] == "consumed"
    assert old["reusable"] is False
    assert old["historicalRecordModified"] is False
    assert old["historicalPlanFileStatus"] == "awaiting-operator-approval"
    assert old["remainsValidEvidence"] is True
    assert old["replacementRewritesHistoricalPlan"] is False
    assert old["cannotAuthorize"] == ["preflight", "attempt", "route", "transfer"]
    historical = load_smollm3_acquisition_plan()
    assert historical["planDigest"] == OLD_PLAN_DIGEST
    assert historical["planStatus"] == "awaiting-operator-approval"
    assert len(document["routeFiles"]) == 8
    assert sum(row["bodyBytesAccepted"] for row in document["routeFiles"]) == 0
    lfs = [row for row in document["routeFiles"] if row["routeClass"] == "lfs-payload"]
    git = [row for row in document["routeFiles"] if row["routeClass"] == "git-metadata"]
    assert [row["path"] for row in lfs] == [
        "onnx/model_q4.onnx",
        "onnx/model_q4.onnx_data",
        "tokenizer.json",
    ]
    assert [row["path"] for row in git] == [
        "tokenizer_config.json",
        "chat_template.jinja",
        "config.json",
        "special_tokens_map.json",
        "generation_config.json",
    ]
    assert all(row["statusSequence"] == [302, 200] for row in lfs)
    assert all(row["terminalHost"] == "us.aws.cdn.hf.co" for row in lfs)
    assert all(row["linkedIdentityRole"] == "linked-cdn-object-identity" for row in lfs)
    assert all(row["etagEqualsInventoryUpstreamSha256"] is False for row in lfs)
    assert all(row["terminalQueryShape"] == "signed-redacted" for row in lfs)
    assert all(row["statusSequence"] == [307, 200] for row in git)
    assert all(row["terminalHost"] == "huggingface.co" for row in git)
    assert all(row["linkedIdentityRole"] == "git-object-identity" for row in git)
    assert all(row["terminalQueryShape"] == "non-credential-etag-binding" for row in git)
    assert all(row["queryValueStored"] is False for row in document["routeFiles"])
    assert all(row["acceptRanges"] == "bytes" for row in document["routeFiles"])
    assert "?" not in canonical_dumps(document)
    classes = {item["name"]: item for item in document["routeClasses"]}
    assert classes["lfs-payload"]["suffixMatch"] is False
    assert classes["git-metadata"]["suffixMatch"] is False
    assert classes["lfs-payload"]["maxRedirects"] == 1
    assert classes["git-metadata"]["maxRedirects"] == 1
    assert classes["lfs-payload"]["pathPrefix"] == "xet-bridge-us"
    assert classes["lfs-payload"]["namespace"] == "686d355da82c4fc93d31c5d2"
    assert classes["git-metadata"]["pathPrefix"] == "api/resolve-cache/models"
    runtime = document["runtimeDurability"]
    assert runtime["decision"] == "fresh-digest-identical-runtime-required"
    assert runtime["requiredRuntime"] == "ONNX Runtime v1.31.1"
    assert runtime["historicalAttemptId"] == "rp-c2fe1c88f694fc1e"
    assert runtime["closureDigest"] == closure_digest()
    assert runtime["historicalPackageAndClosureMatch"] is True
    assert runtime["byteIdentityRemeasured"] is False
    assert runtime["historicalRuntimeReused"] is False
    assert runtime["acquiredInThisSession"] is False
    assert runtime["substituteAuthorized"] is False
    assert runtime["laterSessionAcquiresExactDigestIdenticalRuntime"] is True
    retention = document["retentionEvidence"]
    assert retention["tmpfilesRule"] == "q /var/tmp 1777 root root 30d"
    assert retention["perFileClassification"] == "unavailable"
    assert retention["blocksReplacementPlan"] is False
    assert retention["retainedArtifactTouched"] is False
    assert document["historicalIntegrity"]["historicalCandidateMounted"] is False
    assert document["historicalIntegrity"]["historicalRuntimeMounted"] is False
    assert document["historicalIntegrity"]["cleanupIncludesHistoricalRoots"] is False
    assert document["stateMachine"]["preApprovalTerminals"] == [
        "approval-withheld",
        "preflight-failed-before-approval",
        "retention-precondition-failed",
    ]
    assert document["stateMachine"]["postApproval"][0] == "approved"
    assert document["stateMachine"]["postApproval"][-1] == "promoted"
    assert document["stateMachine"]["historicalStateNamesReinterpreted"] is False
    assert document["parameterization"]["hostConstantsAbsentFromNewModules"] is True
    assert document["workflowGovernance"]["indexUpdated"] is False
    assert document["workflowGovernance"]["committedIndexStatus"] == "not-applied"
    assert document["workflowGovernance"]["rulesetId"] == 26864084
    assert document["workflowGovernance"]["observedContextsMatchIntendedSlashFormNames"] is False
    assert document["workflowGovernance"]["requiredChecksWeakened"] is False
    residual_ids = [item["residualId"] for item in document["acceptedResiduals"]]
    assert residual_ids == [
        "historical-source-constants",
        "workflow-index-not-rewritten",
        "per-file-retention-classification-unavailable",
        "lfs-etag-is-not-inventory-sha256",
        "git-query-value-not-persisted",
    ]
    changed = dict(document)
    changed["verdict"] = "CHANGED"
    assert review_digest(changed) != document["reviewDigest"]
    assert (
        sha256_text(canonical_dumps({k: v for k, v in document.items() if k != "reviewDigest"}))
        == (document["reviewDigest"])
    )
    assert VALIDATION == ("track12f-implementation-review-validation",)
    assert all("execute" not in name for name in VALIDATION)
    record = (repo_root() / "docs/execution-records/intelligence-track-12f.md").read_text(
        encoding="utf-8"
    )
    narrative = (repo_root() / "docs/provenance/track12f-implementation-review.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] in record
    assert document["reviewDigest"] in narrative
    assert "accepted-by-principal-systems-architect" in record
    assert "accepted-by-principal-systems-architect" in narrative
    assert VERDICT in record
    assert VERDICT in narrative
    assert "review_digest" in narrative
    assert json.loads(canonical_dumps(document))["verdict"] == VERDICT
