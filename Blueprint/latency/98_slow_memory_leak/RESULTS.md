# Blueprint 98 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration, before the post-sweep change): 0 of 12 fired. **Other runs that fired: 5 of 1486** (mtu_blackhole 2; slow_consumer 2; svc_mem_cap 1).


| run | `mem_growth.py` |
|---|---|
| c__fault__r1 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_c (pid 6242) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x1.00) |
| c__fault__r2 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_c (pid 46812) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x1.00) |
| c__fault__r3 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_c (pid 87286) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x1.00) |
| go__fault__r1 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_go (pid 168140) grew by 20.0 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x0.95) |
| go__fault__r2 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_go (pid 208952) grew by 20.0 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x1.00) |
| go__fault__r3 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_go (pid 249589) grew by 16.0 MB in 20 s (0.80 MB a second, in 4 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x1.01) |
| python__fault__r1 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: python3 (pid 330708) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x1.07) |
| python__fault__r2 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: python3 (pid 371536) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x1.06) |
| python__fault__r3 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: python3 (pid 412534) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x1.00) |
| c__healthy__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 127703) 0.0 MB in 0 of 5 parts, 0.0 MB before; the bars are 10 MB, 0.25-5 MB/s, 4 of 5 parts, work x1.00 within 0.8-1.25, at most 20% of that before) |
| go__healthy__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 290042) 0.0 MB in 0 of 5 parts, 0.0 MB before; the bars are 10 MB, 0.25-5 MB/s, 4 of 5 parts, work x1.02 within 0.8-1.25, at most 20% of that before) |
| python__healthy__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 453341) 0.0 MB in 0 of 5 parts, 0.0 MB before; the bars are 10 MB, 0.25-5 MB/s, 4 of 5 parts, work x0.99 within 0.8-1.25, at most 20% of that before) |

Other runs that fired in the sweep (5); each is a look-alike in the blueprint or a reason in the tool's header:

| run | problem | verdict |
|---|---|---|
| mtu_blackhole__sockshop__aggressive-steady__fault__r1 | mtu_blackhole | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: node (pid 2045) grew by 21.9 MB in 20 s (1.09 MB a second, in 4 of 5 parts) of anonymous memory it did not give back (1.5 MB before), while its work stayed the same (x0.92) |
| mtu_blackhole__sockshop__aggressive-steady__fault__r5 | mtu_blackhole | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: node (pid 2045) grew by 15.5 MB in 20 s (0.78 MB a second, in 4 of 5 parts) of anonymous memory it did not give back (-2.3 MB before), while its work stayed the same (x0.98) |
| slow_consumer__controlled-node__default__fault__r2 | slow_consumer | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: node (pid 1191420) grew by 25.5 MB in 20 s (1.28 MB a second, in 4 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x0.92) |
| slow_consumer__controlled-node__default__fault__r3 | slow_consumer | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: node (pid 1203558) grew by 38.9 MB in 20 s (1.95 MB a second, in 4 of 5 parts) of anonymous memory it did not give back (0.0 MB before), while its work stayed the same (x0.92) |
| svc_mem_cap__sockshop__subtle-steady__fault__r1 | svc_mem_cap | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: node (pid 17544) grew by 11.0 MB in 20 s (0.55 MB a second, in 4 of 5 parts) of anonymous memory it did not give back (-5.3 MB before), while its work stayed the same (x1.12) |
