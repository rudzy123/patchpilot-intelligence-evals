# Historical artifact integrity

Track 12F does not use a host write bit as the pass or fail gate. Historical files are not chmodded, moved, rewritten, or deleted.

The controls are:

1. Payload integrity recomputes and compares retained payload manifests before and after a later acquisition session.
2. Evidence integrity checks seals, journals, receipts, and rejection records against sealed digests.
3. The historical candidate root is not mounted into the acquisition sandbox. A retained runtime is mounted read-only only when reuse is selected.
4. Acquisition and cleanup code have no writable authority over historical roots.
5. Cleanup is confined to the new attempt root's opened directory identity and cannot traverse outside it, including through `..` or a symlink.
6. Host permission bits are an observation. They do not decide the gate.

The sealed policy is [historical-integrity-policy.json](../../candidates/authorization/historical-integrity-policy.json). The route classes are [artifact-route-classes.md](artifact-route-classes.md).
