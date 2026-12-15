# Blueprint 99 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 15** (c 3/3, go 0/3, java 3/3, node 0/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline, calibration): 0 of 20 fired. **Other runs that fired: 0 of 1478**.

Go and Node keep request deadlines in event-loop timers, so their waits end by timeout fault or not; this tool cannot see them (a measured limit). Calibrated on slices cut without sched_switch; the other system calls in them named the processes. 

| run | `wait_timeouts.py` |
|---|---|
| c__fault__r1 | A CLIENT'S WAITS END BY TIMEOUT: thread svc_c of svc_c (pid 1594876) gave up waiting 2000 times in 20 s, 100% of them at a 5 ms timeout (0 before): its timeout is shorter than the answer time |
| c__fault__r2 | A CLIENT'S WAITS END BY TIMEOUT: thread svc_c of svc_c (pid 1644432) gave up waiting 2000 times in 20 s, 100% of them at a 5 ms timeout (0 before): its timeout is shorter than the answer time |
| c__fault__r3 | A CLIENT'S WAITS END BY TIMEOUT: thread svc_c of svc_c (pid 1693947) gave up waiting 1999 times in 20 s, 100% of them at a 5 ms timeout (0 before): its timeout is shorter than the answer time |
| go__fault__r1 | NO TIMEOUT STORM (most: polkitd of polkitd 5 timed-out waits at None ms, 100% the same, 0 before; the bars are 1000 in the slice, 90% at one value up to 1000 ms, x20) |
| go__fault__r2 | NO TIMEOUT STORM (most: polkitd of polkitd 6 timed-out waits at None ms, 100% the same, 6 before; the bars are 1000 in the slice, 90% at one value up to 1000 ms, x20) |
| go__fault__r3 | NO TIMEOUT STORM (most: polkitd of polkitd 7 timed-out waits at None ms, 100% the same, 5 before; the bars are 1000 in the slice, 90% at one value up to 1000 ms, x20) |
| java__fault__r1 | A CLIENT'S WAITS END BY TIMEOUT: thread client of client (pid 1810812) gave up waiting 2000 times in 20 s, 100% of them at a 5 ms timeout (0 before): its timeout is shorter than the answer time |
| java__fault__r2 | A CLIENT'S WAITS END BY TIMEOUT: thread client of client (pid 1860297) gave up waiting 1999 times in 20 s, 100% of them at a 5 ms timeout (0 before): its timeout is shorter than the answer time |
| java__fault__r3 | A CLIENT'S WAITS END BY TIMEOUT: thread client of client (pid 1909829) gave up waiting 2000 times in 20 s, 100% of them at a 5 ms timeout (0 before): its timeout is shorter than the answer time |
| node__fault__r1 | NO TIMEOUT STORM (no short wait timed out in a process seen in the baseline) |
| node__fault__r2 | NO TIMEOUT STORM (most: polkitd of polkitd 7 timed-out waits at None ms, 100% the same, 0 before; the bars are 1000 in the slice, 90% at one value up to 1000 ms, x20) |
| node__fault__r3 | NO TIMEOUT STORM (most: polkitd of polkitd 7 timed-out waits at None ms, 100% the same, 7 before; the bars are 1000 in the slice, 90% at one value up to 1000 ms, x20) |
| python__fault__r1 | A CLIENT'S WAITS END BY TIMEOUT: thread python3 of python3 (pid 1972969) gave up waiting 1999 times in 20 s, 100% of them at a 5 ms timeout (0 before): its timeout is shorter than the answer time |
| python__fault__r2 | A CLIENT'S WAITS END BY TIMEOUT: thread python3 of python3 (pid 2022502) gave up waiting 2000 times in 20 s, 100% of them at a 5 ms timeout (0 before): its timeout is shorter than the answer time |
| python__fault__r3 | A CLIENT'S WAITS END BY TIMEOUT: thread python3 of python3 (pid 2072689) gave up waiting 2000 times in 20 s, 100% of them at a 5 ms timeout (0 before): its timeout is shorter than the answer time |
| c__healthy__r1 | NO TIMEOUT STORM (most: polkitd of polkitd 7 timed-out waits at None ms, 100% the same, 0 before; the bars are 1000 in the slice, 90% at one value up to 1000 ms, x20) |
| go__healthy__r1 | NO TIMEOUT STORM (most: polkitd of polkitd 6 timed-out waits at None ms, 100% the same, 7 before; the bars are 1000 in the slice, 90% at one value up to 1000 ms, x20) |
| java__healthy__r1 | NO TIMEOUT STORM (no short wait timed out in a process seen in the baseline) |
| node__healthy__r1 | NO TIMEOUT STORM (most: polkitd of polkitd 9 timed-out waits at None ms, 100% the same, 0 before; the bars are 1000 in the slice, 90% at one value up to 1000 ms, x20) |
| python__healthy__r1 | NO TIMEOUT STORM (no short wait timed out in a process seen in the baseline) |
