# Blueprint 94 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). One 60 s slice from 20 s before the injection. Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 27 of 30** (c 6/6, go 6/6, java 6/6, node 3/6, python 6/6). **Healthy twins fired: 0 of 10.** **Other runs that fired: 0 of 1458**.

Node's child setting is missed (3 runs): its wait for the child shows only as futex waits in the libuv pool, which count as idle (a measured limit). 

| run | `stuck_calls.py` |
|---|---|
| c__fifo__fault__r1 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_c (pid 639353) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 42840 calls before (it was working) and its calls fell to 2% of their rate |
| c__fifo__fault__r2 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_c (pid 653039) entered openat and did not come back, the first 40 s before the end of the slice; the process had made 40959 calls before (it was working) and its calls fell to 3% of their rate |
| c__fifo__fault__r3 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_c (pid 666754) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 42330 calls before (it was working) and its calls fell to 2% of their rate |
| go__fifo__fault__r1 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_go (pid 693984) entered openat and did not come back, the first 40 s before the end of the slice; the process had made 129255 calls before (it was working) and its calls fell to 4% of their rate |
| go__fifo__fault__r2 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_go (pid 707699) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 130834 calls before (it was working) and its calls fell to 4% of their rate |
| go__fifo__fault__r3 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_go (pid 721709) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 129589 calls before (it was working) and its calls fell to 4% of their rate |
| java__fifo__fault__r1 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of VM Periodic Tas (pid 749010) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 76904 calls before (it was working) and its calls fell to 4% of their rate |
| java__fifo__fault__r2 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of VM Periodic Tas (pid 762786) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 77704 calls before (it was working) and its calls fell to 4% of their rate |
| java__fifo__fault__r3 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of VM Periodic Tas (pid 776660) entered openat and did not come back, the first 40 s before the end of the slice; the process had made 75060 calls before (it was working) and its calls fell to 4% of their rate |
| node__fifo__fault__r1 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of node (pid 1304383) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 47062 calls before (it was working) and its calls fell to 3% of their rate |
| node__fifo__fault__r2 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of node (pid 1317815) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 48210 calls before (it was working) and its calls fell to 3% of their rate |
| node__fifo__fault__r3 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of node (pid 1331697) entered openat and did not come back, the first 40 s before the end of the slice; the process had made 45240 calls before (it was working) and its calls fell to 3% of their rate |
| python__fifo__fault__r1 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of python3 (pid 804268) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 194653 calls before (it was working) and its calls fell to 1% of their rate |
| python__fifo__fault__r2 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of python3 (pid 818262) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 204236 calls before (it was working) and its calls fell to 1% of their rate |
| python__fifo__fault__r3 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of python3 (pid 832241) entered openat and did not come back, the first 39 s before the end of the slice; the process had made 182840 calls before (it was working) and its calls fell to 1% of their rate |
| c__child__fault__r1 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_c (pid 1360709) entered wait4 and did not come back, the first 39 s before the end of the slice; the process had made 41742 calls before (it was working) and its calls fell to 3% of their rate |
| c__child__fault__r2 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_c (pid 1374552) entered wait4 and did not come back, the first 39 s before the end of the slice; the process had made 42145 calls before (it was working) and its calls fell to 3% of their rate |
| c__child__fault__r3 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_c (pid 1389189) entered wait4 and did not come back, the first 40 s before the end of the slice; the process had made 40970 calls before (it was working) and its calls fell to 3% of their rate |
| go__child__fault__r1 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_go (pid 1416679) entered waitid and did not come back, the first 39 s before the end of the slice; the process had made 127692 calls before (it was working) and its calls fell to 4% of their rate |
| go__child__fault__r2 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_go (pid 1430504) entered waitid and did not come back, the first 39 s before the end of the slice; the process had made 129248 calls before (it was working) and its calls fell to 4% of their rate |
| go__child__fault__r3 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of svc_go (pid 1444350) entered waitid and did not come back, the first 39 s before the end of the slice; the process had made 129816 calls before (it was working) and its calls fell to 4% of their rate |
| java__child__fault__r1 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of VM Periodic Tas (pid 1472190) entered wait4 and did not come back, the first 39 s before the end of the slice; the process had made 77849 calls before (it was working) and its calls fell to 4% of their rate |
| java__child__fault__r2 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of VM Periodic Tas (pid 1486195) entered wait4 and did not come back, the first 40 s before the end of the slice; the process had made 76709 calls before (it was working) and its calls fell to 4% of their rate |
| java__child__fault__r3 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of java (pid 1500197) entered wait4 and did not come back, the first 39 s before the end of the slice; the process had made 78278 calls before (it was working) and its calls fell to 4% of their rate |
| node__child__fault__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| node__child__fault__r2 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| node__child__fault__r3 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| python__child__fault__r1 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of python3 (pid 1527823) entered wait4 and did not come back, the first 40 s before the end of the slice; the process had made 212965 calls before (it was working) and its calls fell to 1% of their rate |
| python__child__fault__r2 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of python3 (pid 1541890) entered wait4 and did not come back, the first 40 s before the end of the slice; the process had made 200558 calls before (it was working) and its calls fell to 1% of their rate |
| python__child__fault__r3 | THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: 4 threads of python3 (pid 1556496) entered wait4 and did not come back, the first 40 s before the end of the slice; the process had made 192113 calls before (it was working) and its calls fell to 1% of their rate |
| c__fifo__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| go__fifo__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| java__fifo__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| node__fifo__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| python__fifo__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| c__child__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| go__child__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| java__child__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| node__child__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
| python__child__healthy__r1 | NO STUCK CALLS (no thread in a non-idle call for 10+ s) |
