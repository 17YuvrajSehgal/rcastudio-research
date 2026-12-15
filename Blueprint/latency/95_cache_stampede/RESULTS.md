# Blueprint 95 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 8 of 9** (c 3/3, go 2/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration, before the post-sweep change): 0 of 12 fired. **Other runs that fired: 1 of 1486** (conn_pool_exhaustion 1).

Go fault run 3 is missed: its steady socket writes (median 135 a second) make its bursts only x2.8 the median; not tuned further, a looser bar would fit this one run. 

| run | `call_bursts.py` |
|---|---|
| c__fault__r1 | BACKEND CALLS COME IN STAMPEDES: svc_c (pid 883061) sent 8 bursts in 20 s, up to 362 calls in a second against a median of 24; before, at most 0 a second |
| c__fault__r2 | BACKEND CALLS COME IN STAMPEDES: svc_c (pid 895821) sent 8 bursts in 20 s, up to 362 calls in a second against a median of 26; before, at most 0 a second |
| c__fault__r3 | BACKEND CALLS COME IN STAMPEDES: svc_c (pid 908513) sent 8 bursts in 20 s, up to 300 calls in a second against a median of 32; before, at most 0 a second |
| go__fault__r1 | BACKEND CALLS COME IN STAMPEDES: svc_go (pid 933716) sent 4 bursts in 20 s, up to 542 calls in a second against a median of 84; before, at most 80 a second |
| go__fault__r2 | BACKEND CALLS COME IN STAMPEDES: svc_go (pid 946409) sent 4 bursts in 20 s, up to 501 calls in a second against a median of 83; before, at most 66 a second |
| go__fault__r3 | NO CALL BURSTS (most: svc_go (pid 959143) 0 bursts, peak 377/s, median 135/s, baseline peak 82/s; the bars are 3 bursts of 100+ calls and x3 the median, baseline peak under 20% of the burst) |
| python__fault__r1 | BACKEND CALLS COME IN STAMPEDES: python3 (pid 984751) sent 6 bursts in 20 s, up to 422 calls in a second against a median of 16; before, at most 0 a second |
| python__fault__r2 | BACKEND CALLS COME IN STAMPEDES: python3 (pid 997403) sent 8 bursts in 20 s, up to 296 calls in a second against a median of 40; before, at most 0 a second |
| python__fault__r3 | BACKEND CALLS COME IN STAMPEDES: python3 (pid 1010122) sent 4 bursts in 20 s, up to 346 calls in a second against a median of 66; before, at most 0 a second |
| c__healthy__r1 | NO CALL BURSTS (most: python3 (pid 921063) 0 bursts, peak 34/s, median 32/s, baseline peak 34/s; the bars are 3 bursts of 100+ calls and x3 the median, baseline peak under 20% of the burst) |
| go__healthy__r1 | NO CALL BURSTS (most: svc_go (pid 971853) 0 bursts, peak 68/s, median 62/s, baseline peak 80/s; the bars are 3 bursts of 100+ calls and x3 the median, baseline peak under 20% of the burst) |
| python__healthy__r1 | NO CALL BURSTS (most: polkitd (pid 1140) 0 bursts, peak 41/s, median 0/s, baseline peak 22/s; the bars are 3 bursts of 100+ calls and x3 the median, baseline peak under 20% of the burst) |

Other runs that fired in the sweep (1); each is a look-alike in the blueprint or a reason in the tool's header:

| run | problem | verdict |
|---|---|---|
| conn_pool_exhaustion__trainticket__aggressive-steady__fault__r5 | conn_pool_exhaustion | BACKEND CALLS COME IN STAMPEDES: connection (pid 24842) sent 3 bursts in 20 s, up to 1802 calls in a second against a median of 0; before, at most 23 a second |
