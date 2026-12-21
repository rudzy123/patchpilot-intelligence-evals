"""Process cache for sealed default-root records.

The first default-root load still validates fail-closed. Later loads in the
same process reuse that result. Callers receive a copy so mutation cannot
change the cached document. Custom roots are never cached.
"""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from functools import cache
from pathlib import Path
from typing import Any


def cached_sealed_document(
    loader: Callable[[Path | None], dict[str, Any]],
    root: Path | None = None,
) -> dict[str, Any]:
    """Return a validated sealed document, caching only the repository default."""
    if root is not None:
        return loader(root)
    return deepcopy(_cached_default(loader))


@cache
def _cached_default(
    loader: Callable[[Path | None], dict[str, Any]],
) -> dict[str, Any]:
    return loader(None)


def cached_sealed_builder(builder: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    """Return a validated sealed builder result, caching it for this process."""
    return deepcopy(_cached_builder(builder))


@cache
def _cached_builder(builder: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    return builder()
