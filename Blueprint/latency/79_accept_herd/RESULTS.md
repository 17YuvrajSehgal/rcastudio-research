# Blueprint 79 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 6 of 6** (c 3/3, python 3/3). **Healthy twins fired: 0 of 2.** Reversed (the suspect slice as the baseline, calibration): 0 of 8 fired. **Other runs that fired: 0 of 1490**.


| run | `accept_herd.py` |
|---|---|
| c__fault__r1 | AN ACCEPT HERD: 32 svc_c processes failed 15876 accepts with EAGAIN in 20 s, 2.0 per connection taken (8000 taken); before 0.03 per connection (210 failed, 8000 taken) |
| c__fault__r2 | AN ACCEPT HERD: 32 svc_c processes failed 15065 accepts with EAGAIN in 20 s, 1.9 per connection taken (8000 taken); before 0.02 per connection (188 failed, 8000 taken) |
| c__fault__r3 | AN ACCEPT HERD: 32 svc_c processes failed 12451 accepts with EAGAIN in 20 s, 1.6 per connection taken (8000 taken); before 0.00 per connection (4 failed, 8000 taken) |
| python__fault__r1 | AN ACCEPT HERD: 32 python3 processes failed 20588 accepts with EAGAIN in 20 s, 2.5 per connection taken (8332 taken); before 0.08 per connection (679 failed, 8333 taken) |
| python__fault__r2 | AN ACCEPT HERD: 32 python3 processes failed 20061 accepts with EAGAIN in 20 s, 2.4 per connection taken (8333 taken); before 0.04 per connection (363 failed, 8334 taken) |
| python__fault__r3 | AN ACCEPT HERD: 32 python3 processes failed 21185 accepts with EAGAIN in 20 s, 2.5 per connection taken (8334 taken); before 0.09 per connection (762 failed, 8334 taken) |
| c__healthy__r1 | NO ACCEPT HERD (most: svc_c 3 failed accepts, 0.00 per connection, 0.00 before; the bars are 200 failed, 1.0 per connection, at most 0.25 before) |
| python__healthy__r1 | NO ACCEPT HERD (most: python3 577 failed accepts, 0.07 per connection, 0.04 before; the bars are 200 failed, 1.0 per connection, at most 0.25 before) |
