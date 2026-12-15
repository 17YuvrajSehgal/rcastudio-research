# Blueprint 88 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 6 of 6** (c 3/3, python 3/3). **Healthy twins fired: 0 of 2.** Reversed (the suspect slice as the baseline, calibration): 0 of 8 fired. **Other runs that fired: 0 of 1490**.


| run | `timer_late.py` |
|---|---|
| c__fault__r1 | TIMERS FIRE LATE (LARGE TIMER SLACK): cpustarve_c (pid 1530632): 797 timers in 20 s, 90% fired up to 50.0 ms after the time it asked for (0.08 ms before) |
| c__fault__r2 | TIMERS FIRE LATE (LARGE TIMER SLACK): cpustarve_c (pid 1543553): 790 timers in 20 s, 90% fired up to 50.0 ms after the time it asked for (0.07 ms before) |
| c__fault__r3 | TIMERS FIRE LATE (LARGE TIMER SLACK): cpustarve_c (pid 1556337): 786 timers in 20 s, 90% fired up to 50.0 ms after the time it asked for (0.08 ms before) |
| python__fault__r1 | TIMERS FIRE LATE (LARGE TIMER SLACK): python3 (pid 1581765): 781 timers in 20 s, 90% fired up to 50.0 ms after the time it asked for (0.08 ms before) |
| python__fault__r2 | TIMERS FIRE LATE (LARGE TIMER SLACK): python3 (pid 1594575): 786 timers in 20 s, 90% fired up to 50.0 ms after the time it asked for (0.08 ms before) |
| python__fault__r3 | TIMERS FIRE LATE (LARGE TIMER SLACK): python3 (pid 1607317): 797 timers in 20 s, 90% fired up to 50.0 ms after the time it asked for (0.08 ms before) |
| c__healthy__r1 | TIMERS ON TIME (latest: google_guest_ag (pid 932) p90 5.03 ms late, 5.03 ms before; the bars are 100 timers, p90 10 ms, at most 2 ms before) |
| python__healthy__r1 | TIMERS ON TIME (latest: google_guest_ag (pid 932) p90 5.04 ms late, 5.03 ms before; the bars are 100 timers, p90 10 ms, at most 2 ms before) |
