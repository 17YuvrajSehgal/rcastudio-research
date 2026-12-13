# Blueprint 82 results (tool only, 13-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language) and on the other new v4 runs of T0.1 and T0.8 (419 in all). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 6 of 6** (c 3/3, python 3/3). **Healthy twins fired: 0 of 2.** Reversed (the suspect slice as the baseline): 0 of 8 fired. Other new runs that fired: 0 of 411.


| run | `trim_rate.py` |
|---|---|
| c__fault__r1 | MEMORY IS HANDED BACK ON EVERY REQUEST: svc_c (pid 1253100) returned memory 8000 times in 20 s (8000 madvise, 0 munmap; 0 before, x8000), 100% of it from its 4 busiest threads |
| c__fault__r2 | MEMORY IS HANDED BACK ON EVERY REQUEST: svc_c (pid 1266281) returned memory 8000 times in 20 s (8000 madvise, 0 munmap; 0 before, x8000), 100% of it from its 4 busiest threads |
| c__fault__r3 | MEMORY IS HANDED BACK ON EVERY REQUEST: svc_c (pid 1279662) returned memory 8000 times in 20 s (8000 madvise, 0 munmap; 0 before, x8000), 100% of it from its 4 busiest threads |
| python__fault__r1 | MEMORY IS HANDED BACK ON EVERY REQUEST: python3 (pid 1306046) returned memory 8000 times in 20 s (8000 madvise, 0 munmap; 0 before, x8000), 100% of it from its 4 busiest threads |
| python__fault__r2 | MEMORY IS HANDED BACK ON EVERY REQUEST: python3 (pid 1319603) returned memory 8000 times in 20 s (8000 madvise, 0 munmap; 0 before, x8000), 100% of it from its 4 busiest threads |
| python__fault__r3 | MEMORY IS HANDED BACK ON EVERY REQUEST: python3 (pid 1333362) returned memory 8000 times in 20 s (8000 madvise, 0 munmap; 0 before, x8000), 100% of it from its 4 busiest threads |
| c__healthy__r1 | NO TRIM STORM (most: python3 (pid 1292733) 666 returns, 668 before, 1% from 4 threads; the bars are 1000 in the slice, x10 the baseline, 80% from 4 threads) |
| python__healthy__r1 | NO TRIM STORM (most: python3 (pid 1346972) 668 returns, 668 before, 1% from 4 threads; the bars are 1000 in the slice, x10 the baseline, 80% from 4 threads) |
