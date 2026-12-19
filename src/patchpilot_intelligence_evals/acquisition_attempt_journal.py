"""Append-only, fsynced attempt-state journal.

The journal records one transition per line. A write or fsync failure is
evidence-incomplete. Recovery never infers success from a partial line and
never resumes a consumed attempt.
"""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.filesystem_identity import fsync_directory

SCHEMA_NAME = "acquisition-attempt-journal"
JOURNAL_VERSION = "acquisition-attempt-journal-1.0.0"
MAX_EVENTS = 256
MAX_LINE_BYTES = 4096
GENESIS = "0" * 64
_REQUIRED = (
    "eventDigest",
    "exceptionType",
    "failureCode",
    "fromState",
    "journalVersion",
    "phase",
    "previousDigest",
    "sequence",
    "timestamp",
    "toState",
)


class JournalError(ValueError):
    """A journal write or recovery failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def event_digest(event: Mapping[str, Any]) -> str:
    """Digest one event with its own digest field removed."""
    body = {key: value for key, value in event.items() if key != "eventDigest"}
    return sha256_text(canonical_dumps(body))


def append_event(
    path: Path,
    *,
    sequence: int,
    timestamp: str,
    phase: str,
    from_state: str,
    to_state: str,
    failure_code: str,
    previous_digest: str,
    exception_type: str | None,
) -> dict[str, Any]:
    """Append one fsynced event. A failed write does not report success."""
    if sequence < 1 or sequence > MAX_EVENTS:
        raise JournalError("journal-bound")
    event: dict[str, Any] = {
        "exceptionType": exception_type,
        "failureCode": failure_code,
        "fromState": from_state,
        "journalVersion": JOURNAL_VERSION,
        "phase": phase,
        "previousDigest": previous_digest,
        "sequence": sequence,
        "timestamp": timestamp,
        "toState": to_state,
    }
    event["eventDigest"] = event_digest(event)
    line = (canonical_dumps(event) + "\n").encode("utf-8")
    if len(line) > MAX_LINE_BYTES:
        raise JournalError("journal-bound")
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags, 0o600)
    except OSError as exc:
        raise JournalError("evidence-incomplete") from exc
    try:
        written = os.write(descriptor, line)
        if written != len(line):
            raise JournalError("evidence-incomplete")
        os.fsync(descriptor)
    except OSError as exc:
        raise JournalError("evidence-incomplete") from exc
    finally:
        os.close(descriptor)
    try:
        fsync_directory(path.parent)
    except OSError as exc:
        raise JournalError("evidence-incomplete") from exc
    return event


def load_journal(path: Path) -> list[dict[str, Any]]:
    """Load a complete journal. A partial or rewritten line fails closed."""
    if path.is_symlink() or not path.is_file():
        raise JournalError("evidence-incomplete")
    try:
        payload = path.read_bytes()
    except OSError as exc:
        raise JournalError("evidence-incomplete") from exc
    if not payload:
        return []
    if not payload.endswith(b"\n"):
        raise JournalError("partial-journal")
    events: list[dict[str, Any]] = []
    previous = GENESIS
    expected = 1
    for raw in payload.split(b"\n"):
        if not raw:
            continue
        if len(raw) + 1 > MAX_LINE_BYTES:
            raise JournalError("journal-bound")
        try:
            loaded = json.loads(raw.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise JournalError("partial-journal") from exc
        if not isinstance(loaded, dict):
            raise JournalError("partial-journal")
        event = dict(loaded)
        if tuple(sorted(event)) != tuple(sorted(_REQUIRED)):
            raise JournalError("journal-schema")
        if event.get("journalVersion") != JOURNAL_VERSION:
            raise JournalError("journal-schema")
        if event.get("sequence") != expected:
            raise JournalError("journal-sequence")
        if event.get("previousDigest") != previous:
            raise JournalError("journal-binding")
        if event.get("eventDigest") != event_digest(event):
            raise JournalError("journal-digest")
        events.append(event)
        previous = str(event["eventDigest"])
        expected += 1
        if len(events) > MAX_EVENTS:
            raise JournalError("journal-bound")
    return events


def recover_journal(path: Path) -> dict[str, Any]:
    """Recover from interruption. Recovery never continues or promotes."""
    if not path.exists():
        return {
            "action": "operator-review",
            "continue": False,
            "events": 0,
            "promote": False,
            "status": "absent",
        }
    try:
        events = load_journal(path)
    except JournalError as exc:
        return {
            "action": "operator-review",
            "code": exc.code,
            "continue": False,
            "events": 0,
            "promote": False,
            "status": "evidence-incomplete",
        }
    terminal = events[-1]["toState"] if events else "not-issued"
    return {
        "action": "operator-review",
        "continue": False,
        "events": len(events),
        "promote": False,
        "status": "complete" if events else "empty",
        "terminalState": terminal,
    }
