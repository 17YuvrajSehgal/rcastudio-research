# Blueprint 75 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration): 0 of 12 fired. **Other runs that fired: 0 of 1486**.


| run | `sem_fail.py` |
|---|---|
| c__fault__r1 | SEMAPHORE SETS ARE USED UP: svc_c (pid 873887) had 800 of 800 semget calls fail with ENOSPC in 20 s (0 before, of 800) |
| c__fault__r2 | SEMAPHORE SETS ARE USED UP: svc_c (pid 887415) had 800 of 800 semget calls fail with ENOSPC in 20 s (0 before, of 800) |
| c__fault__r3 | SEMAPHORE SETS ARE USED UP: svc_c (pid 900900) had 800 of 800 semget calls fail with ENOSPC in 20 s (0 before, of 800) |
| go__fault__r1 | SEMAPHORE SETS ARE USED UP: svc_go (pid 927874) had 800 of 800 semget calls fail with ENOSPC in 20 s (0 before, of 800) |
| go__fault__r2 | SEMAPHORE SETS ARE USED UP: svc_go (pid 941424) had 800 of 800 semget calls fail with ENOSPC in 20 s (0 before, of 800) |
| go__fault__r3 | SEMAPHORE SETS ARE USED UP: svc_go (pid 954987) had 800 of 800 semget calls fail with ENOSPC in 20 s (0 before, of 800) |
| python__fault__r1 | SEMAPHORE SETS ARE USED UP: python3 (pid 981986) had 800 of 800 semget calls fail with ENOSPC in 20 s (0 before, of 800) |
| python__fault__r2 | SEMAPHORE SETS ARE USED UP: python3 (pid 995909) had 800 of 800 semget calls fail with ENOSPC in 20 s (0 before, of 800) |
| python__fault__r3 | SEMAPHORE SETS ARE USED UP: python3 (pid 1009621) had 800 of 800 semget calls fail with ENOSPC in 20 s (0 before, of 800) |
| c__healthy__r1 | NO SEMAPHORE LIMIT HIT (most: svc_c (pid 914409) 0 failures with ENOSPC, 0 before; the bars are 20 in the slice and at most 2 before) |
| go__healthy__r1 | NO SEMAPHORE LIMIT HIT (most: svc_go (pid 968497) 0 failures with ENOSPC, 0 before; the bars are 20 in the slice and at most 2 before) |
| python__healthy__r1 | NO SEMAPHORE LIMIT HIT (most: python3 (pid 1023409) 0 failures with ENOSPC, 0 before; the bars are 20 in the slice and at most 2 before) |
