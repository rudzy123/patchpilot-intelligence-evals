"""Executor code-identity and required-CI gate.

Dirty or uncommitted executor code is rejected. Required CI must be
verifiable on the exact execution SHA. A committed not-applied ruleset
record is not treated as observed enforcement.
"""

from __future__ import annotations

import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Protocol

REQUIRED_CHECKS: tuple[str, ...] = (
    "Validation / Quality",
    "Validation / Tests",
    "Validation / Repository Contracts",
    "CodeQL / Analyze",
    "Dependency Review / Dependency Review",
)
EXECUTOR_PATHS: tuple[str, ...] = (
    "src/patchpilot_intelligence_evals/acquisition_executor.py",
    "src/patchpilot_intelligence_evals/acquisition_attempt_journal.py",
    "src/patchpilot_intelligence_evals/acquisition_candidate_descriptor.py",
    "src/patchpilot_intelligence_evals/acquisition_code_identity.py",
    "src/patchpilot_intelligence_evals/acquisition_durable_root.py",
    "src/patchpilot_intelligence_evals/acquisition_graph_policy.py",
)


class IdentityError(ValueError):
    """Code identity failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class IdentityProbe(Protocol):
    """Return the observed executor identity."""

    def probe(self) -> Mapping[str, Any]: ...


def require_code_identity(probe: IdentityProbe) -> dict[str, Any]:
    """Reject a dirty tree, an unbound SHA, or unverified required checks."""
    observed = dict(probe.probe())
    sha = observed.get("commitSha")
    if not isinstance(sha, str) or len(sha) != 40:
        raise IdentityError("unverified-commit")
    if observed.get("dirty") is not False:
        raise IdentityError("dirty-executor")
    if observed.get("uncommittedExecutor") is not False:
        raise IdentityError("dirty-executor")
    checks = observed.get("requiredChecks")
    if not isinstance(checks, Mapping):
        raise IdentityError("unverified-ci")
    for name in REQUIRED_CHECKS:
        if checks.get(name) != "success":
            raise IdentityError("unverified-ci")
    if observed.get("checkCommitSha") != sha:
        raise IdentityError("unverified-ci")
    if observed.get("rulesetObserved") is True:
        raise IdentityError("unverified-ci")
    return {
        "checkCommitSha": sha,
        "commitSha": sha,
        "dirty": False,
        "requiredChecks": {name: "success" for name in REQUIRED_CHECKS},
        "rulesetObserved": False,
        "uncommittedExecutor": False,
    }


def git_identity(repository: Path) -> dict[str, Any]:
    """Read local git identity. This probe does not query GitHub."""
    sha = _git(repository, ["rev-parse", "HEAD"]).strip()
    status = _git(repository, ["status", "--porcelain"])
    dirty = bool(status.strip())
    uncommitted = False
    for relative in EXECUTOR_PATHS:
        tracked = _git(repository, ["ls-files", "--", relative]).strip()
        if tracked != relative:
            uncommitted = True
            break
        changed = _git(repository, ["diff", "--name-only", "HEAD", "--", relative]).strip()
        if changed:
            uncommitted = True
            break
    return {
        "checkCommitSha": None,
        "commitSha": sha,
        "dirty": dirty,
        "requiredChecks": {},
        "rulesetObserved": False,
        "uncommittedExecutor": uncommitted or dirty,
    }


def _git(repository: Path, arguments: Sequence[str]) -> str:
    completed = subprocess.run(
        ["git", *arguments],
        cwd=repository,
        check=False,
        shell=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise IdentityError("unverified-commit")
    return completed.stdout
