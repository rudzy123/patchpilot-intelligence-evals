"""Structured-output classification. Official text is not an empirical pass."""

from __future__ import annotations

import pytest

from patchpilot_intelligence_evals.structured_output_evidence import (
    OUTCOME_BLOCKED,
    OUTCOME_EMPIRICAL,
    OUTCOME_SUPPORTED,
    OUTCOME_UNSUPPORTED,
    StructuredOutputError,
    build_structured_output_evidence,
    classify_structured_output,
    finalist_outcome_allowed,
    load_structured_output_evidence,
    provider_enforced_only,
)


def test_outcomes_are_fail_closed() -> None:
    native = frozenset({"model-native-official-evidence"})
    prompted = frozenset({"official-prompted-json-evidence"})
    tools = frozenset({"official-function-or-tool-calling-evidence"})
    runtime = frozenset({"runtime-constrained-schema-evidence"})
    provider = frozenset({"provider-enforced-schema-evidence"})
    absent = frozenset({"no-official-evidence"})
    conflict = frozenset({"conflicting-evidence", "model-native-official-evidence"})
    assert classify_structured_output(native, explicitly_unsupported=False) == OUTCOME_SUPPORTED
    assert classify_structured_output(prompted, explicitly_unsupported=False) == OUTCOME_EMPIRICAL
    assert classify_structured_output(tools, explicitly_unsupported=False) == OUTCOME_EMPIRICAL
    assert classify_structured_output(runtime, explicitly_unsupported=False) == OUTCOME_EMPIRICAL
    assert classify_structured_output(provider, explicitly_unsupported=False) == OUTCOME_EMPIRICAL
    assert classify_structured_output(absent, explicitly_unsupported=False) == OUTCOME_EMPIRICAL
    assert classify_structured_output(conflict, explicitly_unsupported=False) == OUTCOME_BLOCKED
    assert classify_structured_output(native, explicitly_unsupported=True) == OUTCOME_UNSUPPORTED


def test_provider_only_evidence_cannot_be_a_finalist() -> None:
    provider = frozenset({"provider-enforced-schema-evidence"})
    assert provider_enforced_only(provider) is True
    assert finalist_outcome_allowed(OUTCOME_EMPIRICAL, provider) is False
    tools = frozenset({"official-function-or-tool-calling-evidence"})
    assert finalist_outcome_allowed(OUTCOME_EMPIRICAL, tools) is True
    assert finalist_outcome_allowed(OUTCOME_BLOCKED, tools) is False


def test_unknown_class_is_rejected() -> None:
    with pytest.raises(StructuredOutputError) as caught:
        classify_structured_output(frozenset({"community-blog"}), explicitly_unsupported=False)
    assert caught.value.code == "evidence-class"


def test_sealed_rows_still_require_the_screen() -> None:
    document = load_structured_output_evidence()
    assert document == build_structured_output_evidence()
    assert document["empiricalScreenPassed"] is False
    assert document["officialEvidenceEstablishesObservedSchemaCompatibility"] is False
    assert document["passThreshold"] == "six-of-six"
    assert document["weightedScore"] is None
    assert {item["candidateId"] for item in document["classifications"]} == {
        "smollm3-3b-onnx-q4",
        "smollm3-3b-onnx-fp16",
    }
    for item in document["classifications"]:
        assert item["preAcquisitionOutcome"] == OUTCOME_EMPIRICAL
        assert item["screenStillRequired"] is True
        assert item["empiricalScreenPassed"] is False
        assert item["finalistOutcomeAllowed"] is True
