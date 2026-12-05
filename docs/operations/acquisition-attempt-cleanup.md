# Acquisition attempt cleanup

Cleanup authority is the exact attempt root. It may remove rejected or incomplete files inside that root after the root is confirmed to be mode `0700`, not a symlink, and outside this repository. A symlink, a path that resolves outside the root, or a path that meets a preserved historical artifact aborts the cleanup and deletes nothing.

Cleanup must not delete historical candidate artifacts, verified runtime artifacts, promoted candidate data, committed evidence, or files outside the attempt root. A free-space shortfall does not authorize that deletion. It requires a separate cleanup Session.

The template is [acquisition-cleanup-template.json](../../candidates/templates/acquisition-cleanup-template.json). `cleanupPerformed` stays false. The historical cleanup boundary is [artifact-cleanup.md](artifact-cleanup.md). The plan is [smollm3-controlled-acquisition.md](../architecture/smollm3-controlled-acquisition.md).
