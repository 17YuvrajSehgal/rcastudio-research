# How the tools' thresholds are set and defended (proposal for T0.9, Q-037 option A)

16-12-2026. A proposal, not yet in the plan. It widens T0.9; it needs `unlock plan` and G2.
Sources: nine papers read for this (notes in `research-docs/notes/`), and what the T0.5 sweeps showed.

## The problem

Each blueprint's tool has fixed numbers. A reviewer can say they are fitted to our runs and will fail on other
services, machines or workloads. We saw both sides ourselves: bars set from the mechanism held (17 of 25 new tools
had no false alarm on 1,498 runs); a bar fitted to data broke when the data grew (blueprint 23: 1.35 times).
The agent must not choose the numbers: that adds randomness and would be a separate research problem.

## What the literature says (page numbers in the notes)

| Point | Source | Consequence for us |
|---|---|---|
| Static thresholds do not transfer across systems and workloads; the best of 7,776 hand-tuned settings failed in 11 of 18 other workloads; bars go stale | Lu et al., NSDI 2025 | fixed bars need a per-site step, and a rule for when to redo it |
| Rule-based performance detectors "cannot avoid thresholds", and small changes flip the result | Arcelli et al. 2013 | report sensitivity for every bar |
| Thresholds can be derived by a fixed rule from a reference set; each system weighted equally | Alves et al. 2010; Avritzer et al. 2021 (mean + 3 SD of a no-load baseline) | precedent for a rule; neither validates on held-out data: that is what we add |
| A bar at a quantile of healthy values is a known test with a guarantee, but only on average, never below 1/(n+1), and only for independent samples | Bates et al. 2023; Umsonst et al. 2022 | with tens of healthy runs we cannot promise strict rates; calibrate on runs, not on windows of one run |
| Extreme-value thresholds (SPOT) can go beyond the largest healthy value, but need about 1,000 samples and fail "because of a lack of peaks" with few | Siffer et al. 2017 | not usable at our sample size; cite it and say why |
| About 100 tests on one run is a multiple-testing problem | Bates et al. 2023 | report the false-alarm rate of the whole library, not only per tool |
| Scores on data mixed across time are optimistic (AUC 0.98 random split vs 0.94 time-ordered) | Lyu et al. 2021 | split by campaign and date; held-out data collected after the freeze |
| Simple threshold rules match published RCA models on 11 public datasets, because most cases are easy | Fang et al., FSE 2026 | add an "is our data easy" check and a simple-rule baseline |

Not found (after a search without DBLP): a top-venue paper that tests rule-based kernel or trace diagnosis on a
left-out system. To be checked again before we claim it as a gap.

## The method

### 1. Every constant gets a class, written in the tool

| Class | What it is | Example | How it is defended |
|---|---|---|---|
| **M: mechanism constant** | a fact of Linux or of the fault's definition | error -28, signal 9, vector 3 = NET_RX, "a text line is 16+ bytes" | by its source (kernel, man page); no data involved |
| **F: minimum-evidence floor** | "enough events to judge" | "at least 20 failures in 20 s", "100 timers" | stated per second and, where load-dependent, per request or per CPU; sensitivity test |
| **R: relative bar** | a ratio to the run's own baseline slice | "5 times the baseline mean", "at most 20% of the rise" | already self-calibrating; margin and sensitivity |
| **C: calibrated absolute bar** | a number in real units that depends on the system | "mean write time 20 ms", "p90 lateness 10 ms", "1 s of softirq on one CPU" | rule below; this is the class a reviewer attacks |

Rule in METHOD.md: a new tool may use a class C bar only with a written reason why a relative bar or a mechanism
constant cannot do the job.

### 2. Class C bars come from a rule, not from a person

- **Value:** the bar is a fixed function of the healthy distribution of the tool's measured value: the largest
  healthy value times a stated margin, or a stated quantile where the number of healthy runs allows it.
- **Unit of calibration:** one value per run (not per window), so samples are independent (Umsonst).
- **Weighting:** every run counts once within its environment, every environment counts once (Alves), after
  checking that the environments' distributions are comparable; if they are not, the bar is per environment.
- **What we may claim:** with n healthy runs the reported false-alarm bound is 1/(n+1) at best (Bates). We state n
  and that bound per tool, and never a stricter number.
- **Where the mechanism gives the bar** (for example timer slack: the default is 50 microseconds, a bar of 10 ms is
  200 times that), the mechanism reason stays, and the healthy data is used as a check, not as the source.

### 3. Tools report their measured value

Every tool prints, besides the VERDICT line, one machine-readable line with the measured value(s) the verdict
used. No verdict logic changes. From it we compute, per blueprint:

- **separation margin:** lowest value on its own fault runs divided by the highest value on all other runs;
- **AUROC** of the value (fault vs not), which does not depend on any bar;
- **sensitivity:** verdicts with every F and C bar at 0.5 and 2 times its value; we report how many change.

### 4. Evaluation that answers "is it overfitted?"

- **Time-ordered:** bars are frozen, then the held-out set is collected (T0.6, already planned). Development and
  held-out numbers are reported side by side, with their gap (Lyu).
- **Leave-one-environment-out:** class C bars are re-derived without one environment (Sock Shop, Train Ticket,
  v4 programs) and tested on it.
- **Unseen machine shape:** the T0.9 portability set and the T0.6 held-out set (already planned).
- **Library-wide false alarms:** runs where ANY tool fires wrongly, not only per tool (Bates).
- **Is our data easy?** the share of runs where one obvious signal already names the fault, and a simple-rule
  baseline (largest change against baseline), as Fang et al. do.

### 5. Site calibration, a deterministic script

`calibrate_site.py <healthy traces of the site>` runs every tool on the site's own healthy traces, applies rule 2
and writes `site_profile.json` (the class C bars for that site, with n and the bound it supports). The tools read
the profile when it exists and their shipped defaults when it does not. Same input, same output: no agent choice.
We report two conditions: shipped bars, and bars after site calibration. The profile is redone when the workload or
the machine changes (Lu: bars go stale).

## What this costs

- All 100 tools get the value line and class labels (small, mechanical change; the verdicts must stay identical,
  checked by re-running the sweeps).
- Class C bars that move under rule 2 need their own-run check and the full sweep again (a job of about 1 hour).
- Healthy runs per environment are few (tens): the claims in rule 2 will be modest and stated as such.
- T0.9 grows from "machine size" to "threshold method + machine size".

## What we do not claim

- No statistical guarantee on false alarms beyond 1/(n+1).
- No claim that shipped bars work everywhere: the claim is that the method to set them is fixed, repeatable and
  tested on environments and machines not used to set them.
