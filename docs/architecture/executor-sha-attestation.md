# Executor SHA and required-check attestation

A future live executor must run from a clean checkout of an exact merged commit whose required checks are green. The committed governance record still says `rulesetApplicationStatus: not-applied`. That record is not observed enforcement.

Read-only GitHub inspection of ruleset `26864084` shows enforcement `active`. The required contexts are the observed check-run names `Quality`, `Tests`, `Repository Contracts`, `Analyze`, `Dependency Review`, and `CodeQL`. Those names differ from the slash-form intended names in [required-checks.md](../operations/required-checks.md).

The Track 12P-0 pull-request head `b8addd06f2f10d9f5e3bf0df4f1aeab706a8f8ee` had those six checks green. The merge commit `2619be3aeee47a530c282baafbae88c47565950b` is the synchronized `main` SHA inspected in this Session. Future live execution must use the merged Track 12P-1 outcome SHA, not the Track 12P-0 SHA. Gate B stays `pending-post-merge`.

The attestation contract fails closed on a mismatched SHA, a missing, pending, failing, or skipped required check, a stale read-back, a mismatched context or source app, and a ruleset mismatch. This Session does not change rulesets or check names.
