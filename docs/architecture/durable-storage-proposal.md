# Durable artifact-storage proposal

`/srv/patchpilot-evals-artifacts` is a proposal. It is not an approved or created root. This Session did not create, chmod, move, or delete an external root.

Read-only inspection found parent `/srv` on `ext4` device `64513`, root-owned mode `0755`, symlink-free, and empty of unrelated contents. The proposed child path was absent. The parent tmpfiles rule creates `/srv` and does not age it. Observed free bytes were above the recomputed floor `7655573384`.

A later operator-only setup, after explicit approval outside Cursor, may create an operator-owned mode `0700` root. Cursor may then perform read-only post-setup checks. Until that setup occurs, Gate C is `awaiting-operator-action`.
