# Blueprint 95 results (tool only, 13-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language) and on the other new v4 runs of T0.1 and T0.8 (419 in all). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 3 of 9** (c 2/3, go 0/3, python 1/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline): 0 of 12 fired. Other new runs that fired: 0 of 407.


| run | `call_bursts.py` |
|---|---|
| c__fault__r1 | BACKEND CALLS COME IN STAMPEDES: svc_c (pid 883061) sent 4 bursts in 20 s, up to 362 calls in a second against a median of 24; before, at most 0 a second |
| c__fault__r2 | BACKEND CALLS COME IN STAMPEDES: svc_c (pid 895821) sent 4 bursts in 20 s, up to 362 calls in a second against a median of 26; before, at most 0 a second |
| c__fault__r3 | NO CALL BURSTS (most: svc_c (pid 908513) 0 bursts, peak 300/s, median 32/s, baseline peak 0/s; the bars are 3 bursts of 100+ calls and x10 the median, baseline peak under 20% of the burst) |
| go__fault__r1 | NO CALL BURSTS (most: python3 (pid 933599) 0 bursts, peak 34/s, median 32/s, baseline peak 34/s; the bars are 3 bursts of 100+ calls and x10 the median, baseline peak under 20% of the burst) |
| go__fault__r2 | NO CALL BURSTS (most: python3 (pid 946347) 0 bursts, peak 34/s, median 34/s, baseline peak 34/s; the bars are 3 bursts of 100+ calls and x10 the median, baseline peak under 20% of the burst) |
| go__fault__r3 | NO CALL BURSTS (most: python3 (pid 959080) 0 bursts, peak 34/s, median 34/s, baseline peak 34/s; the bars are 3 bursts of 100+ calls and x10 the median, baseline peak under 20% of the burst) |
| python__fault__r1 | BACKEND CALLS COME IN STAMPEDES: python3 (pid 984751) sent 4 bursts in 20 s, up to 422 calls in a second against a median of 16; before, at most 0 a second |
| python__fault__r2 | NO CALL BURSTS (most: python3 (pid 997403) 0 bursts, peak 296/s, median 40/s, baseline peak 0/s; the bars are 3 bursts of 100+ calls and x10 the median, baseline peak under 20% of the burst) |
| python__fault__r3 | NO CALL BURSTS (most: python3 (pid 1010122) 0 bursts, peak 346/s, median 66/s, baseline peak 0/s; the bars are 3 bursts of 100+ calls and x10 the median, baseline peak under 20% of the burst) |
| c__healthy__r1 | NO CALL BURSTS (most: python3 (pid 921063) 0 bursts, peak 34/s, median 32/s, baseline peak 34/s; the bars are 3 bursts of 100+ calls and x10 the median, baseline peak under 20% of the burst) |
| go__healthy__r1 | NO CALL BURSTS (most: python3 (pid 971776) 0 bursts, peak 34/s, median 34/s, baseline peak 34/s; the bars are 3 bursts of 100+ calls and x10 the median, baseline peak under 20% of the burst) |
| python__healthy__r1 | NO CALL BURSTS (most: python3 (pid 1023254) 0 bursts, peak 34/s, median 32/s, baseline peak 34/s; the bars are 3 bursts of 100+ calls and x10 the median, baseline peak under 20% of the burst) |
