# Independent operator approval

A future live acquisition needs an approval that the Cursor Agent cannot forge. An Agent-owned TTY prompt and an Agent-writable JSON file are not independent authorization.

The selected mechanism is an operator-held Ed25519 key. The executor verifies a canonical envelope with OpenSSL. The repository stores no private key. Track 12P-1 generates no operator key and issues no real approval. Tests use synthetic keys and synthetic envelopes only.

The signed envelope binds the repository identity, exact executor commit SHA, plan and checkpoint digests, attempt ID, nonce, candidate and runtime identities, approved routes, root paths, filesystem and free-space observation, historical manifest digests, sandbox policy, cleanup scope, operator identity, timestamps, and algorithm version.

The verifier rejects altered fields, the wrong key, an expired envelope, a reused nonce, a consumed attempt, a missing signature, a dirty or unverified executor, and plan or checkpoint drift. Nonce consumption uses exclusive create and fsync before side effects.

On this same-user Ubuntu host the Cursor Agent shares the operator uid. An isolated signer was not observed. Gate A is `blocked`. `operatorApproval` stays `not-issued`.
