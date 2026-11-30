# Rejected candidate retention

Track 11 selects retention alternative A, `retain-runtime-and-candidate-temporarily`. The sealed record is [rejected-artifact-retention.json](../../candidates/authorization/rejected-artifact-retention.json). Its `identityDigest` is the SHA-256 of the canonical record with that field removed.

The candidate disposition on this record is `candidate-rejection-withheld`. Rejection was not sealed. Retention is a storage recommendation. `executionEligibility` is false, and `retentionIsExecutionAuthority` is false.

## Alternatives

The record evaluates A, B, C, and D.

- A `retain-runtime-and-candidate-temporarily` is the selected recommendation. Independent verification may still be required, a cleanup Session has not been specified, forensic review remains possible, and the committed license and storage records allow temporary retention.
- B `retain-runtime-clean-candidate-payload` stays unselected. Cleanup is not authorized, and the candidate bytes still identify the evaluated revision.
- C `clean-runtime-and-candidate-payloads` stays unselected. Future digest confirmation is still required, and no cleanup Session is authorized.
- D `archive-verified-candidate-offline` stays unselected. `offlineArchiveClass` is `not-approved`, so an offline archive cannot be selected.

## Retained attempts

Historical final states come from [track8a-acquisition-evidence.json](../../candidates/authorization/track8a-acquisition-evidence.json). The retention status is the Track 11 recommendation for that same attempt id.

- `rp-c2fe1c88f694fc1e` verified runtime, historical state `promoted`, recommendation `retain-verified`, 29,684,645 logical bytes.
- `rt-e791f1518ae46ead` runtime archive, historical state `retained`, recommendation `retain-quarantined-digest-evidence`, 11,413,655 logical bytes.
- `cd-20b7ceee37a62cba` verified candidate, historical state `promoted`, recommendation `retain-temporarily`, 4,717,588,977 logical bytes.

`deletionPerformed`, `artifactMutationPerformed`, and `rootMutationPerformed` are false. This record does not chmod, stat, move, archive, or delete external bytes. The disposition recommendation is `read-only-and-disposition-frozen` only. `dispositionRecommendationApplied` is false.

## License and storage

License fields are the structured grants in [finalist-eligibility.json](../../candidates/authorization/finalist-eligibility.json) and the runtime license fields in [acquisition-plan.json](../../candidates/authorization/acquisition-plan.json). The candidate license name is LFM Open License v1.0. `commercialGrant` is `restricted`. `redistributionGrant` is `granted`. `attributionRequired` is true. `revenueThresholdUsd` is 10000000. Those records do not impose a deletion duty or a retention duty. The runtime license name is MIT. `ThirdPartyNotices.txt` is required. The license block keeps `installationAuthorized` false and does not authorize deletion.

Storage uses committed sizes only. The candidate logical inventory is `4717588977` bytes in [artifact-storage-policy.json](../../candidates/authorization/artifact-storage-policy.json), matching the summed Track 8A candidate files. The promoted runtime files sum to `29684645` bytes. The runtime archive is `11413655` bytes. The retained logical sum is `4758687277` bytes. The ceiling is `8589934592` bytes, leaving `3831247315` bytes under the ceiling. `currentFreeSpaceBytes` is null. `retentionAcceptability` is `not-explicitly-recorded`.

Committed cache policy does not require earlier cleanup of these verified identities and does not forbid temporary retention. `gitTrackedArtifact` is false. Raw-output retention stays `bounded-immutable`. External evidence retention stays `retain-immutable`.

## Authority that stays frozen

`selectionOutcome` is `no-selection`. `calibrationStatus` is `not-approved`. `comparisonWinner` is null. `productionReady` is false. `weightedScore` is null. `qualifyingCandidate` is false. `qualifyingCandidateCount` is 0. `furtherExecutionAuthorized` is false. `installationAuthorized` is false. `runtimeInstallationStatus` is `not-installed`.

The Track 10A plan digest is `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75`. The Track 10A review digest is `da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749`. This record creates no plan digest, operator approval, or result root.

A later cleanup Session is described in [future-artifact-cleanup-prerequisites.md](future-artifact-cleanup-prerequisites.md). Cache boundaries remain [external-artifact-cache.md](../architecture/external-artifact-cache.md) and [artifact-cleanup.md](artifact-cleanup.md).
