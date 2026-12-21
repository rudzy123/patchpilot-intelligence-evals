# Durable external storage readiness

A later live acquisition must not promote artifacts under age-managed temporary storage. This Session defines the future durable-root predicates and does not create, chmod, move, or modify an external root.

The future parent must sit outside Git, outside sibling repositories, and outside age-managed temporary directories. It must be operator-owned, mode `0700`, and symlink-free, on `ext4` or `xfs`. Child staging and verified paths must be absent. Promotion pairs must share one device. Cleanup must stay inside the attempt root. Capacity must meet the recomputed sealed floor plus one fresh runtime staging copy and the sealed reserve.

The recomputed requirement is `7655573384` bytes: floor `7614409548`, runtime staging `41098300`, reserve `65536`. That value is recomputed from the sealed storage terms. It is not copied from an old free-space observation.

Read-only host inspection found the root filesystem `ext4` on one device, with free space above the recomputed requirement. Age-managed temporary rules remain in force. Inspected system parents are root-owned and are not an operator-owned durable root. Gate C is `awaiting-operator-evidence`. The operator must designate and later create the durable parent. This Session created no root.
