# 0153 · note · Literature r2 complete (9 of 9 read); threshold method written as a proposal

- **type:** note
- **date:** 2026-12-16T12:47-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.5
- **engine:** 0.7.0

Read and noted: Siffer 2017 SPOT (P-281; needs about 1000 samples, fails with few peaks, iid and stationary only: not usable at our sample size), Lyu 2021 (P-286; random splits overstate AUC 0.98 vs 0.94 time-ordered; supports the after-freeze held-out set; split by campaign and date), Alves 2010 (P-288; thresholds as quantiles of a pooled curve with equal weight per system; in-sample validation only). Proposal written: research-docs/docs/threshold-method.md - constants in four classes (mechanism, evidence floor, relative, calibrated absolute); class C bars from a fixed rule on per-run healthy values with equal weight per environment and a stated 1/(n+1) bound; tools print their measured value (margin, AUROC, x0.5/x2 sensitivity); time-ordered, leave-one-environment-out and unseen-machine evaluation; library-wide false alarms; easy-data check and simple-rule baseline; deterministic site calibration script. It widens T0.9 and needs a plan unlock and G2.

**Why:** Q-037 option A.

**Evidence:** research-docs/docs/threshold-method.md; research-docs/notes/{siffer-2017-spot,lyu-2021-data-splitting-aiops,alves-2010-metric-thresholds-benchmark}.md
