"""License review tests. They do not copy the license text."""

from __future__ import annotations

from patchpilot_intelligence_evals.pinned_license_review import (
    build_pinned_license_review,
    load_pinned_license_review,
)


def test_apache_identity_is_compatible() -> None:
    document = load_pinned_license_review()
    assert document == build_pinned_license_review()
    assert document["licenseOutcome"] == "compatible"
    assert document["licenseName"] == "Apache-2.0"
    assert document["cardLicense"] == "apache-2.0"
    assert document["readmeLicense"] == "apache-2.0"
    assert document["licenseFilePresent"] is False
    assert document["noticeFilePresent"] is False
    assert document["noticePreservationRequired"] is True
    assert document["componentTermsDiffer"] is False
    assert document["quantizationAdditionalTerms"] == "not-stated"
    assert document["gated"] is False
    assert document["acceptableUsePolicy"] == "not-stated"
    assert document["maintenanceClassification"] == "publisher-maintained"
    assert document["repositoryOwner"] == "HuggingFaceTB"
    assert document["acquisitionAuthorized"] is False
