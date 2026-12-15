# Blueprint 87 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline, calibration): 0 of 20 fired. **Other runs that fired: 0 of 1478**.


| run | `fs_call_wait.py` |
|---|---|
| c__fault__r1 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: svc_c (pid 395855) made 818 file calls in 20 s taking 54.9 ms on average (1.33 ms before, x41); most time in unlink 26.3 s, openat 18.6 s |
| c__fault__r2 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: svc_c (pid 410070) made 815 file calls in 20 s taking 55.3 ms on average (1.40 ms before, x39); most time in unlink 26.2 s, openat 18.8 s |
| c__fault__r3 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: svc_c (pid 424300) made 813 file calls in 20 s taking 55.5 ms on average (1.24 ms before, x45); most time in unlink 26.2 s, openat 18.9 s |
| go__fault__r1 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: svc_go (pid 452697) made 812 file calls in 20 s taking 55.4 ms on average (1.40 ms before, x40); most time in unlinkat 26.2 s, openat 18.7 s |
| go__fault__r2 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: svc_go (pid 467085) made 816 file calls in 20 s taking 54.7 ms on average (1.30 ms before, x42); most time in unlinkat 26.2 s, openat 18.5 s |
| go__fault__r3 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: svc_go (pid 481506) made 818 file calls in 20 s taking 54.5 ms on average (1.51 ms before, x36); most time in unlinkat 26.2 s, openat 18.4 s |
| java__fault__r1 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: Thread-1 (pid 510266) made 812 file calls in 20 s taking 55.7 ms on average (1.40 ms before, x40); most time in unlink 26.3 s, openat 18.9 s |
| java__fault__r2 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: Thread-0 (pid 524451) made 815 file calls in 20 s taking 55.4 ms on average (1.48 ms before, x37); most time in unlink 26.3 s, openat 18.8 s |
| java__fault__r3 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: Thread-0 (pid 538771) made 820 file calls in 20 s taking 54.8 ms on average (1.35 ms before, x40); most time in unlink 26.3 s, openat 18.6 s |
| node__fault__r1 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: node (pid 624376) made 579 file calls in 20 s taking 21.8 ms on average (1.49 ms before, x15); most time in unlink 8.4 s, openat 4.2 s |
| node__fault__r2 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: node (pid 638357) made 587 file calls in 20 s taking 21.5 ms on average (1.38 ms before, x16); most time in unlink 8.4 s, openat 4.3 s |
| node__fault__r3 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: node (pid 652390) made 590 file calls in 20 s taking 21.4 ms on average (1.28 ms before, x17); most time in unlink 8.4 s, openat 4.3 s |
| python__fault__r1 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: python3 (pid 567334) made 814 file calls in 20 s taking 55.3 ms on average (1.38 ms before, x40); most time in unlink 26.1 s, openat 18.9 s |
| python__fault__r2 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: python3 (pid 581568) made 815 file calls in 20 s taking 55.3 ms on average (1.22 ms before, x45); most time in unlink 26.3 s, openat 18.7 s |
| python__fault__r3 | FILE CALLS WAIT ON A SLOW FILE SYSTEM: python3 (pid 595834) made 818 file calls in 20 s taking 54.9 ms on average (1.39 ms before, x40); most time in unlink 26.3 s, openat 18.6 s |
| c__healthy__r1 | NO SLOW FILE CALLS (most: google_guest_ag (pid 952) 16 file calls at 0.01 ms, 0.006 ms before; the bars are 50 calls, 10 ms mean, x5 the baseline) |
| go__healthy__r1 | NO SLOW FILE CALLS (most: systemd (pid 1) 42 file calls at 0.01 ms, 0.007 ms before; the bars are 50 calls, 10 ms mean, x5 the baseline) |
| java__healthy__r1 | NO SLOW FILE CALLS (most: google_guest_ag (pid 952) 16 file calls at 0.01 ms, 0.006 ms before; the bars are 50 calls, 10 ms mean, x5 the baseline) |
| node__healthy__r1 | NO SLOW FILE CALLS (most: rs:main Q:Reg (pid 31126) 10 file calls at 0.00 ms, 0.002 ms before; the bars are 50 calls, 10 ms mean, x5 the baseline) |
| python__healthy__r1 | NO SLOW FILE CALLS (most: python3 (pid 610108) 1800 file calls at 1.55 ms, 1.320 ms before; the bars are 50 calls, 10 ms mean, x5 the baseline) |
