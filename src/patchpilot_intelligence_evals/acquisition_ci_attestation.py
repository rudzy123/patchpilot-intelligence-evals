"""Fail-closed executor SHA and required-check attestation.

The contract uses observed GitHub check-run names. A committed not-applied
governance record is not treated as enforcement. Live execution still requires
the merged Track 12P-1 SHA after that outcome exists.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, datetime, timedelta
from typing import Any

REPOSITORY = "rudzy123/patchpilot-intelligence-evals"
RULESET_ID = 26864084
RULESET_NAME = "Require validation"
GITHUB_ACTIONS_APP = "github-actions"
CODEQL_APP = "github-advanced-security"
MAX_AGE = timedelta(hours=24)
OBSERVED_REQUIRED: tuple[dict[str, Any], ...] = (
    {"app": GITHUB_ACTIONS_APP, "context": "Quality", "events": ("pull_request", "push")},
    {"app": GITHUB_ACTIONS_APP, "context": "Tests", "events": ("pull_request", "push")},
    {
        "app": GITHUB_ACTIONS_APP,
        "context": "Repository Contracts",
        "events": ("pull_request", "push"),
    },
    {"app": GITHUB_ACTIONS_APP, "context": "Analyze", "events": ("pull_request", "push")},
    {
        "app": GITHUB_ACTIONS_APP,
        "context": "Dependency Review",
        "events": ("pull_request",),
    },
    {"app": CODEQL_APP, "context": "CodeQL", "events": ("pull_request", "push")},
)
_DIGEST = frozenset("0123456789abcdef")


class AttestationError(ValueError):
    """SHA or check attestation failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def required_contexts(event: str) -> tuple[str, ...]:
    """Return the observed required contexts for one GitHub event."""
    if event not in {"pull_request", "push"}:
        raise AttestationError("event")
    return tuple(row["context"] for row in OBSERVED_REQUIRED if event in row["events"])


def attest_executor_sha(
    observation: Mapping[str, Any],
    *,
    expected_sha: str,
    event: str,
    now: str,
) -> dict[str, Any]:
    """Attest one exact SHA. Missing, pending, or mismatched evidence fails."""
    if not _sha(expected_sha):
        raise AttestationError("sha")
    if observation.get("repository") != REPOSITORY:
        raise AttestationError("repository")
    if observation.get("commitSha") != expected_sha:
        raise AttestationError("sha-mismatch")
    if observation.get("branch") not in {"main", "HEAD"}:
        raise AttestationError("branch")
    _require_fresh(str(observation.get("observedAt", "")), now)
    _require_ruleset(observation.get("ruleset"), event)
    _require_checks(observation.get("checkRuns"), expected_sha, event)
    return {
        "attested": True,
        "commitSha": expected_sha,
        "event": event,
        "requiredContexts": list(required_contexts(event)),
        "rulesetId": RULESET_ID,
    }


def policy_document() -> dict[str, Any]:
    """Return the attestation contract. Live 12P-1 SHA stays post-merge."""
    return {
        "committedGovernanceRulesetStatus": "not-applied",
        "committedIntendedContextsAreSlashForm": True,
        "futureLiveSha": "merged-track-12p1-outcome",
        "githubAuthorityIndependentlyRead": True,
        "observedRequiredChecks": [
            {"app": row["app"], "context": row["context"], "events": list(row["events"])}
            for row in OBSERVED_REQUIRED
        ],
        "postMergeReadBackRequired": True,
        "repository": REPOSITORY,
        "rulesetId": RULESET_ID,
        "rulesetName": RULESET_NAME,
        "status": "pending-post-merge",
        "track12p0MergeShaInspected": True,
    }


def _require_ruleset(ruleset: object, event: str) -> None:
    if event not in {"pull_request", "push"}:
        raise AttestationError("event")
    if not isinstance(ruleset, Mapping):
        raise AttestationError("ruleset")
    if ruleset.get("id") != RULESET_ID or ruleset.get("enforcement") != "active":
        raise AttestationError("ruleset-mismatch")
    if ruleset.get("bypassActors") != []:
        raise AttestationError("ruleset-mismatch")
    contexts = ruleset.get("requiredContexts")
    if not isinstance(contexts, list):
        raise AttestationError("ruleset-mismatch")
    expected = [row["context"] for row in OBSERVED_REQUIRED]
    if contexts != expected:
        raise AttestationError("ruleset-mismatch")
    apps = ruleset.get("sourceApps")
    if not isinstance(apps, Mapping):
        raise AttestationError("ruleset-mismatch")
    for row in OBSERVED_REQUIRED:
        if apps.get(row["context"]) != row["app"]:
            raise AttestationError("source-app")


def _require_checks(runs: object, sha: str, event: str) -> None:
    if not isinstance(runs, Sequence) or isinstance(runs, (str, bytes)):
        raise AttestationError("checks")
    indexed: dict[str, Mapping[str, Any]] = {}
    for item in runs:
        if not isinstance(item, Mapping):
            raise AttestationError("checks")
        name = item.get("name")
        if not isinstance(name, str) or name in indexed:
            raise AttestationError("checks")
        indexed[name] = item
    apps = {row["context"]: row["app"] for row in OBSERVED_REQUIRED}
    for context in required_contexts(event):
        run = indexed.get(context)
        if run is None:
            raise AttestationError("missing-check")
        if run.get("headSha") != sha:
            raise AttestationError("sha-mismatch")
        if run.get("app") != apps[context]:
            raise AttestationError("source-app")
        status = run.get("status")
        conclusion = run.get("conclusion")
        if status != "completed":
            raise AttestationError("pending-check")
        if conclusion == "skipped":
            raise AttestationError("skipped-check")
        if conclusion != "success":
            raise AttestationError("failing-check")


def _require_fresh(observed_at: str, now: str) -> None:
    observed = _parse_time(observed_at)
    current = _parse_time(now)
    if current < observed or current - observed > MAX_AGE:
        raise AttestationError("stale-read-back")


def _parse_time(value: str) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise AttestationError("timestamp")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise AttestationError("timestamp") from exc
    return parsed.astimezone(UTC)


def _sha(value: str) -> bool:
    return isinstance(value, str) and len(value) == 40 and set(value) <= _DIGEST
