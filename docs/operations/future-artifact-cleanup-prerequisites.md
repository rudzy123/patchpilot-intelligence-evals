# Future artifact cleanup prerequisites

A later cleanup Session is in principle only. It can be considered after the Track 11 pull request merges and the evidence-retention requirements are confirmed. [rejected-artifact-retention.json](../../candidates/authorization/rejected-artifact-retention.json) does not authorize that Session. `cleanupAuthorizationStatus` stays `not-authorized`. `cleanupEligibility` stays `in-principle-only`. `futurePlanDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. `resultRootState` stays `not-created`.

`minimumRetentionPurpose` is `forensic-identity-until-evidence-retention-confirmation`. `futureVerificationNeed` is `reconfirm-committed-digests-before-any-cleanup`. `immediateDeletionRequired` is false.

That later Session needs every prerequisite below before any external byte is removed:

- operator root validation
- digest identity check
- retention-period confirmation
- referenced-evidence protection
- rejection-metadata preservation
- reclaimed-byte accounting
- operator approval

Operator root validation uses the root supplied to that Session. This record stores no cache root. The digest identity check reconfirms the committed runtime, archive, and candidate digests before cleanup. Retention-period confirmation has to show that the forensic-identity period has ended. Referenced evidence, including sealed diagnostic runs and committed authorization records, stays immutable. Rejection metadata from earlier rejected attempts stays in place. Reclaimed-byte accounting records only bytes that Session removes. Operator approval is a new approval for that Session.

Alternative D stays unavailable while `offlineArchiveClass` is `not-approved`. The selected recommendation remains alternative A, `retain-runtime-and-candidate-temporarily`, until a later Session is separately authorized.

`deletionPerformed` on this record is false. Historical payload reclamation stays in [track8a-acquisition-evidence.md](../provenance/track8a-acquisition-evidence.md). That history is separate from the verified runtime `rp-c2fe1c88f694fc1e`, the verified candidate `cd-20b7ceee37a62cba`, and the quarantined archive `rt-e791f1518ae46ead`.

The recommendation for those roots is `read-only-and-disposition-frozen` only. This record does not apply that recommendation and does not chmod, move, archive, or delete the external bytes.
