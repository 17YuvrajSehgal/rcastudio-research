# 0142 · note · T0.5 progress: 25 tools written (75-99), calibration running

- **type:** note
- **date:** 2026-12-13T00:53-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.5
- **engine:** 0.7.0

First look of all 25 (research-docs/docs/t0_5-firstlook.md); slices cut for the 419 new runs (login node, 524 GB); one decision tool per problem with bars set from the mechanism before any labelled run. Calibrated so far: 75 9/9, 76 12/12, 77 9/9, 78 12/15 (Node misses: Ubuntu's libuv sends file operations through io_uring and the profile has no io_uring events), 79 6/6, 80 15/15; all with 0 healthy twins, 0 reversed, 0 other runs firing. Design facts found: dm-delay sits above the block request layer (block times do not show C6); stuck calls need a long slice (entries without exits); Go/Node keep request deadlines in event-loop timers, so 99 cannot see them; tool 87 limited to namespace calls so C6 does not fire it; tool 83 stands aside on OOM kills (blueprint 4).

**Why:** Progress record for T0.5 (plan v6).

**Evidence:** Blueprint/latency/75_*..99_*/tools; /scratch/yuvraj17/stratatrace/results/t0_5/calib/
