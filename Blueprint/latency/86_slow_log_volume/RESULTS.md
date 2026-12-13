# Blueprint 86 results (tool only, 13-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language) and on the other new v4 runs of T0.1 and T0.8 (419 in all). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline): 0 of 12 fired. Other new runs that fired: 0 of 407.


| run | `sync_write_wait.py` |
|---|---|
| c__fault__r1 | SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: svc_c (pid 539519) spent 78.5 s in 248 writes in 20 s, 316.7 ms each (14.46 ms before); its 200 create/remove calls took 0.02 ms (not slow) |
| c__fault__r2 | SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: svc_c (pid 554233) spent 78.8 s in 248 writes in 20 s, 317.6 ms each (14.43 ms before); its 200 create/remove calls took 0.02 ms (not slow) |
| c__fault__r3 | SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: svc_c (pid 569000) spent 78.7 s in 249 writes in 20 s, 315.9 ms each (14.03 ms before); its 199 create/remove calls took 0.02 ms (not slow) |
| go__fault__r1 | SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: svc_go (pid 598509) spent 20.0 s in 880 writes in 20 s, 22.7 ms each (1.20 ms before); its 199 create/remove calls took 0.02 ms (not slow) |
| go__fault__r2 | SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: svc_go (pid 613495) spent 19.9 s in 908 writes in 20 s, 22.0 ms each (1.25 ms before); its 198 create/remove calls took 0.02 ms (not slow) |
| go__fault__r3 | SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: svc_go (pid 628289) spent 19.9 s in 881 writes in 20 s, 22.5 ms each (1.28 ms before); its 199 create/remove calls took 0.02 ms (not slow) |
| python__fault__r1 | SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: python3 (pid 658097) spent 78.4 s in 268 writes in 20 s, 292.7 ms each (14.17 ms before); its 199 create/remove calls took 0.02 ms (not slow) |
| python__fault__r2 | SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: python3 (pid 672798) spent 78.5 s in 268 writes in 20 s, 292.9 ms each (13.68 ms before); its 200 create/remove calls took 0.02 ms (not slow) |
| python__fault__r3 | SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: python3 (pid 687597) spent 78.6 s in 268 writes in 20 s, 293.2 ms each (13.86 ms before); its 199 create/remove calls took 0.02 ms (not slow) |
| c__healthy__r1 | NO SLOW SYNCHRONOUS WRITES (most: svc_c (pid 583778) 5670 writes at 13.83 ms, 13.873 ms before, namespace calls 0.02 ms; the bars are 20 writes, 20 ms mean, x5 the baseline, namespace calls under 5 ms) |
| go__healthy__r1 | NO SLOW SYNCHRONOUS WRITES (most: svc_go (pid 643124) 16240 writes at 1.24 ms, 1.238 ms before, namespace calls 0.02 ms; the bars are 20 writes, 20 ms mean, x5 the baseline, namespace calls under 5 ms) |
| python__healthy__r1 | NO SLOW SYNCHRONOUS WRITES (most: python3 (pid 702426) 5758 writes at 13.58 ms, 14.038 ms before, namespace calls 0.02 ms; the bars are 20 writes, 20 ms mean, x5 the baseline, namespace calls under 5 ms) |
