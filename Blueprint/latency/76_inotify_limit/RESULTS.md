# Blueprint 76 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 12 of 12** (c 3/3, go 3/3, node 3/3, python 3/3). **Healthy twins fired: 0 of 4.** Reversed (the suspect slice as the baseline, calibration): 0 of 16 fired. **Other runs that fired: 0 of 1482**.


| run | `watch_fail.py` |
|---|---|
| c__fault__r1 | INOTIFY WATCHES ARE USED UP: svc_c (pid 1036483) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| c__fault__r2 | INOTIFY WATCHES ARE USED UP: svc_c (pid 1050454) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| c__fault__r3 | INOTIFY WATCHES ARE USED UP: svc_c (pid 1063958) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| go__fault__r1 | INOTIFY WATCHES ARE USED UP: svc_go (pid 1090824) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| go__fault__r2 | INOTIFY WATCHES ARE USED UP: svc_go (pid 1104322) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| go__fault__r3 | INOTIFY WATCHES ARE USED UP: svc_go (pid 1117804) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| node__fault__r1 | INOTIFY WATCHES ARE USED UP: node (pid 1199894) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| node__fault__r2 | INOTIFY WATCHES ARE USED UP: node (pid 1213157) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| node__fault__r3 | INOTIFY WATCHES ARE USED UP: node (pid 1226452) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| python__fault__r1 | INOTIFY WATCHES ARE USED UP: python3 (pid 1144776) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| python__fault__r2 | INOTIFY WATCHES ARE USED UP: python3 (pid 1158495) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| python__fault__r3 | INOTIFY WATCHES ARE USED UP: python3 (pid 1172245) had 800 of 800 inotify_add_watch calls fail with ENOSPC in 20 s (0 before, of 800) |
| c__healthy__r1 | NO INOTIFY LIMIT HIT (most: gmain (pid 1111) 0 failures with ENOSPC, 0 before; the bars are 20 in the slice and at most 2 before) |
| go__healthy__r1 | NO INOTIFY LIMIT HIT (most: svc_go (pid 1131242) 0 failures with ENOSPC, 0 before; the bars are 20 in the slice and at most 2 before) |
| node__healthy__r1 | NO INOTIFY LIMIT HIT (most: node (pid 1239828) 0 failures with ENOSPC, 0 before; the bars are 20 in the slice and at most 2 before) |
| python__healthy__r1 | NO INOTIFY LIMIT HIT (most: python3 (pid 1186166) 0 failures with ENOSPC, 0 before; the bars are 20 in the slice and at most 2 before) |
