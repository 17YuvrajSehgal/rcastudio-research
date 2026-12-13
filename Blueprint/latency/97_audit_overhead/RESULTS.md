# Blueprint 97 results (tool only, 13-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language) and on the other new v4 runs of T0.1 and T0.8 (419 in all). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 14 of 15** (c 2/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline): 0 of 20 fired. Other new runs that fired: 0 of 399.

C fault run 3 has no readable suspect slice: the trace reader stops 7 s after the injection on a corrupt record (no event record class with ID 65533), at the heaviest audit load; a data defect of that run. 

| run | `audit_load.py` |
|---|---|
| c__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3756796 events in 20 s (0 before), 16.3 CPU seconds; a broad audit rule matches most system calls |
| c__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3708984 events in 20 s (0 before), 15.7 CPU seconds; a broad audit rule matches most system calls |
| c__fault__r3 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
| go__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 4551025 events in 20 s (0 before), 19.0 CPU seconds; a broad audit rule matches most system calls |
| go__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 4571136 events in 20 s (0 before), 19.3 CPU seconds; a broad audit rule matches most system calls |
| go__fault__r3 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 4678570 events in 20 s (0 before), 20.3 CPU seconds; a broad audit rule matches most system calls |
| java__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 4254029 events in 20 s (0 before), 18.5 CPU seconds; a broad audit rule matches most system calls |
| java__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 4090593 events in 20 s (0 before), 17.5 CPU seconds; a broad audit rule matches most system calls |
| java__fault__r3 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 4127219 events in 20 s (0 before), 17.8 CPU seconds; a broad audit rule matches most system calls |
| node__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3869799 events in 20 s (0 before), 16.9 CPU seconds; a broad audit rule matches most system calls |
| node__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3723629 events in 20 s (0 before), 15.3 CPU seconds; a broad audit rule matches most system calls |
| node__fault__r3 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 3694044 events in 20 s (0 before), 15.3 CPU seconds; a broad audit rule matches most system calls |
| python__fault__r1 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 4120928 events in 20 s (0 before), 17.5 CPU seconds; a broad audit rule matches most system calls |
| python__fault__r2 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 4448582 events in 20 s (0 before), 20.6 CPU seconds; a broad audit rule matches most system calls |
| python__fault__r3 | THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made 5006779 events in 20 s (0 before), 21.9 CPU seconds; a broad audit rule matches most system calls |
| c__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
| go__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
| java__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
| node__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
| python__healthy__r1 | NO AUDIT LOAD (audit threads 0 events, 0 before; the bars are 100000 and x20) |
