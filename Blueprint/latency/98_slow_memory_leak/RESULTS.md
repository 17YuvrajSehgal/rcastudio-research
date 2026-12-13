# Blueprint 98 results (tool only, 13-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language) and on the other new v4 runs of T0.1 and T0.8 (419 in all). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline): 0 of 12 fired. Other new runs that fired: 0 of 407.


| run | `mem_growth.py` |
|---|---|
| c__fault__r1 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_c (pid 6242) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before) |
| c__fault__r2 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_c (pid 46812) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before) |
| c__fault__r3 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_c (pid 87286) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before) |
| go__fault__r1 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_go (pid 168140) grew by 20.0 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before) |
| go__fault__r2 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_go (pid 208952) grew by 20.0 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before) |
| go__fault__r3 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: svc_go (pid 249589) grew by 16.0 MB in 20 s (0.80 MB a second, in 4 of 5 parts) of anonymous memory it did not give back (0.0 MB before) |
| python__fault__r1 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: python3 (pid 330708) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before) |
| python__fault__r2 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: python3 (pid 371536) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before) |
| python__fault__r3 | A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: python3 (pid 412534) grew by 20.1 MB in 20 s (1.00 MB a second, in 5 of 5 parts) of anonymous memory it did not give back (0.0 MB before) |
| c__healthy__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 127703) 0.0 MB in 0 of 5 parts, 0.0 MB before; the bars are 10 MB, 0.25-5 MB/s, 4 of 5 parts, at most 20% of that before) |
| go__healthy__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 290042) 0.0 MB in 0 of 5 parts, 0.0 MB before; the bars are 10 MB, 0.25-5 MB/s, 4 of 5 parts, at most 20% of that before) |
| python__healthy__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 453341) 0.0 MB in 0 of 5 parts, 0.0 MB before; the bars are 10 MB, 0.25-5 MB/s, 4 of 5 parts, at most 20% of that before) |
