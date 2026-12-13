# Blueprint 83 results (tool only, 13-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language) and on the other new v4 runs of T0.1 and T0.8 (419 in all). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline): 0 of 12 fired. Other new runs that fired: 0 of 407.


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
