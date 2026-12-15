# Blueprint 55 results (tool only, 28-11-2026)

Tested on the Trillium login node, 28-11-2026, on the 70 runs of groups 5 to 8 (14 families, 5 runs each). Every tool was run on all 70 runs and reversed (baseline as suspect). Slices in `work/v3bp_g567/` on Trillium. NOT yet run on the earlier runs (needs a SLURM job). Slices: 20 s of `net_dev_queue` from 30 s before the injection and from 40 s after it.

| run | `paced_calls.py` on `code_unbounded_queue` (the front-end, 172.18.0.5, to the catalogue, port 80) |
|---|---|
| r1 | 3,746 calls; 18% of the gaps are 8.0 to 11.0 ms, 4% before |
| r2 | 3,954 calls; 20%, 5% before |
| r3 | 3,991 calls; 20%, 4% before |
| r4 | 3,924 calls; 19%, 5% before |
| r5 | 3,858 calls; 17%, 4% before |

Quiet on the other 65 runs; reversed quiet in all 70. The nearest elsewhere: the load generator's
own calls (24-25% of gaps near 4.5 ms, 21% before).

From the collection's check: the front-end's p50 rose from about 65-74 ms to about 147 ms in all 5 runs.

History: the bars (12% of the gaps in one band, 3 times the baseline) were set after looking at
runs 1 and 2. The first 70-run test then missed r2 (the tool had taken an ephemeral port for a
server) and fired once reversed (traefik to the front-end: busy traffic, most gaps 1-4 ms). Two
changes: the server is the side with a port below 32768, and the clock is looked for from 4 ms
and must be a bump (twice the count 3 ms below it).

## On all 895 runs

From the re-test after the sweep's fixes (01-12-2026): `paced_calls.py` on 895 runs (v2, v3 and v4), with slices cut as the sweep job does (`Blueprint/latency/sweeps/`); every verdict is in `sweeps/results/`.

Own fault runs found: sockshop 5 of 5. Healthy twins and normal runs that fired: 1. Other problems' runs that fired: 11 (mem_cap 4, rt_hog 4, code_spin_loop 2, slow_reader 1).

Why the 11 fire: the v4 test client paces its 4 workers with a timer; when they fall in step (after a fault, and once in a healthy twin) its calls really leave on a clock.

Changes made to the tool after the sweep, and why, are in its header and in `sweeps/results/FIXES.md`.

## Sweep of the 603 runs added since (14-12-2026, T0.5)

Tool unchanged. On the runs of v4 batches 3-5 and T0.8 it fired on **32 runs of 7 other problems**: flock_contention 9,
slow_network_fs 8, page_cache_stolen 6, ptrace_attached 3, slab_growth 3, audit_overhead 2, direct_reclaim 1. In all
of them the test client is held up by a steady wait of its own between two calls (a file lock held 5 ms, file calls of
8-10 ms, memory reclaim, a tracer), so the gaps between its calls gather at one length: for example flock_contention
C run 1, 100% of the gaps at 4-7 ms (0% before); slow_network_fs C run 1, 44% at 8-11 ms. The answers stay fast, so
the closed-loop guard (MIN_HOLD) does not apply. From network events this is the same picture as a timer. The bars
were not changed (a bar that removed these runs would be fitted to them); the look-alike is named in the blueprint.
Table: `research-docs/docs/t0_5-old-tools-on-new-runs.md`; verdicts on Trillium `results/t0_5/sweep_old/s33_64_verdicts.csv`.

