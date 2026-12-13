# Blueprint 98 results (tool only, 13-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language) and on the other new v4 runs of T0.1 and T0.8 (419 in all). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 0 of 9** (c 0/3, go 0/3, python 0/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline): 0 of 12 fired. Other new runs that fired: 10 of 407.


| run | `mem_growth.py` |
|---|---|
| c__fault__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 6179) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| c__fault__r2 | NO STEADY MEMORY GROWTH (most: python3 (pid 46747) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| c__fault__r3 | NO STEADY MEMORY GROWTH (most: python3 (pid 87221) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| go__fault__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 168076) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| go__fault__r2 | NO STEADY MEMORY GROWTH (most: python3 (pid 208887) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| go__fault__r3 | NO STEADY MEMORY GROWTH (most: python3 (pid 249524) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| python__fault__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 330643) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| python__fault__r2 | NO STEADY MEMORY GROWTH (most: python3 (pid 371471) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| python__fault__r3 | NO STEADY MEMORY GROWTH (most: python3 (pid 412469) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| c__healthy__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 127703) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| go__healthy__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 290042) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
| python__healthy__r1 | NO STEADY MEMORY GROWTH (most: python3 (pid 453341) 0.0 MB, 0.0 MB before; the bars are 10 MB and 0.25 MB/s, at most 20% of that before) |
