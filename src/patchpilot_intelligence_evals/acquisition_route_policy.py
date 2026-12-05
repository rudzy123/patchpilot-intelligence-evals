"""Candidate-neutral route normalization, loop detection, and route classes.

Hosts, repositories, and delivery identities are arguments. This module does
not transfer a payload or read a response body.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any
from urllib.parse import urlsplit

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text

NORMALIZATION_VERSION = "route-normalization-1.0.0"
LOOP_RULE = "revisit-of-normalized-request-identity"
FAILURE_CODES: tuple[str, ...] = (
    "redirect-loop",
    "redirect-limit",
    "route-class-mismatch",
    "unexpected-host",
    "scheme-downgrade",
    "path-identity-mismatch",
    "content-length-mismatch",
    "terminal-status",
)
_REDIRECTS = frozenset({301, 302, 303, 307, 308})
_SIGNED_QUERY_MARKERS = (
    "x-amz-",
    "signature=",
    "sig=",
    "policy=",
    "key-pair-id",
    "expires=",
)
_HEX = frozenset("0123456789abcdef")


class RoutePolicyError(ValueError):
    """A route check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def remove_dot_segments(path: str) -> str:
    """Remove `.` and `..` segments. A filename that contains a dot stays."""
    segments: list[str] = []
    for segment in path.split("/"):
        if segment in {"", "."}:
            continue
        if segment == "..":
            if segments:
                segments.pop()
            continue
        segments.append(segment)
    cleaned = "/" + "/".join(segments)
    if path.endswith("/") and cleaned != "/":
        cleaned += "/"
    return cleaned or "/"


def effective_port(scheme: str, port: int | None) -> int:
    """Return the explicit port or the scheme default."""
    if port is not None:
        return port
    if scheme == "https":
        return 443
    if scheme == "http":
        return 80
    raise RoutePolicyError("scheme-downgrade")


def query_shape(query: str) -> str:
    """Classify a query without returning its value."""
    if query == "":
        return "absent"
    lowered = query.lower()
    if any(marker in lowered for marker in _SIGNED_QUERY_MARKERS):
        return "signed-redacted"
    if "etag=" in lowered:
        return "non-credential-etag-binding"
    return "present-redacted"


def normalize_url(url: str) -> dict[str, Any]:
    """Normalize one URL. The identity keeps the query in memory only."""
    parts = urlsplit(url)
    scheme = parts.scheme.lower()
    if scheme not in {"https", "http"} or parts.hostname is None:
        raise RoutePolicyError("scheme-downgrade")
    host = parts.hostname.lower()
    port = effective_port(scheme, parts.port)
    path = remove_dot_segments(parts.path or "/")
    query = parts.query
    identity = f"{scheme}://{host}:{port}{path}"
    if query:
        identity = f"{identity}?{query}"
    return {
        "fragment": "",
        "host": host,
        "identity": identity,
        "password": parts.password,
        "path": path,
        "port": port,
        "query": query,
        "scheme": scheme,
        "username": parts.username,
    }


def durable_request(url: str) -> dict[str, Any]:
    """Return the persisted view of one request. The query value is omitted."""
    normalized = normalize_url(url)
    view = {
        "host": normalized["host"],
        "path": normalized["path"],
        "port": normalized["port"],
        "queryShape": query_shape(str(normalized["query"])),
        "scheme": normalized["scheme"],
    }
    if any(marker in str(view) for marker in ("?", "Signature=", "X-Amz-")):
        raise RoutePolicyError("signed-query")
    return view


def is_revisit(seen: Sequence[str], url: str) -> bool:
    """A loop is a repeated normalized identity, including its query."""
    return str(normalize_url(url)["identity"]) in seen


def remember(seen: list[str], url: str) -> None:
    """Append one in-memory identity. Callers must not persist `seen`."""
    seen.append(str(normalize_url(url)["identity"]))


def accepted_body_bytes() -> int:
    """This Session accepts no payload body bytes."""
    return 0


def reject_body() -> None:
    """Refuse body acceptance. Route evidence does not authorize a GET body."""
    raise RoutePolicyError("body-not-authorized")


def origin_path(repository: str, revision: str, artifact: str) -> str:
    """Canonical immutable-revision path. The host is supplied by the caller."""
    _require_artifact(artifact)
    return f"/{repository}/resolve/{revision}/{artifact}"


def terminal_path(*parts: str) -> str:
    """Join a sealed path prefix and identity parts. No host is implied."""
    cleaned = [part.strip("/") for part in parts if part.strip("/")]
    if not cleaned:
        raise RoutePolicyError("path-identity-mismatch")
    return "/" + "/".join(cleaned)


def evaluate_chain(
    urls: Sequence[str],
    statuses: Sequence[int],
    *,
    route_class: str,
    artifact: str,
    allowed_paths: Sequence[str],
    repository: str,
    revision: str,
    origin_host: str,
    terminal_host: str,
    path_prefix: str,
    redirect_status: int,
    expected_bytes: int,
    content_length: int | None,
    namespace: str | None = None,
    object_id: str | None = None,
    max_redirects: int = 1,
) -> str:
    """Return `ok` or one distinct failure code. This function reads no body."""
    if route_class not in {"lfs-payload", "git-metadata"}:
        return "route-class-mismatch"
    if len(urls) != len(statuses) or not urls or artifact not in allowed_paths:
        return "route-class-mismatch"
    seen: list[str] = []
    for url in urls:
        try:
            normalized = normalize_url(url)
        except RoutePolicyError as exc:
            return exc.code
        if normalized["scheme"] != "https":
            return "scheme-downgrade"
        if normalized["username"] or normalized["password"]:
            return "unexpected-host"
        if str(normalized["identity"]) in seen:
            return "redirect-loop"
        seen.append(str(normalized["identity"]))
    redirects = len(urls) - 1
    if redirects > max_redirects:
        return "redirect-limit"
    if redirects != 1:
        return "route-class-mismatch"
    origin = normalize_url(urls[0])
    terminal = normalize_url(urls[-1])
    if origin["host"] != origin_host.lower():
        return "unexpected-host"
    if origin["path"] != origin_path(repository, revision, artifact):
        return "path-identity-mismatch"
    if statuses[0] != redirect_status or statuses[0] not in _REDIRECTS:
        return "route-class-mismatch"
    if terminal["host"] != terminal_host.lower():
        return "unexpected-host"
    if route_class == "git-metadata" and terminal["host"] != origin["host"]:
        return "unexpected-host"
    if not _terminal_path_matches(
        route_class,
        str(terminal["path"]),
        path_prefix=path_prefix,
        repository=repository,
        revision=revision,
        artifact=artifact,
        namespace=namespace,
        object_id=object_id,
    ):
        return "path-identity-mismatch"
    if statuses[-1] != 200:
        return "terminal-status"
    if content_length is None or content_length != expected_bytes:
        return "content-length-mismatch"
    return "ok"


def seal_route_evidence(observed: Mapping[str, Any]) -> dict[str, Any]:
    """Seal a zero-body observation. Signed query values are not copied."""
    rows = observed.get("files")
    if not isinstance(rows, list) or len(rows) != 8:
        raise RoutePolicyError("route-evidence")
    if int(observed.get("totalBodyBytesAccepted", 0)) != 0:
        raise RoutePolicyError("body-not-authorized")
    files = [_seal_file(row) for row in rows]
    if sum(int(item["bodyBytesAccepted"]) for item in files) != 0:
        raise RoutePolicyError("body-not-authorized")
    repository, revision = _bound_identity(files)
    document: dict[str, Any] = {
        "bodyBytesAccepted": 0,
        "candidate": {"repository": repository, "revision": revision},
        "cookiesUsed": False,
        "credentialsUsed": False,
        "files": files,
        "loopRule": LOOP_RULE,
        "method": "HEAD",
        "normalizationVersion": NORMALIZATION_VERSION,
        "recordKind": "zero-body-route-evidence",
        "routeClasses": _route_classes(files),
        "schemaVersion": "1.0.0",
        "signedQueryPersisted": False,
    }
    _reject_persisted_query(document)
    document["evidenceDigest"] = sha256_text(canonical_dumps(document))
    return document


def require_route_evidence(document: Mapping[str, Any]) -> None:
    """Require a sealed eight-file record and revalidate every durable chain."""
    if document.get("evidenceDigest") is None:
        raise RoutePolicyError("digest")
    payload = {key: value for key, value in document.items() if key != "evidenceDigest"}
    if sha256_text(canonical_dumps(payload)) != document["evidenceDigest"]:
        raise RoutePolicyError("digest")
    files = document.get("files")
    classes = document.get("routeClasses")
    if not isinstance(files, list) or len(files) != 8 or not isinstance(classes, list):
        raise RoutePolicyError("route-evidence")
    if document.get("bodyBytesAccepted") != 0 or document.get("signedQueryPersisted") is not False:
        raise RoutePolicyError("body-not-authorized")
    _reject_persisted_query(document)
    by_name = {str(item["name"]): item for item in classes}
    if set(by_name) != {"lfs-payload", "git-metadata"}:
        raise RoutePolicyError("route-class-mismatch")
    if any(item.get("suffixMatch") is not False for item in classes):
        raise RoutePolicyError("route-class-mismatch")
    candidate = document["candidate"]
    for row in files:
        route_class = by_name[str(row["routeClass"])]
        code = evaluate_chain(
            _replay_urls(row),
            [int(status) for status in row["statusSequence"]],
            route_class=str(row["routeClass"]),
            artifact=str(row["path"]),
            allowed_paths=[str(path) for path in route_class["paths"]],
            repository=str(candidate["repository"]),
            revision=str(candidate["revision"]),
            origin_host=str(route_class["originHost"]),
            terminal_host=str(route_class["terminalHost"]),
            path_prefix=str(route_class["pathPrefix"]),
            redirect_status=int(route_class["redirectStatus"]),
            expected_bytes=int(row["expectedBytes"]),
            content_length=int(row["contentLength"]),
            namespace=_optional_str(route_class.get("namespace")),
            object_id=_optional_str(row.get("objectId")),
            max_redirects=int(route_class["maxRedirects"]),
        )
        if code != "ok" or row.get("result") != "ok":
            raise RoutePolicyError(code if code != "ok" else "route-evidence")


def _terminal_path_matches(
    route_class: str,
    path: str,
    *,
    path_prefix: str,
    repository: str,
    revision: str,
    artifact: str,
    namespace: str | None,
    object_id: str | None,
) -> bool:
    if route_class == "git-metadata":
        return path == terminal_path(path_prefix, repository, revision, artifact)
    if namespace is None or object_id is None:
        return False
    return path == terminal_path(path_prefix, namespace, object_id)


def _seal_file(row: Mapping[str, Any]) -> dict[str, Any]:
    if int(row.get("bodyBytesAccepted", 1)) != 0:
        raise RoutePolicyError("body-not-authorized")
    if row.get("wwwAuthenticate") is True or row.get("setCookie") is True:
        raise RoutePolicyError("unexpected-host")
    if row.get("loop") is True:
        raise RoutePolicyError("redirect-loop")
    hops = row.get("hops")
    if not isinstance(hops, list) or len(hops) != 2:
        raise RoutePolicyError("redirect-limit")
    origin = hops[0]
    terminal = hops[1]
    origin_path_text = str(origin["path"]["path"])
    terminal_path_text = str(terminal["path"]["path"])
    artifact = str(row["artifact"])
    route_class = str(row["routeClass"])
    object_id = None
    if route_class == "lfs-payload":
        object_id = terminal_path_text.rsplit("/", 1)[-1]
        etag = _unquote_etag(terminal.get("etag"))
        if etag != object_id:
            raise RoutePolicyError("path-identity-mismatch")
    sealed = {
        "acceptRanges": terminal.get("acceptRanges"),
        "bodyBytesAccepted": 0,
        "contentLength": int(str(row["terminalLength"])),
        "contentLengthMatches": int(str(row["terminalLength"])) == int(row["expectedBytes"]),
        "expectedBytes": int(row["expectedBytes"]),
        "linkedIdentity": _linked_identity(terminal.get("etag"), route_class),
        "loop": False,
        "objectId": object_id,
        "origin": _durable_hop(origin),
        "path": artifact,
        "redirectStatus": int(origin["status"]),
        "result": "ok",
        "routeClass": route_class,
        "statusSequence": [int(origin["status"]), int(terminal["status"])],
        "terminal": _durable_hop(terminal),
        "terminalHost": str(row["terminalHost"]),
        "terminalStatus": int(row["terminalStatus"]),
    }
    if sealed["contentLengthMatches"] is not True:
        raise RoutePolicyError("content-length-mismatch")
    if sealed["origin"]["queryShape"] != "absent":
        raise RoutePolicyError("signed-query")
    if route_class == "lfs-payload" and sealed["terminal"]["queryShape"] != "signed-redacted":
        raise RoutePolicyError("signed-query")
    if route_class == "git-metadata" and sealed["terminal"]["queryShape"] not in {
        "non-credential-etag-binding",
        "present-redacted",
    }:
        raise RoutePolicyError("signed-query")
    origin_matches = sealed["origin"]["path"] == origin_path_text
    terminal_matches = sealed["terminal"]["path"] == terminal_path_text
    if not origin_matches or not terminal_matches:
        raise RoutePolicyError("path-identity-mismatch")
    return sealed


def _durable_hop(hop: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "host": str(hop["host"]),
        "path": str(hop["path"]["path"]),
        "port": int(hop["port"]),
        "queryShape": str(hop["queryShape"]),
        "scheme": str(hop["scheme"]),
    }


def _linked_identity(etag: object, route_class: str) -> dict[str, str]:
    value = _unquote_etag(etag)
    if value is None or not _hex(value):
        raise RoutePolicyError("path-identity-mismatch")
    kind = "sha256-etag" if route_class == "lfs-payload" else "git-etag"
    return {"kind": kind, "value": value}


def _unquote_etag(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    text = value.strip()
    if text.startswith('"') and text.endswith('"') and len(text) >= 2:
        text = text[1:-1]
    return text


def _route_classes(files: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    lfs = [row for row in files if row["routeClass"] == "lfs-payload"]
    git = [row for row in files if row["routeClass"] == "git-metadata"]
    if len(lfs) != 3 or len(git) != 5:
        raise RoutePolicyError("route-class-mismatch")
    lfs_prefix, namespace = _shared_object_prefix(lfs)
    git_prefix = _shared_identity_prefix(git)
    origin = str(lfs[0]["origin"]["host"])
    _require_uniform(lfs)
    _require_uniform(git)
    return [
        {
            "maxRedirects": 1,
            "name": "lfs-payload",
            "namespace": namespace,
            "originHost": origin,
            "pathPrefix": lfs_prefix,
            "paths": [str(row["path"]) for row in lfs],
            "redirectStatus": int(lfs[0]["redirectStatus"]),
            "sameHostRedirect": False,
            "suffixMatch": False,
            "terminalHost": str(lfs[0]["terminalHost"]),
            "terminalPathRule": "prefix-namespace-object",
            "terminalStatus": 200,
        },
        {
            "maxRedirects": 1,
            "name": "git-metadata",
            "namespace": None,
            "originHost": origin,
            "pathPrefix": git_prefix,
            "paths": [str(row["path"]) for row in git],
            "redirectStatus": int(git[0]["redirectStatus"]),
            "sameHostRedirect": True,
            "suffixMatch": False,
            "terminalHost": str(git[0]["terminalHost"]),
            "terminalPathRule": "prefix-repository-revision-artifact",
            "terminalStatus": 200,
        },
    ]


def _shared_object_prefix(rows: Sequence[Mapping[str, Any]]) -> tuple[str, str]:
    found: set[tuple[str, str]] = set()
    for row in rows:
        parts = [part for part in str(row["terminal"]["path"]).split("/") if part]
        if len(parts) != 3:
            raise RoutePolicyError("path-identity-mismatch")
        found.add((parts[0], parts[1]))
    if len(found) != 1:
        raise RoutePolicyError("path-identity-mismatch")
    return found.pop()


def _shared_identity_prefix(rows: Sequence[Mapping[str, Any]]) -> str:
    found: set[str] = set()
    for row in rows:
        repository, revision, artifact = _split_origin(str(row["origin"]["path"]))
        suffix = f"/{repository}/{revision}/{artifact}"
        path = str(row["terminal"]["path"])
        if not path.endswith(suffix):
            raise RoutePolicyError("path-identity-mismatch")
        found.add(path[: -len(suffix)].strip("/"))
    if len(found) != 1 or "" in found:
        raise RoutePolicyError("path-identity-mismatch")
    return found.pop()


def _require_uniform(rows: Sequence[Mapping[str, Any]]) -> None:
    hosts = {str(row["terminalHost"]) for row in rows}
    statuses = {int(row["redirectStatus"]) for row in rows}
    if len(hosts) != 1 or len(statuses) != 1:
        raise RoutePolicyError("route-class-mismatch")


def _bound_identity(files: Sequence[Mapping[str, Any]]) -> tuple[str, str]:
    repositories: set[str] = set()
    revisions: set[str] = set()
    for row in files:
        repository, revision, artifact = _split_origin(str(row["origin"]["path"]))
        if artifact != row["path"]:
            raise RoutePolicyError("path-identity-mismatch")
        repositories.add(repository)
        revisions.add(revision)
    if len(repositories) != 1 or len(revisions) != 1:
        raise RoutePolicyError("path-identity-mismatch")
    return repositories.pop(), revisions.pop()


def _split_origin(path: str) -> tuple[str, str, str]:
    marker = "/resolve/"
    if not path.startswith("/") or marker not in path:
        raise RoutePolicyError("path-identity-mismatch")
    repository, rest = path[1:].split(marker, 1)
    if repository.count("/") != 1 or "/" not in rest:
        raise RoutePolicyError("path-identity-mismatch")
    revision, artifact = rest.split("/", 1)
    if len(revision) != 40 or any(character not in _HEX for character in revision):
        raise RoutePolicyError("path-identity-mismatch")
    _require_artifact(artifact)
    return repository, revision, artifact


def _replay_urls(row: Mapping[str, Any]) -> list[str]:
    origin = row["origin"]
    terminal = row["terminal"]
    return [
        f"https://{origin['host']}{origin['path']}",
        f"https://{terminal['host']}{terminal['path']}",
    ]


def _reject_persisted_query(document: Mapping[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in ("?", "Signature=", "X-Amz-", "Key-Pair-Id", "X-Xet-")):
        raise RoutePolicyError("signed-query")


def _require_artifact(artifact: str) -> None:
    if artifact.startswith("/") or ".." in artifact.split("/") or not artifact:
        raise RoutePolicyError("path-identity-mismatch")


def _hex(value: str) -> bool:
    return bool(value) and all(character in _HEX for character in value)


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    return str(value)
