# Blueprint 96 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration, before the post-sweep change): 0 of 12 fired. **Other runs that fired: 0 of 1486**.


| run | `repeat_error.py` |
|---|---|
| c__fault__r1 | A CONSUMER REPEATS THE SAME FAILURE: thread python3 (tid 1035939) of python3 (pid 1035939) wrote 19906 times in 20 s, 100% of them the same 91 bytes to fd 1 (the process wrote 20 times before) |
| c__fault__r2 | A CONSUMER REPEATS THE SAME FAILURE: thread python3 (tid 1048872) of python3 (pid 1048872) wrote 19901 times in 20 s, 100% of them the same 91 bytes to fd 1 (the process wrote 20 times before) |
| c__fault__r3 | A CONSUMER REPEATS THE SAME FAILURE: thread python3 (tid 1061891) of python3 (pid 1061891) wrote 19887 times in 20 s, 100% of them the same 91 bytes to fd 1 (the process wrote 20 times before) |
| go__fault__r1 | A CONSUMER REPEATS THE SAME FAILURE: thread python3 (tid 1087474) of python3 (pid 1087474) wrote 19874 times in 20 s, 100% of them the same 96 bytes to fd 1 (the process wrote 20 times before) |
| go__fault__r2 | A CONSUMER REPEATS THE SAME FAILURE: thread python3 (tid 1100566) of python3 (pid 1100566) wrote 19864 times in 20 s, 100% of them the same 96 bytes to fd 1 (the process wrote 20 times before) |
| go__fault__r3 | A CONSUMER REPEATS THE SAME FAILURE: thread python3 (tid 1113638) of python3 (pid 1113638) wrote 19886 times in 20 s, 100% of them the same 96 bytes to fd 1 (the process wrote 20 times before) |
| python__fault__r1 | A CONSUMER REPEATS THE SAME FAILURE: thread python3 (tid 1139891) of python3 (pid 1139891) wrote 19506 times in 20 s, 100% of them the same 92 bytes to fd 1 (the process wrote 20 times before) |
| python__fault__r2 | A CONSUMER REPEATS THE SAME FAILURE: thread python3 (tid 1152841) of python3 (pid 1152841) wrote 19335 times in 20 s, 100% of them the same 92 bytes to fd 1 (the process wrote 20 times before) |
| python__fault__r3 | A CONSUMER REPEATS THE SAME FAILURE: thread python3 (tid 1165792) of python3 (pid 1165792) wrote 19378 times in 20 s, 100% of them the same 92 bytes to fd 1 (the process wrote 20 times before) |
| c__healthy__r1 | NO REPEATED FAILURE (most: sshd of sshd 1 writes, 100% the same size, process 1 before; the bars are 2000 writes, x20 the process's rate before, 90% the same size) |
| go__healthy__r1 | NO REPEATED FAILURE (most: google_osconfig of google_osconfig 1 writes, 100% the same size, process 1 before; the bars are 2000 writes, x20 the process's rate before, 90% the same size) |
| python__healthy__r1 | NO REPEATED FAILURE (most: rs:main Q:Reg of in:imuxsock 3 writes, 33% the same size, process 3 before; the bars are 2000 writes, x20 the process's rate before, 90% the same size) |
