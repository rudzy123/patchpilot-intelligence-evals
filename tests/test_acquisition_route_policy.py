"""Route normalization, loop detection, and the eight sealed route classes."""

from __future__ import annotations

import json
from typing import Any

import pytest

from patchpilot_intelligence_evals.acquisition_route_policy import (
    FAILURE_CODES,
    RoutePolicyError,
    accepted_body_bytes,
    durable_request,
    evaluate_chain,
    is_revisit,
    normalize_url,
    query_shape,
    reject_body,
    require_route_evidence,
)
from patchpilot_intelligence_evals.schemas import repo_root

_REVISION = "a" * 40
_REPOSITORY = "ExampleOrg/ExampleModel"
_GIT = "config.json"


def _git_chain(
    terminal_host: str = "origin.example",
    redirect: int = 307,
) -> tuple[list[str], list[int]]:
    origin = f"https://origin.example/{_REPOSITORY}/resolve/{_REVISION}/{_GIT}"
    terminal = f"https://{terminal_host}/api/resolve-cache/models/{_REPOSITORY}/{_REVISION}/{_GIT}"
    return [origin, terminal], [redirect, 200]


def _evaluate(urls: list[str], statuses: list[int], **overrides: Any) -> str:
    arguments: dict[str, Any] = {
        "route_class": "git-metadata",
        "artifact": _GIT,
        "allowed_paths": [_GIT],
        "repository": _REPOSITORY,
        "revision": _REVISION,
        "origin_host": "origin.example",
        "terminal_host": "origin.example",
        "path_prefix": "api/resolve-cache/models",
        "redirect_status": 307,
        "expected_bytes": 12,
        "content_length": 12,
    }
    arguments.update(overrides)
    return evaluate_chain(urls, statuses, **arguments)


def test_normalization_drops_fragment_and_default_port() -> None:
    normalized = normalize_url("HTTPS://Origin.Example:443/a/./b/../c?x=1#frag")
    assert normalized["scheme"] == "https"
    assert normalized["host"] == "origin.example"
    assert normalized["port"] == 443
    assert normalized["path"] == "/a/c"
    assert normalized["query"] == "x=1"
    assert normalized["fragment"] == ""
    assert normalized["identity"] == "https://origin.example:443/a/c?x=1"


def test_loop_is_a_revisit_not_same_host_recurrence() -> None:
    first, _statuses = _git_chain()
    assert is_revisit([], first[0]) is False
    seen = [str(normalize_url(first[0])["identity"])]
    assert is_revisit(seen, first[1]) is False
    assert is_revisit(seen, first[0] + "#again") is True
    assert _evaluate([first[0], first[0]], [307, 200]) == "redirect-loop"
    assert _evaluate(*_git_chain()) == "ok"


def test_each_failure_code_is_distinct() -> None:
    urls, statuses = _git_chain()
    longer = [urls[0], urls[1], urls[1] + ".next"]
    cases = {
        "redirect-loop": _evaluate([urls[0], urls[0]], [307, 200]),
        "redirect-limit": _evaluate(longer, [307, 307, 200]),
        "route-class-mismatch": _evaluate(urls, [301, 200]),
        "unexpected-host": _evaluate(*_git_chain("origin.example.attacker.test")),
        "scheme-downgrade": _evaluate(
            ["http://origin.example" + urls[0].removeprefix("https://origin.example"), urls[1]],
            statuses,
        ),
        "path-identity-mismatch": _evaluate(
            [urls[0], urls[1].replace(_GIT, "other.json")],
            statuses,
        ),
        "content-length-mismatch": _evaluate(urls, statuses, content_length=11),
        "terminal-status": _evaluate(urls, [307, 404]),
    }
    assert set(cases) == set(FAILURE_CODES)
    assert cases == {code: code for code in FAILURE_CODES}


def test_suffix_host_is_not_trusted() -> None:
    urls, statuses = _git_chain("cdn.example.attacker.test")
    assert _evaluate(urls, statuses, terminal_host="cdn.example") == "unexpected-host"


def test_signed_query_is_redacted_and_body_stays_zero() -> None:
    view = durable_request("https://cdn.example/object?Signature=secretvalue&Policy=abc")
    assert view["queryShape"] == "signed-redacted"
    assert "secretvalue" not in json.dumps(view)
    assert query_shape("etag=%22abc%22") == "non-credential-etag-binding"
    assert accepted_body_bytes() == 0
    with pytest.raises(RoutePolicyError, match="body-not-authorized"):
        reject_body()


def test_sealed_eight_file_evidence_revalidates() -> None:
    path = repo_root() / "candidates/authorization/acquisition-route-evidence.json"
    document = json.loads(path.read_text(encoding="utf-8"))
    require_route_evidence(document)
    assert document["bodyBytesAccepted"] == 0
    assert document["signedQueryPersisted"] is False
    assert len(document["files"]) == 8
    classes = {row["name"]: row for row in document["routeClasses"]}
    assert classes["lfs-payload"]["suffixMatch"] is False
    assert classes["git-metadata"]["sameHostRedirect"] is True
    assert all(row["contentLengthMatches"] is True for row in document["files"])
    assert "Signature=" not in path.read_text(encoding="utf-8")
