# Blueprint 78 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 12 of 15** (c 3/3, go 3/3, java 3/3, node 0/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline, calibration): 0 of 20 fired. **Other runs that fired: 0 of 1478**.

Node misses all 3: Ubuntu's libuv sends Node's file operations through io_uring and the kernel profile has no io_uring events, so the failing creates are not in the trace (a data limit, not a bar). 

| run | `lock_exists.py` |
|---|---|
| c__fault__r1 | A LOCK FILE IS ALREADY THERE: svc_c (pid 2187361) had 7917 of 8117 create calls fail with EEXIST in 20 s (0 before, of 8199) |
| c__fault__r2 | A LOCK FILE IS ALREADY THERE: svc_c (pid 2201144) had 7920 of 8120 create calls fail with EEXIST in 20 s (0 before, of 8200) |
| c__fault__r3 | A LOCK FILE IS ALREADY THERE: svc_c (pid 2215766) had 7921 of 8121 create calls fail with EEXIST in 20 s (0 before, of 8200) |
| go__fault__r1 | A LOCK FILE IS ALREADY THERE: svc_go (pid 2243308) had 7804 of 8003 create calls fail with EEXIST in 20 s (0 before, of 8199) |
| go__fault__r2 | A LOCK FILE IS ALREADY THERE: svc_go (pid 2257188) had 7816 of 8015 create calls fail with EEXIST in 20 s (0 before, of 8199) |
| go__fault__r3 | A LOCK FILE IS ALREADY THERE: svc_go (pid 2270997) had 7836 of 8035 create calls fail with EEXIST in 20 s (0 before, of 8199) |
| java__fault__r1 | A LOCK FILE IS ALREADY THERE: client (pid 2298639) had 7900 of 8100 create calls fail with EEXIST in 20 s (0 before, of 8199) |
| java__fault__r2 | A LOCK FILE IS ALREADY THERE: client (pid 2313395) had 7905 of 8104 create calls fail with EEXIST in 20 s (0 before, of 8199) |
| java__fault__r3 | A LOCK FILE IS ALREADY THERE: client (pid 2327279) had 7905 of 8104 create calls fail with EEXIST in 20 s (0 before, of 8199) |
| node__fault__r1 | NO STALE LOCK (most: systemd-logind (pid 31573) 9 failures with EEXIST, 9 before; the bars are 20 in the slice and at most 2 before) |
| node__fault__r2 | NO STALE LOCK (most: systemd-logind (pid 31573) 9 failures with EEXIST, 9 before; the bars are 20 in the slice and at most 2 before) |
| node__fault__r3 | NO STALE LOCK (most: systemd-logind (pid 31573) 9 failures with EEXIST, 9 before; the bars are 20 in the slice and at most 2 before) |
| python__fault__r1 | A LOCK FILE IS ALREADY THERE: python3 (pid 2355043) had 7915 of 8114 create calls fail with EEXIST in 20 s (0 before, of 8199) |
| python__fault__r2 | A LOCK FILE IS ALREADY THERE: python3 (pid 2369258) had 7911 of 8111 create calls fail with EEXIST in 20 s (0 before, of 8200) |
| python__fault__r3 | A LOCK FILE IS ALREADY THERE: python3 (pid 2383366) had 7916 of 8116 create calls fail with EEXIST in 20 s (0 before, of 8199) |
| c__healthy__r1 | NO STALE LOCK (most: systemd-logind (pid 31573) 9 failures with EEXIST, 9 before; the bars are 20 in the slice and at most 2 before) |
| go__healthy__r1 | NO STALE LOCK (most: systemd-logind (pid 31573) 9 failures with EEXIST, 0 before; the bars are 20 in the slice and at most 2 before) |
| java__healthy__r1 | NO STALE LOCK (most: google_guest_ag (pid 952) 0 failures with EEXIST, 0 before; the bars are 20 in the slice and at most 2 before) |
| node__healthy__r1 | NO STALE LOCK (most: systemd-logind (pid 31573) 9 failures with EEXIST, 9 before; the bars are 20 in the slice and at most 2 before) |
| python__healthy__r1 | NO STALE LOCK (most: google_guest_ag (pid 952) 0 failures with EEXIST, 0 before; the bars are 20 in the slice and at most 2 before) |
