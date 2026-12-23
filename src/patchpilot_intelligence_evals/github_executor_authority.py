"""Track 12P-2 GitHub executor SHA and required-check read-back.

The sealed observation records the merged Track 12P-1 SHA, live ruleset, and
event-specific checks. Future live execution still requires a later merged
executor SHA. This module does not change GitHub settings.
"""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.acquisition_ci_attestation import (
    CODEQL_APP,
    GITHUB_ACTIONS_APP,
    RULESET_ID,
    RULESET_NAME,
    required_contexts,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text

POLICY_VERSION = "github-executor-authority-1.0.0"
REPOSITORY = "rudzy123/patchpilot-intelligence-evals"
MERGED_TRACK12P1_SHA = "d8511e3ce9a1daffb5e8badb122693bb3f500a3c"
TRACK12P1_PR_HEAD_SHA = "d307b4bb03e839fe1d8251267fbf668f7def1d96"
TRACK12P1_IMPLEMENTATION_SHA = "a89a16ff56b207964e84aa74d4cae6e1d7ec6789"
TRACK12P1_PR_NUMBER = 39
OBSERVED_AT = "2026-12-22T10:49:23Z"
FUTURE_LIVE_SHA = "subsequent-acquisition-session-merged-executor"
PR_HEAD_CHECKS: tuple[dict[str, Any], ...] = (
    {
        "app": CODEQL_APP,
        "checkRunId": 156775924475,
        "conclusion": "success",
        "context": "CodeQL",
        "htmlUrl": "https://github.com/rudzy123/patchpilot-intelligence-evals/runs/156775924475",
    },
    {
        "app": GITHUB_ACTIONS_APP,
        "checkRunId": 156775556491,
        "conclusion": "success",
        "context": "Repository Contracts",
        "htmlUrl": (
            "https://github.com/rudzy123/patchpilot-intelligence-evals/"
            "actions/runs/50801180398/job/156775556491"
        ),
    },
    {
        "app": GITHUB_ACTIONS_APP,
        "checkRunId": 156775556242,
        "conclusion": "success",
        "context": "Tests",
        "htmlUrl": (
            "https://github.com/rudzy123/patchpilot-intelligence-evals/"
            "actions/runs/50801180398/job/156775556242"
        ),
    },
    {
        "app": GITHUB_ACTIONS_APP,
        "checkRunId": 156775555744,
        "conclusion": "success",
        "context": "Quality",
        "htmlUrl": (
            "https://github.com/rudzy123/patchpilot-intelligence-evals/"
            "actions/runs/50801180398/job/156775555744"
        ),
    },
    {
        "app": GITHUB_ACTIONS_APP,
        "checkRunId": 156775407283,
        "conclusion": "success",
        "context": "Analyze",
        "htmlUrl": (
            "https://github.com/rudzy123/patchpilot-intelligence-evals/"
            "actions/runs/50801180474/job/156775407283"
        ),
    },
    {
        "app": GITHUB_ACTIONS_APP,
        "checkRunId": 156775406036,
        "conclusion": "success",
        "context": "Dependency Review",
        "htmlUrl": (
            "https://github.com/rudzy123/patchpilot-intelligence-evals/"
            "actions/runs/50801180453/job/156775406036"
        ),
    },
)
MERGE_CHECKS: tuple[dict[str, Any], ...] = (
    {
        "app": GITHUB_ACTIONS_APP,
        "checkRunId": 157207362389,
        "conclusion": "success",
        "context": "Quality",
        "htmlUrl": (
            "https://github.com/rudzy123/patchpilot-intelligence-evals/"
            "actions/runs/50926353394/job/157207362389"
        ),
    },
    {
        "app": GITHUB_ACTIONS_APP,
        "checkRunId": 157207362171,
        "conclusion": "success",
        "context": "Tests",
        "htmlUrl": (
            "https://github.com/rudzy123/patchpilot-intelligence-evals/"
            "actions/runs/50926353394/job/157207362171"
        ),
    },
    {
        "app": GITHUB_ACTIONS_APP,
        "checkRunId": 157207361762,
        "conclusion": "success",
        "context": "Repository Contracts",
        "htmlUrl": (
            "https://github.com/rudzy123/patchpilot-intelligence-evals/"
            "actions/runs/50926353394/job/157207361762"
        ),
    },
    {
        "app": GITHUB_ACTIONS_APP,
        "checkRunId": 157207361636,
        "conclusion": "success",
        "context": "Analyze",
        "htmlUrl": (
            "https://github.com/rudzy123/patchpilot-intelligence-evals/"
            "actions/runs/50926353450/job/157207361636"
        ),
    },
)


def policy_document() -> dict[str, Any]:
    """Return the Gate B contract. Future live SHA stays pending."""
    return {
        "bypassActors": [],
        "classicBranchProtection": "absent",
        "codeqlRequiredOnPush": True,
        "committedGovernanceRulesetStatus": "not-applied",
        "dependencyReviewRequiredOnPullRequestOnly": True,
        "enforcement": "active",
        "futureExecutorShaAttestation": {
            "cleanCheckoutRequired": True,
            "eventSpecificRequiredChecks": True,
            "freshReadBackRequired": True,
            "missingCheckIsNotPass": True,
            "requiredSha": FUTURE_LIVE_SHA,
            "rulesetId": RULESET_ID,
            "thisHistoricalShaIsNotAutomaticLiveExecutor": True,
        },
        "futureLiveSha": FUTURE_LIVE_SHA,
        "githubSettingsModified": False,
        "mergeCommitChecks": [dict(row) for row in MERGE_CHECKS],
        "mergeCommitMissingRequiredContexts": ["CodeQL", "Dependency Review"],
        "mergeCommitSha": MERGED_TRACK12P1_SHA,
        "mergedTrack12p1ExecutorSha": MERGED_TRACK12P1_SHA,
        "observedAt": OBSERVED_AT,
        "observedRequiredChecks": [
            {"app": GITHUB_ACTIONS_APP, "context": "Quality", "events": ["pull_request", "push"]},
            {"app": GITHUB_ACTIONS_APP, "context": "Tests", "events": ["pull_request", "push"]},
            {
                "app": GITHUB_ACTIONS_APP,
                "context": "Repository Contracts",
                "events": ["pull_request", "push"],
            },
            {"app": GITHUB_ACTIONS_APP, "context": "Analyze", "events": ["pull_request", "push"]},
            {
                "app": GITHUB_ACTIONS_APP,
                "context": "Dependency Review",
                "events": ["pull_request"],
            },
            {"app": CODEQL_APP, "context": "CodeQL", "events": ["pull_request", "push"]},
        ],
        "policyVersion": POLICY_VERSION,
        "prHeadChecks": [dict(row) for row in PR_HEAD_CHECKS],
        "prHeadSha": TRACK12P1_PR_HEAD_SHA,
        "prNumber": TRACK12P1_PR_NUMBER,
        "pullRequestRequiredContexts": list(required_contexts("pull_request")),
        "pushRequiredContexts": list(required_contexts("push")),
        "repository": REPOSITORY,
        "rulesetId": RULESET_ID,
        "rulesetName": RULESET_NAME,
        "status": "pending-future-executor-sha",
        "strictRequiredStatusChecks": True,
        "track12p1ImplementationSha": TRACK12P1_IMPLEMENTATION_SHA,
        "uncommittedExecutorChangeOnMain": False,
    }


def policy_digest() -> str:
    """Digest the Gate B policy document."""
    return sha256_text(canonical_dumps(policy_document()))
