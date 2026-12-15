# Blueprint 85 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration): 0 of 12 fired. **Other runs that fired: 0 of 1486**.


| run | `flock_wait.py` |
|---|---|
| c__fault__r1 | WORKERS QUEUE FOR A FILE LOCK: svc_c (pid 219532) waited 51.5 s in 7314 flock calls in 20 s, 7.0 ms each (0.21 ms before, 16000 calls) |
| c__fault__r2 | WORKERS QUEUE FOR A FILE LOCK: svc_c (pid 232588) waited 51.7 s in 7242 flock calls in 20 s, 7.1 ms each (0.24 ms before, 16000 calls) |
| c__fault__r3 | WORKERS QUEUE FOR A FILE LOCK: svc_c (pid 245498) waited 51.6 s in 7293 flock calls in 20 s, 7.1 ms each (0.20 ms before, 16000 calls) |
| go__fault__r1 | WORKERS QUEUE FOR A FILE LOCK: svc_go (pid 271526) waited 50.4 s in 7272 flock calls in 20 s, 6.9 ms each (0.15 ms before, 16003 calls) |
| go__fault__r2 | WORKERS QUEUE FOR A FILE LOCK: svc_go (pid 284759) waited 50.4 s in 7276 flock calls in 20 s, 6.9 ms each (0.15 ms before, 16005 calls) |
| go__fault__r3 | WORKERS QUEUE FOR A FILE LOCK: svc_go (pid 298053) waited 50.4 s in 7274 flock calls in 20 s, 6.9 ms each (0.15 ms before, 16001 calls) |
| python__fault__r1 | WORKERS QUEUE FOR A FILE LOCK: python3 (pid 324510) waited 51.7 s in 7295 flock calls in 20 s, 7.1 ms each (0.01 ms before, 16000 calls) |
| python__fault__r2 | WORKERS QUEUE FOR A FILE LOCK: python3 (pid 337635) waited 51.6 s in 7308 flock calls in 20 s, 7.1 ms each (0.11 ms before, 16000 calls) |
| python__fault__r3 | WORKERS QUEUE FOR A FILE LOCK: python3 (pid 350803) waited 51.6 s in 7317 flock calls in 20 s, 7.0 ms each (0.06 ms before, 16000 calls) |
| c__healthy__r1 | NO FILE-LOCK QUEUE (most: svc_c (pid 258452) 16000 flock calls at 0.18 ms, 0.180 ms before; the bars are 100 calls, 2 ms mean, x5 the baseline) |
| go__healthy__r1 | NO FILE-LOCK QUEUE (most: svc_go (pid 311284) 16004 flock calls at 0.15 ms, 0.155 ms before; the bars are 100 calls, 2 ms mean, x5 the baseline) |
| python__healthy__r1 | NO FILE-LOCK QUEUE (most: python3 (pid 364002) 16000 flock calls at 0.08 ms, 0.080 ms before; the bars are 100 calls, 2 ms mean, x5 the baseline) |
