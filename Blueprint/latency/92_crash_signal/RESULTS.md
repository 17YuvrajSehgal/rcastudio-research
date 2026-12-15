# Blueprint 92 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline, calibration): 0 of 20 fired. **Other runs that fired: 0 of 1478**.


| run | `crash_sig.py` |
|---|---|
| c__fault__r1 | A PROGRAM CRASHES ON ITS OWN FAULT: crashloop_c crashed 9 times in 20 s (SIGSEGV 9; 0 before); crashloop_c was started 9 times in the slice |
| c__fault__r2 | A PROGRAM CRASHES ON ITS OWN FAULT: crashloop_c crashed 10 times in 20 s (SIGSEGV 10; 0 before); crashloop_c was started 10 times in the slice |
| c__fault__r3 | A PROGRAM CRASHES ON ITS OWN FAULT: crashloop_c crashed 10 times in 20 s (SIGSEGV 10; 0 before); crashloop_c was started 10 times in the slice |
| go__fault__r1 | A PROGRAM CRASHES ON ITS OWN FAULT: crashloop_go crashed 24 times in 20 s (SIGABRT 24; 0 before); crashloop_go was started 8 times in the slice |
| go__fault__r2 | A PROGRAM CRASHES ON ITS OWN FAULT: crashloop_go crashed 22 times in 20 s (SIGABRT 22; 0 before); crashloop_go was started 7 times in the slice |
| go__fault__r3 | A PROGRAM CRASHES ON ITS OWN FAULT: crashloop_go crashed 24 times in 20 s (SIGABRT 24; 0 before); crashloop_go was started 8 times in the slice |
| java__fault__r1 | A PROGRAM CRASHES ON ITS OWN FAULT: java crashed 54 times in 20 s (SIGSEGV 54; 0 before); java was started 9 times in the slice |
| java__fault__r2 | A PROGRAM CRASHES ON ITS OWN FAULT: java crashed 54 times in 20 s (SIGSEGV 54; 0 before); java was started 9 times in the slice |
| java__fault__r3 | A PROGRAM CRASHES ON ITS OWN FAULT: java crashed 54 times in 20 s (SIGSEGV 54; 0 before); java was started 9 times in the slice |
| node__fault__r1 | A PROGRAM CRASHES ON ITS OWN FAULT: node crashed 9 times in 20 s (SIGABRT 9; 0 before); node was started 9 times in the slice |
| node__fault__r2 | A PROGRAM CRASHES ON ITS OWN FAULT: node crashed 9 times in 20 s (SIGABRT 9; 0 before); node was started 9 times in the slice |
| node__fault__r3 | A PROGRAM CRASHES ON ITS OWN FAULT: node crashed 9 times in 20 s (SIGABRT 9; 0 before); node was started 9 times in the slice |
| python__fault__r1 | A PROGRAM CRASHES ON ITS OWN FAULT: python3 crashed 10 times in 20 s (SIGABRT 10; 0 before); python3 was started 9 times in the slice |
| python__fault__r2 | A PROGRAM CRASHES ON ITS OWN FAULT: python3 crashed 10 times in 20 s (SIGABRT 10; 0 before); python3 was started 10 times in the slice |
| python__fault__r3 | A PROGRAM CRASHES ON ITS OWN FAULT: python3 crashed 10 times in 20 s (SIGABRT 10; 0 before); python3 was started 10 times in the slice |
| c__healthy__r1 | NO CRASH LOOP (no fatal fault signal in the slice) |
| go__healthy__r1 | NO CRASH LOOP (no fatal fault signal in the slice) |
| java__healthy__r1 | NO CRASH LOOP (no fatal fault signal in the slice) |
| node__healthy__r1 | NO CRASH LOOP (no fatal fault signal in the slice) |
| python__healthy__r1 | NO CRASH LOOP (no fatal fault signal in the slice) |
