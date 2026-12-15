# Blueprint 77 results (tool only, 13-12-2026; sweep 14-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), then swept on every run of the dataset (1498: v2, v3 and v4, the healthy twins and the normal runs). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 9** (c 3/3, go 3/3, python 3/3). **Healthy twins fired: 0 of 3.** Reversed (the suspect slice as the baseline, calibration): 0 of 12 fired. **Other runs that fired: 0 of 1486**.


| run | `read_eio.py` |
|---|---|
| c__fault__r1 | READS FAIL WITH I/O ERRORS: svc_c (pid 717289) had 3473 of 8000 read calls fail with EIO in 20 s (0 before, of 8000) |
| c__fault__r2 | READS FAIL WITH I/O ERRORS: svc_c (pid 730835) had 3820 of 8000 read calls fail with EIO in 20 s (0 before, of 8000) |
| c__fault__r3 | READS FAIL WITH I/O ERRORS: svc_c (pid 744428) had 3898 of 8000 read calls fail with EIO in 20 s (0 before, of 8000) |
| go__fault__r1 | READS FAIL WITH I/O ERRORS: svc_go (pid 771753) had 3687 of 41578 read calls fail with EIO in 20 s (0 before, of 41074) |
| go__fault__r2 | READS FAIL WITH I/O ERRORS: svc_go (pid 785654) had 3789 of 41796 read calls fail with EIO in 20 s (0 before, of 41132) |
| go__fault__r3 | READS FAIL WITH I/O ERRORS: svc_go (pid 799547) had 3863 of 41586 read calls fail with EIO in 20 s (0 before, of 41066) |
| python__fault__r1 | READS FAIL WITH I/O ERRORS: python3 (pid 826925) had 3767 of 8000 read calls fail with EIO in 20 s (0 before, of 8000) |
| python__fault__r2 | READS FAIL WITH I/O ERRORS: python3 (pid 841090) had 3739 of 8000 read calls fail with EIO in 20 s (0 before, of 8000) |
| python__fault__r3 | READS FAIL WITH I/O ERRORS: python3 (pid 854840) had 3706 of 8000 read calls fail with EIO in 20 s (0 before, of 8000) |
| c__healthy__r1 | NO READ I/O ERRORS (most: sshd (pid 931) 0 failures with EIO, 0 before; the bars are 20 in the slice and at most 2 before) |
| go__healthy__r1 | NO READ I/O ERRORS (most: containerd (pid 923) 0 failures with EIO, 0 before; the bars are 20 in the slice and at most 2 before) |
| python__healthy__r1 | NO READ I/O ERRORS (most: sshd (pid 931) 0 failures with EIO, 0 before; the bars are 20 in the slice and at most 2 before) |
