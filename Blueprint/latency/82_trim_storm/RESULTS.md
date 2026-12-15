# Blueprint 82 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 6 of 6** (c 3/3, python 3/3). **Healthy twins fired: 0 of 2.** Reversed (the suspect slice as the baseline, calibration): 0 of 8 fired. **Other runs that fired: 6 of 1490** (gc_pause 3; fd_exhaustion 2; svc_net 1).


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

Other runs that fired in the sweep (6); each is a look-alike in the blueprint or a reason in the tool's header:

| run | problem | verdict |
|---|---|---|
| fd_exhaustion__sockshop__aggressive-steady__fault__r4 | fd_exhaustion | MEMORY IS HANDED BACK ON EVERY REQUEST: prometheus (pid 21328) returned memory 1765 times in 20 s (1765 madvise, 0 munmap; 0 before, x1765), 100% of it from its 4 busiest threads |
| fd_exhaustion__trainticket__aggressive-steady__fault__r3 | fd_exhaustion | MEMORY IS HANDED BACK ON EVERY REQUEST: prometheus (pid 22381) returned memory 1004 times in 20 s (1004 madvise, 0 munmap; 0 before, x1004), 100% of it from its 4 busiest threads |
| gc_pause__controlled-node__default__fault__r1 | gc_pause | MEMORY IS HANDED BACK ON EVERY REQUEST: node (pid 1421957) returned memory 5651 times in 20 s (2133 madvise, 3518 munmap; 64 before, x88), 93% of it from its 4 busiest threads |
| gc_pause__controlled-node__default__fault__r2 | gc_pause | MEMORY IS HANDED BACK ON EVERY REQUEST: node (pid 1433780) returned memory 5551 times in 20 s (2195 madvise, 3356 munmap; 64 before, x87), 92% of it from its 4 busiest threads |
| gc_pause__controlled-node__default__fault__r3 | gc_pause | MEMORY IS HANDED BACK ON EVERY REQUEST: node (pid 1445578) returned memory 5181 times in 20 s (1807 madvise, 3374 munmap; 64 before, x81), 92% of it from its 4 busiest threads |
| svc_net__trainticket__aggressive-steady__fault__r5 | svc_net | MEMORY IS HANDED BACK ON EVERY REQUEST: prometheus (pid 3523) returned memory 2322 times in 20 s (2322 madvise, 0 munmap; 0 before, x2322), 99% of it from its 4 busiest threads |
