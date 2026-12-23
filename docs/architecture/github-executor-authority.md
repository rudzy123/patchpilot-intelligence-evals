# GitHub executor SHA and required-check authority

A future live executor must run from a clean checkout of an exact merged commit whose event-specific required checks are green. A missing check is not a pass.

The merged Track 12P-1 executor SHA is `d8511e3ce9a1daffb5e8badb122693bb3f500a3c`. Pull request 39 head `d307b4bb03e839fe1d8251267fbf668f7def1d96` had `Quality`, `Tests`, `Repository Contracts`, `Analyze`, `Dependency Review`, and `CodeQL` successful. The merge-commit push observation had `Quality`, `Tests`, `Repository Contracts`, and `Analyze` successful. `CodeQL` and `Dependency Review` were not present on that merge-commit check-run observation. `Dependency Review` is a pull-request check. `CodeQL` is required on push. Those absences are recorded separately from the successful pull-request checks.

Live ruleset `26864084` remains `Require validation`, enforcement `active`, with an empty bypass list. The committed governance record still says `rulesetApplicationStatus: not-applied`. That record is not observed enforcement. This Session did not change GitHub settings.

Future live execution must use the subsequent acquisition Session's merged, green-CI executor SHA. The historical Track 12P-1 SHA is not automatically that executor. Gate B is `pending-future-executor-sha`.
