# Blueprint 93 results (tool only, 13-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language) and on the other new v4 runs of T0.1 and T0.8 (419 in all). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline): 0 of 20 fired. Other new runs that fired: 0 of 399.


| run | `busy_orphans.py` |
|---|---|
| c__fault__r1 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 11.2 CPU s in 20 s; all bash processes use 182.5 CPU s (20.2 before, x9.0) |
| c__fault__r2 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 12.4 CPU s in 20 s; all bash processes use 184.3 CPU s (20.2 before, x9.1) |
| c__fault__r3 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 10.6 CPU s in 20 s; all bash processes use 181.3 CPU s (20.2 before, x9.0) |
| go__fault__r1 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 11.8 CPU s in 20 s; all bash processes use 183.5 CPU s (20.2 before, x9.1) |
| go__fault__r2 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 11.4 CPU s in 20 s; all bash processes use 182.8 CPU s (20.2 before, x9.0) |
| go__fault__r3 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 12.2 CPU s in 20 s; all bash processes use 184.2 CPU s (20.2 before, x9.1) |
| java__fault__r1 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 10.7 CPU s in 20 s; all bash processes use 181.5 CPU s (20.2 before, x9.0) |
| java__fault__r2 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 10.9 CPU s in 20 s; all bash processes use 182.0 CPU s (20.2 before, x9.0) |
| java__fault__r3 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 12.3 CPU s in 20 s; all bash processes use 184.4 CPU s (20.2 before, x9.1) |
| node__fault__r1 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 10.7 CPU s in 20 s; all bash processes use 181.5 CPU s (20.2 before, x9.0) |
| node__fault__r2 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 12.4 CPU s in 20 s; all bash processes use 184.5 CPU s (20.2 before, x9.1) |
| node__fault__r3 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 11.4 CPU s in 20 s; all bash processes use 182.8 CPU s (20.2 before, x9.0) |
| python__fault__r1 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 11.2 CPU s in 20 s; all bash processes use 182.6 CPU s (20.2 before, x9.0) |
| python__fault__r2 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 10.8 CPU s in 20 s; all bash processes use 181.7 CPU s (20.2 before, x9.0) |
| python__fault__r3 | BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): 2 bash processes kept running after the job that started them exited, 12.3 CPU s in 20 s; all bash processes use 184.6 CPU s (20.2 before, x9.1) |
| c__healthy__r1 | NO BUSY ORPHANS (no process kept running on the CPU after its parent exited) |
| go__healthy__r1 | NO BUSY ORPHANS (no process kept running on the CPU after its parent exited) |
| java__healthy__r1 | NO BUSY ORPHANS (no process kept running on the CPU after its parent exited) |
| node__healthy__r1 | NO BUSY ORPHANS (no process kept running on the CPU after its parent exited) |
| python__healthy__r1 | NO BUSY ORPHANS (no process kept running on the CPU after its parent exited) |
