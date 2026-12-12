# 0131 · decision · Local pilot runs deleted from the laptop after a file-by-file check of their Trillium copy

- **type:** decision
- **date:** 2026-12-12T15:35-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.8
- **engine:** 0.7.0

Owner, 12-12-2026, asked to remove from the PC the local runs already on Trillium. All 21 problem folders (171 runs) in ~/v4local/runs were compared file by file (path and byte size) with their archives in /scratch/yuvraj17/stratatrace/v4/local_pilots/ (sha256 in SHA256SUMS) and deleted only on a full match: 46 GB freed inside WSL. The single copy is now on Trillium; small pilot logs and the run list remain on the laptop. Replaces the 'keep every local run on this PC' rule of journal 0128 for runs that are verified on Trillium.

**Why:** Owner: 'also remove the runs from local PC that are already transferred on trillium to make space on the PC'.

**Evidence:** ~/v4local/push.log (DELETED lines); Trillium v4/local_pilots/SHA256SUMS
