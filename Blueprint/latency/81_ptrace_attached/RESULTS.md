# Blueprint 81 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline, calibration): 0 of 20 fired. **Other runs that fired: 0 of 1478**.


| run | `tracer.py` |
|---|---|
| c__fault__r1 | A TRACER IS ATTACHED: strace (pid 771349) made 163276 ptrace calls in 20 s (0 before), 24004 of them on pid 766815 (?): that process is stopped at every system call |
| c__fault__r2 | A TRACER IS ATTACHED: strace (pid 784934) made 163308 ptrace calls in 20 s (0 before), 24018 of them on pid 780338 (?): that process is stopped at every system call |
| c__fault__r3 | A TRACER IS ATTACHED: strace (pid 798516) made 163308 ptrace calls in 20 s (0 before), 24016 of them on pid 793851 (?): that process is stopped at every system call |
| go__fault__r1 | A TRACER IS ATTACHED: strace (pid 825322) made 587426 ptrace calls in 20 s (0 before), 67572 of them on pid 825942 (?): that process is stopped at every system call |
| go__fault__r2 | A TRACER IS ATTACHED: strace (pid 838927) made 585154 ptrace calls in 20 s (0 before), 66192 of them on pid 834338 (?): that process is stopped at every system call |
| go__fault__r3 | A TRACER IS ATTACHED: strace (pid 852453) made 584649 ptrace calls in 20 s (0 before), 65148 of them on pid 847845 (?): that process is stopped at every system call |
| java__fault__r1 | A TRACER IS ATTACHED: strace (pid 879417) made 298512 ptrace calls in 20 s (0 before), 48016 of them on pid 874851 (?): that process is stopped at every system call |
| java__fault__r2 | A TRACER IS ATTACHED: strace (pid 892898) made 298620 ptrace calls in 20 s (0 before), 48026 of them on pid 888324 (?): that process is stopped at every system call |
| java__fault__r3 | A TRACER IS ATTACHED: strace (pid 906380) made 298384 ptrace calls in 20 s (0 before), 47984 of them on pid 901799 (?): that process is stopped at every system call |
| node__fault__r1 | A TRACER IS ATTACHED: strace (pid 988263) made 182260 ptrace calls in 20 s (0 before), 176832 of them on pid 983610 (node): that process is stopped at every system call |
| node__fault__r2 | A TRACER IS ATTACHED: strace (pid 1001512) made 176624 ptrace calls in 20 s (0 before), 171116 of them on pid 996904 (node): that process is stopped at every system call |
| node__fault__r3 | A TRACER IS ATTACHED: strace (pid 1014753) made 176478 ptrace calls in 20 s (0 before), 170766 of them on pid 1010136 (node): that process is stopped at every system call |
| python__fault__r1 | A TRACER IS ATTACHED: strace (pid 933232) made 1196770 ptrace calls in 20 s (0 before), 251030 of them on pid 928705 (?): that process is stopped at every system call |
| python__fault__r2 | A TRACER IS ATTACHED: strace (pid 946959) made 1178052 ptrace calls in 20 s (0 before), 245192 of them on pid 942425 (?): that process is stopped at every system call |
| python__fault__r3 | A TRACER IS ATTACHED: strace (pid 960710) made 1209497 ptrace calls in 20 s (0 before), 257293 of them on pid 956127 (?): that process is stopped at every system call |
| c__healthy__r1 | NO TRACER ATTACHED (no ptrace calls) |
| go__healthy__r1 | NO TRACER ATTACHED (no ptrace calls) |
| java__healthy__r1 | NO TRACER ATTACHED (no ptrace calls) |
| node__healthy__r1 | NO TRACER ATTACHED (no ptrace calls) |
| python__healthy__r1 | NO TRACER ATTACHED (no ptrace calls) |
