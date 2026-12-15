# Blueprint 84 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration): 0 of 12 fired. **Other runs that fired: 0 of 1486**.


| run | `neg_lookups.py` |
|---|---|
| c__fault__r1 | NEGATIVE LOOKUPS FILL KERNEL MEMORY: svc_c (pid 377120) looked up 4205959 names that do not exist in 20 s, 210298 a second (200 before) |
| c__fault__r2 | NEGATIVE LOOKUPS FILL KERNEL MEMORY: svc_c (pid 390670) looked up 4183915 names that do not exist in 20 s, 209196 a second (200 before) |
| c__fault__r3 | NEGATIVE LOOKUPS FILL KERNEL MEMORY: svc_c (pid 404119) looked up 4204609 names that do not exist in 20 s, 210230 a second (199 before) |
| go__fault__r1 | NEGATIVE LOOKUPS FILL KERNEL MEMORY: svc_go (pid 431151) looked up 4779266 names that do not exist in 20 s, 238963 a second (199 before) |
| go__fault__r2 | NEGATIVE LOOKUPS FILL KERNEL MEMORY: svc_go (pid 444748) looked up 4767600 names that do not exist in 20 s, 238380 a second (199 before) |
| go__fault__r3 | NEGATIVE LOOKUPS FILL KERNEL MEMORY: svc_go (pid 458179) looked up 4789090 names that do not exist in 20 s, 239454 a second (199 before) |
| python__fault__r1 | NEGATIVE LOOKUPS FILL KERNEL MEMORY: python3 (pid 485032) looked up 3442662 names that do not exist in 20 s, 172133 a second (200 before) |
| python__fault__r2 | NEGATIVE LOOKUPS FILL KERNEL MEMORY: python3 (pid 498634) looked up 3446514 names that do not exist in 20 s, 172326 a second (200 before) |
| python__fault__r3 | NEGATIVE LOOKUPS FILL KERNEL MEMORY: python3 (pid 512249) looked up 3470865 names that do not exist in 20 s, 173543 a second (200 before) |
| c__healthy__r1 | NO NEGATIVE-LOOKUP STORM (most: svc_c (pid 417781) 200 failed lookups, 200 before; the bars are 50000 in the slice and x10 the baseline) |
| go__healthy__r1 | NO NEGATIVE-LOOKUP STORM (most: svc_go (pid 471631) 199 failed lookups, 199 before; the bars are 50000 in the slice and x10 the baseline) |
| python__healthy__r1 | NO NEGATIVE-LOOKUP STORM (most: python3 (pid 525876) 199 failed lookups, 200 before; the bars are 50000 in the slice and x10 the baseline) |
