# Blueprint 90 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration): 0 of 12 fired. **Other runs that fired: 0 of 1486**.


| run | `netrx_flood.py` |
|---|---|
| c__fault__r1 | A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU 1 ran NET_RX 534543 times in 20 s (16006 before, x33), 2.47 s of its time, 4.6 us per run; host-wide 536969 runs (18487 before) |
| c__fault__r2 | A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU 1 ran NET_RX 534745 times in 20 s (16003 before, x33), 2.44 s of its time, 4.6 us per run; host-wide 537207 runs (18436 before) |
| c__fault__r3 | A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU 1 ran NET_RX 529890 times in 20 s (16029 before, x33), 2.50 s of its time, 4.7 us per run; host-wide 532317 runs (18448 before) |
| go__fault__r1 | A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU 1 ran NET_RX 540830 times in 20 s (16011 before, x34), 2.49 s of its time, 4.6 us per run; host-wide 543314 runs (18481 before) |
| go__fault__r2 | A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU 1 ran NET_RX 537408 times in 20 s (16001 before, x34), 2.54 s of its time, 4.7 us per run; host-wide 539834 runs (18416 before) |
| go__fault__r3 | A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU 1 ran NET_RX 522135 times in 20 s (16000 before, x33), 2.68 s of its time, 5.1 us per run; host-wide 524513 runs (18433 before) |
| python__fault__r1 | A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU 1 ran NET_RX 527059 times in 20 s (16000 before, x33), 2.93 s of its time, 5.6 us per run; host-wide 529528 runs (18437 before) |
| python__fault__r2 | A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU 1 ran NET_RX 528089 times in 20 s (16011 before, x33), 2.62 s of its time, 5.0 us per run; host-wide 530614 runs (18443 before) |
| python__fault__r3 | A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU 1 ran NET_RX 525269 times in 20 s (16007 before, x33), 2.50 s of its time, 4.8 us per run; host-wide 527711 runs (18449 before) |
| c__healthy__r1 | NO PACKET FLOOD (busiest CPU 1: 16005 NET_RX runs, 16000 before, x1.0, 0.15 s; the bars are x5 runs and 1 s on one CPU) |
| go__healthy__r1 | NO PACKET FLOOD (busiest CPU 1: 16002 NET_RX runs, 16005 before, x1.0, 0.08 s; the bars are x5 runs and 1 s on one CPU) |
| python__healthy__r1 | NO PACKET FLOOD (busiest CPU 1: 16000 NET_RX runs, 16001 before, x1.0, 0.13 s; the bars are x5 runs and 1 s on one CPU) |
