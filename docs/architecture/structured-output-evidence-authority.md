# Structured-output evidence authority

Track 12 classifies official structured-output evidence before any empirical screen. Official text is not an observed schema pass. Provider-enforced output is not model-native compatibility.

## Evidence classes

Each candidate carries one or more of these classes:

- `model-native-official-evidence`
- `official-prompted-json-evidence`
- `official-function-or-tool-calling-evidence`
- `runtime-constrained-schema-evidence`
- `provider-enforced-schema-evidence`
- `no-official-evidence`
- `conflicting-evidence`

## Outcomes

The classifier returns exactly one pre-acquisition outcome:

- `blocked-by-conflicting-authority` when the evidence conflicts.
- `unsupported` when an official limitation says the contract is unsupported.
- `supported-in-principle` when model-native official evidence is present and neither of the two outcomes above applies.
- `requires-empirical-screening` for every remaining case, including no official evidence, prompted JSON, function or tool calling, runtime-constrained schema evidence, and provider-enforced schema evidence.

Absence of evidence is not a pass. `empiricalScreenPassed` stays false. The future screen is still six of six runs. `screenStillRequired` stays true.

`unsupported` and `blocked-by-conflicting-authority` fail the discovery response-contract criterion. A provider-enforced-only classification may be `requires-empirical-screening`, and it cannot be a finalist. `supported-in-principle` and any other `requires-empirical-screening` outcome may be a finalist when the other finalist gates pass. Neither outcome waives the screen, and neither sets `weightedScore`.

The sealed classifications are [structured-output-evidence.json](../../candidates/discovery/structured-output-evidence.json).
