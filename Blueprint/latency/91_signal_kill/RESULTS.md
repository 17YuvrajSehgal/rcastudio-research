# Blueprint 91 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline, calibration): 0 of 20 fired. **Other runs that fired: 0 of 1478**.


| run | `killed_by.py` |
|---|---|
| c__fault__r1 | A PROGRAM IS KILLED BY ANOTHER PROCESS: crashloop_c got 19 fatal signals in 20 s (0 before), sent by bash (19 of them); crashloop_c was started 20 times in the slice |
| c__fault__r2 | A PROGRAM IS KILLED BY ANOTHER PROCESS: crashloop_c got 20 fatal signals in 20 s (0 before), sent by bash (20 of them); crashloop_c was started 20 times in the slice |
| c__fault__r3 | A PROGRAM IS KILLED BY ANOTHER PROCESS: crashloop_c got 20 fatal signals in 20 s (0 before), sent by bash (20 of them); crashloop_c was started 19 times in the slice |
| go__fault__r1 | A PROGRAM IS KILLED BY ANOTHER PROCESS: crashloop_go got 20 fatal signals in 20 s (0 before), sent by bash (20 of them); crashloop_go was started 20 times in the slice |
| go__fault__r2 | A PROGRAM IS KILLED BY ANOTHER PROCESS: crashloop_go got 20 fatal signals in 20 s (0 before), sent by bash (20 of them); crashloop_go was started 20 times in the slice |
| go__fault__r3 | A PROGRAM IS KILLED BY ANOTHER PROCESS: crashloop_go got 20 fatal signals in 20 s (0 before), sent by bash (20 of them); crashloop_go was started 20 times in the slice |
| java__fault__r1 | A PROGRAM IS KILLED BY ANOTHER PROCESS: java got 20 fatal signals in 20 s (0 before), sent by bash (20 of them); java was started 20 times in the slice |
| java__fault__r2 | A PROGRAM IS KILLED BY ANOTHER PROCESS: java got 19 fatal signals in 20 s (0 before), sent by bash (19 of them); java was started 19 times in the slice |
| java__fault__r3 | A PROGRAM IS KILLED BY ANOTHER PROCESS: java got 19 fatal signals in 20 s (0 before), sent by bash (19 of them); java was started 20 times in the slice |
| node__fault__r1 | A PROGRAM IS KILLED BY ANOTHER PROCESS: node got 20 fatal signals in 20 s (0 before), sent by bash (20 of them); node was started 20 times in the slice |
| node__fault__r2 | A PROGRAM IS KILLED BY ANOTHER PROCESS: node got 19 fatal signals in 20 s (0 before), sent by bash (19 of them); node was started 20 times in the slice |
| node__fault__r3 | A PROGRAM IS KILLED BY ANOTHER PROCESS: node got 20 fatal signals in 20 s (0 before), sent by bash (20 of them); node was started 19 times in the slice |
| python__fault__r1 | A PROGRAM IS KILLED BY ANOTHER PROCESS: python3 got 20 fatal signals in 20 s (0 before), sent by bash (20 of them); python3 was started 19 times in the slice |
| python__fault__r2 | A PROGRAM IS KILLED BY ANOTHER PROCESS: python3 got 19 fatal signals in 20 s (0 before), sent by bash (19 of them); python3 was started 19 times in the slice |
| python__fault__r3 | A PROGRAM IS KILLED BY ANOTHER PROCESS: python3 got 19 fatal signals in 20 s (0 before), sent by bash (19 of them); python3 was started 19 times in the slice |
| c__healthy__r1 | NO PROGRAM KILLED BY ANOTHER PROCESS (no fatal signal sent by one process to another) |
| go__healthy__r1 | NO PROGRAM KILLED BY ANOTHER PROCESS (no fatal signal sent by one process to another) |
| java__healthy__r1 | NO PROGRAM KILLED BY ANOTHER PROCESS (no fatal signal sent by one process to another) |
| node__healthy__r1 | NO PROGRAM KILLED BY ANOTHER PROCESS (no fatal signal sent by one process to another) |
| python__healthy__r1 | NO PROGRAM KILLED BY ANOTHER PROCESS (no fatal signal sent by one process to another) |
