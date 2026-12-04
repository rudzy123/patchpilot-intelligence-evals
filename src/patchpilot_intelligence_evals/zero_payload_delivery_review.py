"""Zero-body redirect evidence for the q4 graph and external data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12a_authority import (
    DELIVERY_HOST,
    DELIVERY_HOST_CLASS,
    EXTERNAL_DATA_PATH,
    GRAPH_PATH,
    INITIAL_HOST,
    REVISION,
    UNCONTACTED_HOST,
    base_fields,
    seal,
)

SCHEMA_NAME = "zero-payload-delivery-review"
_RECORD = Path("candidates/discovery/zero-payload-delivery-review.json")
_GRAPH_RECONSTRUCTION = "b08d60cf225fa47f670925502960610f283518bf4afab0cf9903e52608c2b17a"
_DATA_RECONSTRUCTION = "71e1f22ae5c4a7c43ad81aa5297c669e6a7b5c22fee988f7f81b87b511c0b6d2"
_GRAPH_SHA = "bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d"
_DATA_SHA = "0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488"


class Track12ADeliveryError(ValueError):
    """A delivery review failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_zero_payload_delivery_review() -> dict[str, Any]:
    """Return the unsigned zero-payload delivery review."""
    return {
        **base_fields(),
        "deliveryHost": DELIVERY_HOST,
        "deliveryHostClass": DELIVERY_HOST_CLASS,
        "hops": [
            _hop(GRAPH_PATH, 300023, _GRAPH_SHA, _GRAPH_RECONSTRUCTION),
            _hop(EXTERNAL_DATA_PATH, 2_842_501_120, _DATA_SHA, _DATA_RECONSTRUCTION),
        ],
        "initialHost": INITIAL_HOST,
        "namedNotContactedHost": UNCONTACTED_HOST,
        "redirectCount": 1,
        "regionalHostResidual": True,
        "scheme": "https",
        "signedQueryStored": False,
        "urlExpiry": "temporary-query-redacted",
    }


def build_zero_payload_delivery_review() -> dict[str, Any]:
    """Seal the delivery review."""
    document = assemble_zero_payload_delivery_review()
    require_zero_payload_delivery_review(document, sealed=False)
    return seal(document, SCHEMA_NAME)


def load_zero_payload_delivery_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed delivery review and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_zero_payload_delivery_review():
        raise MeasurementError("record-drift")
    return loaded


def require_zero_payload_delivery_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a saved body, a signed query, or a non-HTTPS hop."""
    if document["payloadBytesSaved"] != 0 or document["signedQueryStored"] is not False:
        raise Track12ADeliveryError("payload")
    if document["scheme"] != "https" or document["redirectCount"] != 1:
        raise Track12ADeliveryError("redirect")
    hops = document["hops"]
    if len(hops) != 2:
        raise Track12ADeliveryError("hops")
    for hop in hops:
        if (
            hop["bodyBytesSaved"] != 0
            or hop["initialStatus"] != 302
            or hop["deliveryStatus"] != 200
        ):
            raise Track12ADeliveryError("hop")
        if hop["contentLengthMatchesPublished"] is not True:
            raise Track12ADeliveryError("length")
        if hop["repoCommit"] != REVISION:
            raise Track12ADeliveryError("revision")
    if sealed:
        seal(
            {key: value for key, value in document.items() if key != "identityDigest"}, SCHEMA_NAME
        )


def _hop(path: str, size: int, linked_etag: str, reconstruction: str) -> dict[str, Any]:
    return {
        "acceptRanges": "bytes",
        "bodyBytesSaved": 0,
        "contentLength": size,
        "contentLengthMatchesPublished": True,
        "contentType": "application/octet-stream",
        "deliveryHostClass": DELIVERY_HOST_CLASS,
        "deliveryStatus": 200,
        "initialHost": INITIAL_HOST,
        "initialStatus": 302,
        "linkedEtag": linked_etag,
        "linkedEtagIsSha256": True,
        "path": path,
        "reconstructionId": reconstruction,
        "reconstructionIsSha256": False,
        "repoCommit": REVISION,
    }
