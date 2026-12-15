# T0.5: the old tools (blueprints 1-74) on runs they had never seen

14-12-2026. The sweeps of the old tools were run again; they are resumable, so they swept only the runs without a
result: the 419 runs of the new problems (T0.1 and T0.8) and, for blueprints 1-64, also the 184 runs of v4 batches
3 and 4 (603 runs). Tool only, no agent. Scored with `Blueprint/latency/sweeps/sweep_summary.py` and
`bp65_74_sweep_summary.py`; tables on Trillium in `results/t0_5/sweep_old/` (`s1_32`, `s33_64`, `s4_14`).

Nothing in the old blueprints was changed. Whether to change them is question Q-035.

## What held

- **Blueprint 4 (`svc_mem_cap`) on the oom-kill setting: 15 of 15 fault runs found, 0 of 5 healthy twins fired.**
  The existing blueprint covers the setting collected in T0.1.
- **Blueprints 65-74 fire on none of the 419 new runs.** Their counts on the older runs are as on 10-12-2026
  (65: 4, 66: 9, 70: 43 other runs).
- Blueprint 72 (`wrong_dns`) shows 12 of 15 own runs in the sweep and 15 of 15 in its calibration. This is not new:
  the sweep cuts no `read` events and the Python client's signal needs them (already in its `RESULTS.md`).

## Old tools that fire on the new runs

Counts are runs where the tool printed its "confirmed" line on a run of another problem.

| old tool (blueprint) | runs | problems it fires on | reading (a first reading, not checked run by run) |
|---|---|---|---|
| `call_fanout` (23 `code_n_plus_one`, 50 `code_chatty_calls`) | 80 | stuck_call 29, bad_port 15, stale_lock 15, slow_log_volume 9, wrong_dns 9, mem_high 3 | too loose: it fires when the calls per request change for any reason (here the program stops or fails) |
| `mem_pressure` (4) | 36 | page_cache_stolen 15, mem_high 9, slab_growth 9, swap_thrash 3 | memory look-alikes: reclaim in the group without a hard limit |
| `paced_calls` (55 `code_unbounded_queue`) | 32 | flock_contention 9, slow_network_fs 8, page_cache_stolen 6, ptrace_attached 3, slab_growth 3, audit_overhead 2 | too loose: any slowdown paces the calls |
| `gc_work` (62 `gc_pause`) | 18 | short_timeout 9, trim_storm 6, slab_growth 3 | trim_storm is a real look-alike (memory handed back); the others to check |
| `slow_answers` (53 `slow_query`) | 16 | slow_network_fs 13, compound 3 | answers are slow there; a look-alike one step away |
| `sync_rate` (57 `fsync_storm`) | 15 | audit_overhead 15 | to check (the audit daemon syncs its log) |
| `half_open` (56 `syn_flood`) | 15 | bad_port 15 | to check (connects to a closed port) |
| `gave_up` (61 `retry_storm`) | 15 | short_timeout 15 | likely a true look-alike: the client gives up in both |
| `cpu_newcomer` (2), `proc_spawn` (13) | 15 each | svc_mem_cap oom-kill 15 | real activity: the recipe starts 16 new stress-ng workers |
| `new_errors` (27 `disk_full`) | 15 | inode_full 15 | true look-alike (both are ENOSPC; blueprint 73 tells them apart) |
| `cap_check` (1), `conn_rate` (45) | 15, 12 | compound 15 and 9; short_timeout 3 | expected: compound contains both faults |
| `futex_wait` (11) | 9 | compound 3, poison_message 3, bad_port 2, direct_reclaim 1 | to check |
| `mem_growth` (24 `code_unbounded_cache`) | 9 | slow_memory_leak 6, poison_message 3 | expected look-alike: a leak and an unbounded cache both grow |
| `dep_lag` (3), `crash_restarts` (60), `blk_pressure` (16) | 5, 2, 1 | audit_overhead; inode_full, inotify_limit; audit_overhead | small; to check |

## What it means

- The new problems are a harder test for the old tools than the data they were built on. Three old tools are loose
  (`call_fanout`, `paced_calls`, `mem_pressure`): they detect "something changed" more than their own mechanism.
- Several pairs are true look-alikes at the kernel level and should be named in both blueprints
  (27 and 73; 61 and 99; 24 and 98; 62 and 82).
- For an agent that selects one blueprint, a loose old tool is a risk only when its blueprint is selected for the
  wrong problem; for a sweep-style use (run every tool) it is a false alarm. The selector experiments (RQ3) will
  show how much this costs.
- Fixing the loose tools means changing frozen v1.2 blueprints and re-running their own-family checks and sweeps
  (Q-035).

## What was done after the owner's answer to Q-035 (15-12-2026)

- **`call_fanout` (23, 50): fixed.** New condition MIN_IN_KEPT (the client still receives at least half the requests
  of the baseline). Re-swept on all 1498 runs: blueprint 50 own 5 of 5, other runs 240 -> 0; blueprint 23 other runs
  80 -> 0. No own run lost, no new run fires.
- **Found on the way:** blueprint 23 finds 0 of its 6 own runs with the shared tool (bar 2.0 since 30-11-2026; its
  runs rise 1.45-1.57 times). Not caused by this change. Question Q-036.
- **`paced_calls` (55): not changed.** In its 32 runs the calls really are paced, by a wait of the client's own
  (a lock held 5 ms, file calls of 8-10 ms, reclaim, a tracer); network events cannot tell that from a timer. Named
  as a look-alike in blueprint 55 and its RESULTS.md.
- The other tools in the table above are unchanged (true look-alikes or small counts).

