# 0152 · note · Literature r2: 6 of the core 9 read; what they change in the threshold method

- **type:** note
- **date:** 2026-12-16T12:31-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.5
- **engine:** 0.7.0

Read fully, notes in research-docs/notes/: Fang 2026 (P-283), Lu 2025 NSDI (P-284), Bates 2023 (P-285), Arcelli 2013/2014 (P-287), Avritzer 2021 (P-302), Umsonst 2022 (P-311). Waiting for a manual download: SPOT (P-281), Lyu 2021 (P-286), Alves 2010 (P-288). Main points for the method (page numbers in the notes): (1) a bar at a quantile of healthy values is a split conformal test; its false-alarm rate holds on average and cannot be claimed below 1/(n+1) for n healthy samples (Bates); a 95% quantile within 1 point needs about 2,180 independent samples (Umsonst): our healthy-run counts are far smaller, so the method must state what our n can promise. (2) Samples must be independent: windows of one trace are not (Umsonst: 34.1% of thresholds missed instead of 5%): calibrate on runs. (3) About 100 tools on one run is a multiple-testing problem (Bates). (4) Static thresholds do not transfer across systems or workloads, and bars go stale (Lu); a bound from healthy data alone can detect nothing when the fault leaves the healthy range. (5) Simple threshold rules match published RCA models on easy benchmarks (Fang): a rule baseline and an 'is our data too easy' check are expected. (6) Prior performance-antipattern work admits thresholds cannot be avoided and are sensitive (Arcelli), or sets them by mean + 3 SD of a no-load baseline with no accuracy evaluation (Avritzer): our (c)-(e) fill a stated gap.

**Why:** Q-037 option A: the method must cite established practice and answer its criticism.

**Evidence:** research-docs/notes/{fang-2026,lu-2025,bates-2023,arcelli-2014,avritzer-2021,umsonst-2022}*.md
