"""Delivery tests. Signed queries and payload bodies stay out of the record."""

from __future__ import annotations

import json

import pytest

from patchpilot_intelligence_evals.track12a_authority import Track12AError, redact_delivery_url
from patchpilot_intelligence_evals.zero_payload_delivery_review import (
    build_zero_payload_delivery_review,
    load_zero_payload_delivery_review,
)


def test_redirects_saved_no_body_and_no_query() -> None:
    document = load_zero_payload_delivery_review()
    assert document == build_zero_payload_delivery_review()
    assert document["payloadBytesSaved"] == 0
    assert document["signedQueryStored"] is False
    assert document["initialHost"] == "huggingface.co"
    assert document["deliveryHost"] == "us.aws.cdn.hf.co"
    assert document["deliveryHostClass"] == "huggingface-delivery"
    assert document["redirectCount"] == 1
    assert document["scheme"] == "https"
    assert document["namedNotContactedHost"] == "cas-server.xethub.hf.co"
    text = json.dumps(document)
    assert "?" not in text
    assert "X-Amz" not in text
    for hop in document["hops"]:
        assert hop["bodyBytesSaved"] == 0
        assert hop["initialStatus"] == 302
        assert hop["deliveryStatus"] == 200
        assert hop["contentLengthMatchesPublished"] is True
        assert hop["acceptRanges"] == "bytes"
        assert hop["linkedEtagIsSha256"] is True
        assert hop["reconstructionIsSha256"] is False


def test_redaction_drops_signed_query() -> None:
    raw = "https://us.aws.cdn.hf.co/xet-bridge-us/abc?X-Amz-Signature=secret"
    redacted = redact_delivery_url(raw)
    assert redacted == "https://us.aws.cdn.hf.co/xet-bridge-us/abc"
    assert "secret" not in redacted
    with pytest.raises(Track12AError):
        redact_delivery_url("http://huggingface.co/file")
