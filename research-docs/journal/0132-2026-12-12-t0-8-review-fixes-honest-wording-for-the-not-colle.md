# 0132 · deviation · T0.8 review fixes: honest wording for the not-collected families

- **type:** deviation
- **date:** 2026-12-12T23:24-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.8
- **engine:** 0.7.0

Critic (PASS WITH FIXES, 13-12-2026). Fixed in the fault catalog 2026-12-13 amendment, t0_8-status.md, CANDIDATE-PROBLEMS.md, problems.csv: (1) B6 recorded as not tested in its registered form, question Q-032; (2) D7 reason corrected to the 25-11 source (whole host stopped; no SSH claim; v4 namespace design not piloted); (3) H5 'by design decision, not measured' (Q-017 open); (4) J1 cause not measured, one kernel only, fallback check not used; (5) re-scored vs new pilots told apart per family, J3 check change labelled; (6) event check: every run passed the full profile check, per-prediction events checked at T0.5 instead of a separate short trace (a departure from the registered method); (7) H1 0.23-0.33, J7 9-29, J4 89 stalls sourced to meta/injection.txt. Smaller: B7 passes 0->1 (no floor) stated; J4 called a calibration failure; E2 'covered by design'; summary.md hand edits stated; GCP gate run replaced a separate GCP pilot; J1 comment fixed; both VMs shown same shape. Not changed: no floor added to B7/J7/J9 after collection (would be a post-hoc check change).

**Why:** Done-when asks for blocked families with a measured reason; several reasons were argued, not measured, and some numbers did not match validity.csv.

**Evidence:** fault_catalog.md section 7 (2026-12-13); research-docs/docs/t0_8-status.md; Blueprint/eval/t0_8/
