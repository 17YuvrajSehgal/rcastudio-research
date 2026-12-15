# Blueprint 80 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins fired: 0 of 5.** Reversed (the suspect slice as the baseline, calibration): 0 of 20 fired. **Other runs that fired: 0 of 1478**.


| run | `udp_drop.py` |
|---|---|
| c__fault__r1 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 386 datagrams to port 9102 dropped in 20 s, 19 a second (0 before); the receive buffer is full (running: svc_c (pid 494149)) |
| c__fault__r2 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 552 datagrams to port 9102 dropped in 20 s, 28 a second (0 before); the receive buffer is full (running: svc_c (pid 507773)) |
| c__fault__r3 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 668 datagrams to port 9102 dropped in 20 s, 33 a second (0 before); the receive buffer is full (running: svc_c (pid 521411)) |
| go__fault__r1 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 440 datagrams to port 9102 dropped in 20 s, 22 a second (0 before); the receive buffer is full (running: svc_go (pid 548756)) |
| go__fault__r2 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 438 datagrams to port 9102 dropped in 20 s, 22 a second (0 before); the receive buffer is full (running: svc_go (pid 562378)) |
| go__fault__r3 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 330 datagrams to port 9102 dropped in 20 s, 16 a second (0 before); the receive buffer is full (running: svc_go (pid 576100)) |
| java__fault__r1 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 378 datagrams to port 9102 dropped in 20 s, 19 a second (0 before); the receive buffer is full (running: udp-tx (pid 603501)) |
| java__fault__r2 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 592 datagrams to port 9102 dropped in 20 s, 30 a second (0 before); the receive buffer is full (running: udp-tx (pid 617189)) |
| java__fault__r3 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 359 datagrams to port 9102 dropped in 20 s, 18 a second (0 before); the receive buffer is full (running: udp-tx (pid 630840)) |
| node__fault__r1 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 37506 datagrams to port 9102 dropped in 20 s, 1875 a second (0 before); the receive buffer is full (running: node (pid 713838)) |
| node__fault__r2 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 37412 datagrams to port 9102 dropped in 20 s, 1871 a second (0 before); the receive buffer is full (running: node (pid 727079)) |
| node__fault__r3 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 37412 datagrams to port 9102 dropped in 20 s, 1871 a second (0 before); the receive buffer is full (running: node (pid 740289)) |
| python__fault__r1 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 239 datagrams to port 9102 dropped in 20 s, 12 a second (0 before); the receive buffer is full (running: python3 (pid 658194)) |
| python__fault__r2 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 161 datagrams to port 9102 dropped in 20 s, 8 a second (0 before); the receive buffer is full (running: python3 (pid 672035)) |
| python__fault__r3 | UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: 266 datagrams to port 9102 dropped in 20 s, 13 a second (0 before); the receive buffer is full (running: python3 (pid 685969)) |
| c__healthy__r1 | NO UDP DROPS (no datagram dropped at a socket) |
| go__healthy__r1 | NO UDP DROPS (no datagram dropped at a socket) |
| java__healthy__r1 | NO UDP DROPS (no datagram dropped at a socket) |
| node__healthy__r1 | NO UDP DROPS (no datagram dropped at a socket) |
| python__healthy__r1 | NO UDP DROPS (no datagram dropped at a socket) |
