# Blueprint 97 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline, calibration): 0 of 20 fired. **Other runs that fired: 0 of 1478**.

C fault run 3 has a corrupt record 7 s after the injection (no event record class with ID 65533): reading its trace from the start stops there, so the calibration saw an empty suspect slice; the sweep cut its slices through the trace index, which skips that packet, and found it. Cut this run through the index (extract_slice.sh does). 

| run | `audit_load.py` |
|---|---|
| c__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2593195 events in 20 s (0 before), 16.3 CPU seconds; a broad audit rule matches most system calls |
| c__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2548743 events in 20 s (0 before), 15.7 CPU seconds; a broad audit rule matches most system calls |
| c__fault__r3 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2541085 events in 20 s (0 before), 15.8 CPU seconds; a broad audit rule matches most system calls |
| go__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3122183 events in 20 s (0 before), 19.0 CPU seconds; a broad audit rule matches most system calls |
| go__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3127639 events in 20 s (0 before), 19.3 CPU seconds; a broad audit rule matches most system calls |
| go__fault__r3 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3235782 events in 20 s (0 before), 20.3 CPU seconds; a broad audit rule matches most system calls |
| java__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2958348 events in 20 s (0 before), 18.5 CPU seconds; a broad audit rule matches most system calls |
| java__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2807933 events in 20 s (0 before), 17.5 CPU seconds; a broad audit rule matches most system calls |
| java__fault__r3 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2847275 events in 20 s (0 before), 17.8 CPU seconds; a broad audit rule matches most system calls |
| node__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2670977 events in 20 s (0 before), 16.9 CPU seconds; a broad audit rule matches most system calls |
| node__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2550347 events in 20 s (0 before), 15.3 CPU seconds; a broad audit rule matches most system calls |
| node__fault__r3 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2527994 events in 20 s (0 before), 15.3 CPU seconds; a broad audit rule matches most system calls |
| python__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 2823972 events in 20 s (0 before), 17.5 CPU seconds; a broad audit rule matches most system calls |
| python__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3111247 events in 20 s (0 before), 20.6 CPU seconds; a broad audit rule matches most system calls |
| python__fault__r3 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3471914 events in 20 s (0 before), 21.9 CPU seconds; a broad audit rule matches most system calls |
| c__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
| go__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
| java__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
| node__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
| python__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
