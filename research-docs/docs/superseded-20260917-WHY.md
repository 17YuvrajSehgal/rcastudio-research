# Why the September v2 runs were retired (copy of attic/superseded-20260917/WHY.md)

The retired runs were DELETED from Trillium on 13-12-2026 (owner's decision, to free space; about 1.7 TB with the 16
no-memcg runs of 29-10-2026). This file is the record of why they were retired. The replacements are in the dataset.

---

# Superseded 17 September 2026

Replaced by runs collected 15-16 Sept 2026 on `stratatrace-ss`, which live in
`v2/sockshop-recollected-20260915/` (12 archives, 156.4 GB, all verified).

MOVED, NOT DELETED. These are the evidence for CAMPAIGN-ISSUES 17 and 21, and for the
before/after comparison in `progress-notes/15-09-2026/decisions.md`.

## Why each family was retired

| family | reason |
|---|---|
| the five `code_*` families | CONTAMINATED: the recipe restarted the container inside the baseline window, so baseline TCP retransmission read 34.7-79.9% instead of ~0%. Every baseline-relative number is wrong. |
| `anomaly_net` | CONTAMINATED: 3 of 8 had netem applied BEFORE the incident stamp, putting packet loss in the baseline. The replacements measure baseline median retransmission 0%. |
| `dns_delay` | r4's injection did not take - EMFILE exactly 0, DNS rate flat. The new 5 are consistent. |
| `fd_exhaustion` | NOT contaminated. Retired only because a complete verified replacement exists and leaving both invites mixing. See the note below. |
| `lock_contention` | NOT contaminated. Replacement is strictly better: 2/5 confirmed -> 5/5. |
| `deadlock` | NOT contaminated. Replacement is strictly better: 4/5 confirmed -> 5/5. |

## `fd_exhaustion` - read this before using either copy

The injection has NEVER failed, in any run, old or new: `target_pid_survived_window: false` in
all ten. The prlimit caps RLIMIT_NOFILE to about half the descriptors in use and the front-end
dies. What fails is the canonical metric target - `container_file_descriptors` with
`direction: decrease` - because when the process dies its supervisor respawns it WITHOUT the
per-process limit, so the container's descriptor count CLIMBS (98 -> 446 -> 560 on the new r1).
Both copies are valid injections with a broken metric check, like `tt_svc_cpu_cap` and
`tt_slow_db`. Fixing the target and re-scoring is the open work.

## The derived packs here are stale

`packs/` was computed from the retired runs. Rebuild from the replacements; do not reuse these.

## Added 18 September 2026 - Train Ticket `error_storm` and `svc_net`

Superseded by runs collected 17 Sept, in `v2/trainticket-recollected-20260917/`.

- `error_storm` (8): the re-collection produced 7 borderline + 1 unconfirmed, ZERO confirmed, so
  the weakness is reproducible and the TARGET was fixed instead (CAMPAIGN-ISSUES 24). The fault
  is plain in the logs - 462 "Communications link failure", 1078 SQLException, first line at the
  injection boundary, against 0 in a control run.
- `svc_net` (5): 4 of 5 originals contained NO packet loss - nothing was flowing for netem to
  drop. The replacements measure 51.9-61.8% retransmission against a 0% baseline
  (CAMPAIGN-ISSUES 25).

Kept because they are the before/after evidence for both issues.
