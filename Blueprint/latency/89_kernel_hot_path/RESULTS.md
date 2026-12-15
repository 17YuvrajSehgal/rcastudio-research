# Blueprint 89 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration): 0 of 12 fired. **Other runs that fired: 0 of 1486**.


| run | `netrx_cost.py` |
|---|---|
| c__fault__r1 | EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took 242 us per run (15 us before, x16.2) for about the same traffic (18562 runs, 18537 before), 4.49 s in 20 s |
| c__fault__r2 | EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took 241 us per run (14 us before, x17.2) for about the same traffic (18604 runs, 18510 before), 4.48 s in 20 s |
| c__fault__r3 | EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took 237 us per run (18 us before, x12.9) for about the same traffic (18588 runs, 18411 before), 4.40 s in 20 s |
| go__fault__r1 | EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took 261 us per run (12 us before, x21.4) for about the same traffic (18590 runs, 18460 before), 4.84 s in 20 s |
| go__fault__r2 | EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took 261 us per run (13 us before, x20.6) for about the same traffic (18591 runs, 18526 before), 4.84 s in 20 s |
| go__fault__r3 | EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took 259 us per run (12 us before, x21.7) for about the same traffic (18604 runs, 18467 before), 4.81 s in 20 s |
| python__fault__r1 | EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took 249 us per run (20 us before, x12.5) for about the same traffic (18535 runs, 18395 before), 4.61 s in 20 s |
| python__fault__r2 | EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took 249 us per run (19 us before, x13.1) for about the same traffic (18548 runs, 18391 before), 4.62 s in 20 s |
| python__fault__r3 | EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took 236 us per run (19 us before, x12.7) for about the same traffic (18596 runs, 18393 before), 4.39 s in 20 s |
| c__healthy__r1 | NO COSTLIER RECEIVE PATH (NET_RX 16 us per run, 17 us before, x1.0; runs x1.0; the bars are x5 and 50 us per run, 0.5 s in all, runs at most x2) |
| go__healthy__r1 | NO COSTLIER RECEIVE PATH (NET_RX 12 us per run, 13 us before, x1.0; runs x1.0; the bars are x5 and 50 us per run, 0.5 s in all, runs at most x2) |
| python__healthy__r1 | NO COSTLIER RECEIVE PATH (NET_RX 15 us per run, 15 us before, x1.0; runs x1.0; the bars are x5 and 50 us per run, 0.5 s in all, runs at most x2) |
