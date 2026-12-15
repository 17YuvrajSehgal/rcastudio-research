# Blueprint 83 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration): 0 of 12 fired. **Other runs that fired: 27 of 1486** (mem_cap 15; page_cache_stolen 9; swap_thrash 3).


| run | `memcg_throttle.py` |
|---|---|
| c__fault__r1 | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_c (pid 11254) reclaimed its group's memory 18377 times in 20 s, 0.3 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| c__fault__r2 | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_c (pid 24934) reclaimed its group's memory 18071 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| c__fault__r3 | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_c (pid 38472) reclaimed its group's memory 18581 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| go__fault__r1 | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_go (pid 65354) reclaimed its group's memory 5848 times in 20 s, 0.2 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| go__fault__r2 | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_go (pid 78935) reclaimed its group's memory 6290 times in 20 s, 0.2 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| go__fault__r3 | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_go (pid 92495) reclaimed its group's memory 5967 times in 20 s, 0.2 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| python__fault__r1 | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: python3 (pid 119650) reclaimed its group's memory 2047 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| python__fault__r2 | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: python3 (pid 133991) reclaimed its group's memory 1938 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| python__fault__r3 | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: python3 (pid 148367) reclaimed its group's memory 2040 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| c__healthy__r1 | NOT A SOFT-LIMIT THROTTLE (no memory-group reclaim in a process seen in the baseline) |
| go__healthy__r1 | NOT A SOFT-LIMIT THROTTLE (no memory-group reclaim in a process seen in the baseline) |
| python__healthy__r1 | NOT A SOFT-LIMIT THROTTLE (no memory-group reclaim in a process seen in the baseline) |

Other runs that fired in the sweep (27); each is a look-alike in the blueprint or a reason in the tool's header:

| run | problem | verdict |
|---|---|---|
| mem_cap__controlled-c__default__fault__r1 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_c (pid 3352613) reclaimed its group's memory 1081 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-c__default__fault__r2 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_c (pid 3364799) reclaimed its group's memory 1083 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-c__default__fault__r3 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_c (pid 3376871) reclaimed its group's memory 1085 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-go__default__fault__r1 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_go (pid 3400983) reclaimed its group's memory 1099 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-go__default__fault__r2 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_go (pid 3413066) reclaimed its group's memory 1093 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-go__default__fault__r3 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_go (pid 3425095) reclaimed its group's memory 1098 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-java__default__fault__r1 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: client (pid 3449170) reclaimed its group's memory 1187 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-java__default__fault__r2 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: java (pid 3461234) reclaimed its group's memory 1111 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-java__default__fault__r3 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: client (pid 3473317) reclaimed its group's memory 1127 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-node__default__fault__r1 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: node (pid 3545680) reclaimed its group's memory 1413 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-node__default__fault__r2 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: node (pid 3557753) reclaimed its group's memory 1470 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-node__default__fault__r3 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: node (pid 3569851) reclaimed its group's memory 1514 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-python__default__fault__r1 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: python3 (pid 3497517) reclaimed its group's memory 1080 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-python__default__fault__r2 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: python3 (pid 3509538) reclaimed its group's memory 1075 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| mem_cap__controlled-python__default__fault__r3 | mem_cap | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: python3 (pid 3521565) reclaimed its group's memory 1082 times in 20 s, 0.1 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| page_cache_stolen__controlled-c__default__fault__r1 | page_cache_stolen | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_c (pid 732393) reclaimed its group's memory 799 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| page_cache_stolen__controlled-c__default__fault__r2 | page_cache_stolen | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_c (pid 745532) reclaimed its group's memory 680 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| page_cache_stolen__controlled-c__default__fault__r3 | page_cache_stolen | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_c (pid 758525) reclaimed its group's memory 762 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| page_cache_stolen__controlled-go__default__fault__r1 | page_cache_stolen | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_go (pid 785480) reclaimed its group's memory 801 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| page_cache_stolen__controlled-go__default__fault__r2 | page_cache_stolen | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_go (pid 798564) reclaimed its group's memory 896 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| page_cache_stolen__controlled-go__default__fault__r3 | page_cache_stolen | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: svc_go (pid 811715) reclaimed its group's memory 604 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| page_cache_stolen__controlled-java__default__fault__r3 | page_cache_stolen | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: Thread-0 (pid 1327701) reclaimed its group's memory 700 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| page_cache_stolen__controlled-python__default__fault__r1 | page_cache_stolen | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: python3 (pid 851436) reclaimed its group's memory 875 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| page_cache_stolen__controlled-python__default__fault__r2 | page_cache_stolen | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: python3 (pid 865055) reclaimed its group's memory 734 times in 20 s, 0.0 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| swap_thrash__controlled-go__default__fault__r1 | swap_thrash | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: gcpause_go (pid 957100) reclaimed its group's memory 2188 times in 20 s, 2.3 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| swap_thrash__controlled-go__default__fault__r2 | swap_thrash | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: gcpause_go (pid 970084) reclaimed its group's memory 2200 times in 20 s, 1.8 s in reclaim (0 before), and nothing was killed (0 SIGKILLs) |
| swap_thrash__controlled-go__default__fault__r3 | swap_thrash | THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: gcpause_go (pid 982879) reclaimed its group's memory 2213 times in 20 s, 1.9 s in reclaim (0 before), and nothing was killed (1 SIGKILLs) |
