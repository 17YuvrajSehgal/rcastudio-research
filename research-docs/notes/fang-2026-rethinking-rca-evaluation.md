# Rethinking RCA evaluation: a simple rule matches SOTA on old benchmarks (Fang et al.)

Engine id: P-283

## Citation

- **APA:** Fang, A., Zhang, S., Yang, Y., Wu, H., Xu, J., Wang, X., Wang, R., Wang, M., Lu, Q., & He, P. ({year: to verify}). Rethinking the Evaluation of Microservice RCA with a Fault Propagation-Aware Benchmark. {venue: to verify}. arXiv:2510.04711v2.
- **In-text:** (Fang et al., {year to verify})
- **PDF:** `research-docs/papers/Fang_2026_RethinkingRCAEvaluation.pdf`
- **Version:** preprint. The PDF is arXiv:2510.04711v2 [cs.SE], dated 23 Dec 2025 (p. 1, margin stamp). It still has the unfilled ACM template: "Conference acronym 'XX", "2018", DOI "XXXXXXX.XXXXXXX", placeholder CCS concepts and keywords (p. 1). So the venue, year, and final page numbers are NOT in this PDF. Our engine entry lists the URL https://doi.org/10.1145/3797100 for this paper; I could not check that DOI against the PDF. Page numbers below are the arXiv v2 pages (1-20) and may differ in the published version.
- **Cite key:** fang2026rethinking <!-- year follows our file name; verify -->

```bibtex
@article{fang2026rethinking,
  author  = {Fang, Aoyang and Zhang, Songhan and Yang, Yifan and Wu, Haotong and Xu, Junjielong and Wang, Xuyang and Wang, Rui and Wang, Manyi and Lu, Qisheng and He, Pinjia},
  title   = {Rethinking the Evaluation of Microservice RCA with a Fault Propagation-Aware Benchmark},
  journal = {},
  year    = {},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {},
  note    = {arXiv:2510.04711v2; venue, year, volume, pages and DOI to verify (engine lists 10.1145/3797100)}
}
```

## Why it matters for our paper (2–4 lines)

- It shows that a plain threshold rule ("SimpleRCA": P95 or 3-sigma of healthy data, count alerts per service) matches or beats published RCA models on 11 public datasets (p. 6), and then drops to Top@1 0.28 on a harder benchmark (p. 14). This is the strongest warning we have that fixed-bar tools can look good only because the test data is easy.
- For the threshold method it gives: a precedent for "bar = fixed rule on healthy data" (p. 4), a test for "is our data too easy" (Type I/II/III, p. 7), and a list of things reviewers will ask for (simple-rule baseline, per-fault-type breakdown, injection validation).
- It gives no rule with guarantees, no sensitivity analysis, and no cross-system test. So it supports the need for our (c), (d), (e) by its gaps, not by example.
- Use in: related work (evaluation critiques), method (why we report margins and a simple baseline), threats.

## At a glance

| Item | Detail |
| --- | --- |
| Type | empirical study + benchmark dataset + tool (generation framework) |
| Data source | Part 1: 11 public sub-datasets (Nezha-TT/OB, Eadro-TT/SN, AIOps-2021, RCAEval RE2/RE3 x TT/OB/SS); GAIA only in the statistics (p. 4-6). Part 2: own dataset built on Train-Ticket with ChaosMesh (p. 8-11) |
| Scope (country, system, domain) | Microservice RCA. Own data: one system, Train-Ticket, 50 services, on Kubernetes (1 master + 6 workers) (p. 9, 12) |
| Period | Not stated. Own data covers 188.1 hours of collection (p. 13) |
| Sample size (N, unit) | Part 1: 737 fault cases across 11 sub-datasets (p. 7, Table 3). Part 2: 9,152 fault injections, of which 1,430 kept as failure cases, 25 fault types (p. 12-13) |
| Main method | (1) Run a simple rule-based method against SOTA numbers from the original papers. (2) Classify every existing case by where the symptom shows. (3) Build a harder dataset with SLI-validated faults. (4) Re-run 11 SOTA methods + SimpleRCA on it and hand-code 262 failure cases |
| Evaluation (metric, baseline) | Top@1/3/5, Avg@3/5, MRR, run time. Baseline = SimpleRCA (p. 4-5) |
| Main finding (one line, with number) | On the new benchmark the mean Top@1 is 0.21, the best model (MicroRCA) reaches 0.37 (p. 14); on old benchmarks 0.86 of cases are either "symptom only at the injected service" or "no clear symptom anywhere" (p. 7-8) |

## Section-by-section notes

### Abstract (p. 1)

- Claim 1: simple rule-based methods reach performance "comparable to or even surpassing" SOTA on four widely used public benchmarks.
- Claim 2: existing benchmarks are too simple in fault injection, call graph, and signal patterns.
- New dataset: 1,430 validated failure cases from 9,152 injections, 25 fault types in 6 categories, dynamic workload, hierarchical labels (service down to code level). Each case must have a visible effect on user-facing SLIs.
- Re-evaluation of 11 SOTA models: Top@1 averages 0.21, best 0.37, run time goes from seconds to hours.
- Three failure patterns: scalability issues, observability blind spots, modeling bottlenecks.

### 1. Introduction (p. 1-3)

- Motivation: downtime cost "estimated to exceed $23,000 per minute" (p. 1-2, from a blog source [15], not a study).
- The key question (p. 2): is reported SOTA progress real, or an artifact of easy benchmarks?
- Main diagnosis (p. 2): in most existing cases the root-cause service has the most visible symptom. So simple correlation finds it. No causal reasoning is needed.
- Framework (p. 2): (1) fault space of 31 fault types in 6 categories, sampled with layered random sampling; (2) "impact-driven validation": keep a fault only if user-facing SLIs (success rate, latency) degrade; (3) Train-Ticket with 50 services under a state-machine workload.
- "Silent" faults (p. 2): a large share of injected faults have no user-facing effect. 31 designed fault types became 25 after validation.
- The authors admit the 25 types "may not perfectly mirror the distribution of production incidents" (p. 2).
- Re-evaluation (p. 2-3): 11 methods re-engineered into one containerized framework with a common input format. CausalRCA needs over 10 minutes for one case of 8 minutes of data (p. 3).
- "Modeling bottlenecks" example (p. 3): methods assume a stable request rate during an incident. This breaks under complex faults.
- Five contributions listed (p. 3). The first is a strong "we are the first to systematically reveal" claim.

### 2. Related Work (p. 3-4)

- 2.1: short list of single-modality and multi-modal RCA methods.
- 2.2: Pham et al. [32] tested nine causal discovery methods and twenty-one RCA methods. They found no single best method, and many do not beat random selection on large systems. Performance on synthetic datasets does not predict performance on real systems (p. 3-4). Fang et al. say they fix the cause of that problem (bad datasets), not the symptom.
- Related work is very short. No discussion of threshold selection, anomaly-detection calibration, or other benchmark critiques.

### 3. Preliminary Study (p. 4-8)

**RQs (p. 4):** RQ1 what do existing datasets look like; RQ2 how does a simple heuristic compare with SOTA; RQ3 why does the heuristic do so well.

**3.1.1 Datasets (p. 4):** Eadro (TT, SN), Nezha (TT, OB), RCAEval RE2 and RE3 (RE1 left out because it has one modality), AIOps-2021, GAIA.

**3.1.2 SimpleRCA (p. 4). This is the part that matters most for us.**
- Input: multi-modal data per service. Rule-based detectors raise alerts. The service with the most alerts is the root cause.
- Metrics: a threshold per metric, "dynamically determined using robust statistical methods, such as the 3-sigma rule or the 95th percentile (P95) of its historical data". Alert if the current value exceeds it.
- Traces: P95 latency per service. Alert if it is "a certain multiple (e.g., 3x)" of the normal-period baseline.
- Logs: count lines with error keywords (ERROR, FAIL, EXCEPTION). Alert if the count "crosses a predefined threshold".
- The authors say SimpleRCA "is not a practical RCA solution, but a tool to test whether existing datasets capture real-world complex fault-cause relationships" (p. 4).
- Not stated: which of 3-sigma or P95 was used where, the exact multiple, the log threshold, the length of the "historical data", and whether any of these were changed per dataset.

**3.1.3 Setup (p. 4-5):** SOTA baselines are the best method from each benchmark's own paper (Eadro, Nezha, BARO) plus ART for AIOps-2021. Metrics: Top@K, Avg@K, MRR, running time.

**3.2.1 RQ1 (p. 5-6):** three limits of existing datasets.
- Few cases: all except GAIA have fewer than 200 faults.
- Simple request structure: RE2-TT and RE3-TT have 69 services but requests reach only 27; seven datasets have a max depth of 2-3 hops.
- Narrow fault types: six classes (CPU, Code, Configuration, Disk, Memory, Network), most datasets have one or two, or are skewed.

**3.2.2 RQ2 (p. 6):** SimpleRCA vs SOTA, Table 2. SOTA numbers are copied from the original papers, not re-run. GAIA is left out because its labels are inconsistent (footnote 1, p. 6).

**3.2.3 RQ3 (p. 7-8):** why SimpleRCA works.
- Two quality checks: (i) completeness of observability data, (ii) simplicity of the fault pattern.
- Completeness rules (p. 7): each fault type needs its matching data (network faults need full traces; CPU faults need the relevant metrics), and the fault must reach user-facing status codes.
- Symptom rule (p. 7): a service has a "pronounced" symptom if fault-relevant metrics or log error counts in the fault period exceed a preset threshold, "e.g., twice the average of the preceding normal period". Otherwise "attenuated".
- Type I: pronounced symptom only in the injected service. Type II: no pronounced symptom anywhere. Type III: stronger symptoms in other services than the injected one.
- Result (p. 7-8): 0.99 of cases lack at least one kind of data; only four cases (all in RE2-OB) pass. Type I + II = 0.86 of all cases.
- Type I explains SimpleRCA's success (easy). Type II explains why many methods fail (nothing to see).
- Caveat they state themselves (p. 8): RE3-OB has 0.70 Type III, but these are mostly code-level faults seen in logs, and the classifier "only counts error entries in a straightforward manner".

### 4. Dataset Construction (p. 8-11)

- **4.1 Overview (p. 8, Fig. 3):** closed loop: Train-Ticket, load generator, controller + ChaosMesh, OpenTelemetry collection, ground-truth labels from injection parameters, validator, human-in-the-loop feedback to steer later injections.
- **4.2 System (p. 8-9):** Train-Ticket, 50 services, built on the Nezha release (logs carry trace IDs, footnote 2). They added monitoring and fixed bugs. Important detail: default JVM heap sizes were too small; under higher QPS this caused "non-deterministic latency spikes and instability, contaminating the baseline performance" (p. 9). They tuned this to get a stable baseline.
- **4.3 Workload (p. 9, Fig. 4):** state-machine load generator. Booking has 6 x 3 x 2 = 36 path combinations.
- **4.4 Fault space (p. 9-10, Table 4):** ChaosMesh, 31 fault types. Continuous parameters are discretized. More than 10^16 configurations.
- **4.5 Data (p. 10):** OpenTelemetry; Kubernetes-level metrics, trace-correlated logs, traces, L4/L7 network telemetry; stored in ClickHouse.
- **4.6 Labels (p. 10, Fig. 5):** hierarchy Service > Pod > Container > Metric or Span > Function. But footnote 3: "In this study, we only use service level labels, since it is the only common granularity across all methods."
- **4.7 Impact-driven selection (p. 10):** a fault is kept "if and only if it produces a discernible anomaly at the system's entry points". Success rate: Z-tests for significant drops. Latency: "hard thresholds (e.g., 10 seconds)" combined with "adaptive statistical thresholds based on historical performance patterns". Output: Has Anomaly / No Anomaly. They accept that this drops subtle gray failures.
- **4.8 Injection strategy (p. 10-11):** stratified random sampling, strata = fault categories.

### 5. Study Design (p. 11-12)

- RQ4: how the new benchmark differs in scale, diversity, complexity. RQ5: how SOTA models do on it and how they fail.
- Metrics as before, plus a scalability test from 2,000 to 18,000 traces for trace/log-based models (p. 11).
- 11 baselines in three groups (p. 11): graph-based (MicroRank, MicroRCA, MicroHECL, MicroDig), ML/DL (DiagFusion, Eadro, Art), causal/statistical (Shapleyiq, Nezha, CausalRCA, Baro).
- "systematic, best-effort hyperparameter tuning for each model" on the new benchmark, instead of paper defaults (p. 11-12). No tuning protocol is given.
- Protocol per case (p. 12): 4 minutes warm-up, 4 minutes normal data, 4 minutes failure data; the whole environment is redeployed after each injection.
- Training-based models (Art, DiagFusion, Eadro): split by fault type, 80% train, 20% test (p. 12).
- Hardware (p. 12): server with two EPYC 9754 and 1.48 TiB RAM; cluster of 1 master + 6 workers, each 128 cores and 128 GB; each algorithm limited to 128 cores and 128 GB.

### 6. Study Results (p. 12-17)

**6.1.1 Impact-driven generation (p. 12-13, Fig. 6)**
- 84.4% of injections were "No Anomaly" (p. 13). This matches 1,430 kept out of 9,152.
- Two reasons: injection intensity and injection location.
- Intensity: for CPUStress and MemoryStress "near 100%" of first injections had no impact. Too low: the app keeps working. Too high: the OOM killer or scheduler kills the stress process. There is a "narrow effective window" (p. 13).
- Location: JVMReturn and JVMCPUStress often target methods that the workload never calls (p. 13).
- HTTP faults are reliable: HTTPResponseReplaceCode 98%, HTTPRequestAbort 100% anomaly (p. 13).
- 6 fault types never produced an impact and were dropped. Final: 1,430 configurations, 25 types (p. 13).
- Fault-type counts are not balanced on purpose; no duplicate injections (p. 13).

**6.1.2 Comparison with other benchmarks (p. 13-14, Fig. 7)**
- Load: average 16.47 QPS (max 37.6); 154.7 million log lines, 11.2 million traces, 188.1 hours (p. 13). They did not go higher to avoid instability.
- Coverage: 84% (42 of 50 services) vs RE2-TT 39% (27/69), Nezha-TT 61% (28/46), Eadro-TT 48% (13/27) (p. 14).
- Depth: max call depth 7 (trace length 20) vs 2-4 elsewhere (p. 14). They use depth as "a direct proxy" for causal complexity.
- 78 metric types vs Eadro 7 and GAIA 949 (p. 14).

**6.2.1 Overall performance (p. 14, Table 5)**
- Mean Top@1 0.21. Best MicroRCA 0.37. SimpleRCA 0.28.

**6.2.2 By fault type (p. 15, Fig. 8)**
- Easy: ContainerKill, PodKill, JVMMemoryStress. Baro MRR 0.87 for ContainerKill and 0.95 for JVMMemoryStress.
- Hard: network faults and JVMReturn. Best MRR on NetworkCorrupt is 0.40 (Shapleyiq).
- Near-total failure: DNSRandom and TimeSkew (text). They call these "blind spots": the telemetry may not hold enough information.
- Shapleyiq is near perfect on HTTPRequestDelay and HTTPResponseDelay (MRR > 0.97).

**6.2.3 By algorithm (p. 15-16, Fig. 9)**
- "All-or-nothing" models (Eadro, MicroHECL, partly MicroDig and MicroRCA): Top@1 = Top@3 = Top@5.
- Ranking models (SimpleRCA, Shapleyiq, Baro): a big gap between Top@1 and Top@5. Example: SimpleRCA on HTTPRequestAbort, Top@1 0.13 but Top@5 0.93 (p. 16).
- No single algorithm wins on all fault types (p. 16).
- SimpleRCA as a "barometer" (p. 16): good on ContainerKill (MRR 0.75) and JVMMemoryStress (MRR 0.76), where one component makes a lot of obvious signal; bad where the true cause is not the loudest.

**6.2.4 Failure modes (p. 16-17, Fig. 10, Fig. 11)**
- 262 hardest cases: at least 10 of the 12 methods failed. Inductive coding; a case can have several labels; shares are of the label total (p. 16-17).
- Scalability: CausalRCA 927.11 s and Nezha 94.62 s on average for an 8-minute window, with no resource limit (p. 17). Under 4 cores, time grows at least linearly with trace count, except SimpleRCA.
- Observability blind spots, three kinds (p. 17): signal-loss (telemetry stops, for example PodKill, and the model does not read the stop as a signal); infrastructure-level (fault in an unmonitored part such as a database, included on purpose); semantic-gap (sources disagree, for example an error log with a "success" trace status).
- Modeling bottlenecks (p. 17): the model's core assumption is false for the fault. Example: Nezha assumes faults raise event frequency; PodKill makes events stop, so absence looks normal.

### 7. Discussion (p. 17-18)

**7.1 Threats to validity**
- Internal: baseline configuration (they say they used "official implementations and prescribed setups"), bugs in the framework, human error in coding (three authors cross-checked) (p. 17).
- External: one system only, Train-Ticket; 11 models may not cover the field (p. 18).
- Construct: QPS, coverage, depth "may not fully capture diagnostic difficulty"; Top@K and MRR do not reflect operator needs such as interpretability (p. 18).

**7.2 Implications**
- Benchmark design (p. 18): the "oracle problem". Using user-facing SLIs as the filter "creates a flawed ground truth" and "often mislabels subtle but genuine degradations as 'ineffective'". Future benchmarks should include system-level issues such as metastable states. Top@K is "insufficient"; they want metrics for "diagnostic coherence" (not defined).
- Model design (p. 18): one-size-fits-all does not work; need "fault-aware algorithm design"; model the whole system, not the "loudest noise"; keep methods light.

### 8. Conclusion (p. 18)

- Repeats the numbers (0.21 mean, 0.37 best). Calls for co-design of models and benchmarks.

### 9. Data Availability (p. 18)

- "We promise that we will release all the code, baseline implementations, and datasets as open source." No URL in this version.

### Appendices

- None. The paper ends with the references (p. 18-20).

## Tables and figures explained

All figures and tables below were looked at as rendered page images (pages 5, 7, 8, 9, 10, 12, 14, 15, 16, 17), except Table 2, which was read from the extracted text only.

**Table 1 (p. 5): statistics of existing datasets.**
- Cases per dataset: 30 to 159, GAIA 1097. Max depth 2 to 5. QPS from 0.13 (Nezha-TT) to 61.63 (AIOps-2021).
- Meaning: most public RCA results rest on fewer than 100 cases with shallow call chains and almost no load. Nezha-TT at 0.13 QPS is about one request every 8 seconds.
- Oddities: RE2-OB traces are printed "2.1M" in a column that is already in millions. Sock-Shop rows have NA for traces, depth, and QPS. Text on p. 13 says Nezha-TT runs at 0.14 QPS; the table says 0.13.

**Fig. 1 (p. 5): fault-type pie charts.**
- Eadro-SN and Eadro-TT: 66.7% network, 33.3% CPU. RE3-TT/OB/SS: 100% code errors (30 cases each). RE2-*: 50% network and three types at 16.7%. GAIA: 48.0% (527) and 47.4% (521) in two classes, 3.3% (36) and 1.4% (15) in the others.
- Meaning: a method can score well by handling one or two fault classes.

**Table 2 (p. 6): SimpleRCA vs SOTA on 11 datasets.**
- SimpleRCA Top@1 is higher than BARO on all six RCAEval sets: RE2-OB 0.47 vs 0.14, RE2-TT 0.80 vs 0.67, RE2-SS 0.24 vs 0.14, RE3-OB 0.30 vs 0.00, RE3-TT 0.83 vs 0.50, RE3-SS 0.83 vs 0.00.
- Nezha-TT 0.93 vs Nezha 0.87; Nezha-OB 0.91 vs 0.93.
- SimpleRCA loses on Eadro-TT (0.81 vs 0.99), Eadro-SN (0.83 vs 0.97), AIOps-2021 (0.63 vs ART 0.72).
- Average Top@1 on RCAEval: BARO 0.24, SimpleRCA 0.58, a gap of 0.34 (p. 6).
- Meaning: a rule set with three hand-set bars is within about 0.1 to 0.2 Top@1 of the published best on every dataset, and well above it on six. So a high Top@1 on these datasets proves very little about a method.
- Careful: the text says the gap where SOTA wins is "within 0.1, except for Eadro" (p. 6). AIOps-2021 is 0.09, so this holds. The Eadro gaps are 0.18 and 0.14; the authors blame train/test overlap in Eadro, without showing evidence.
- Careful: BARO uses metrics only, SimpleRCA uses three modalities. Part of the win may be extra data, not a better rule.
- Time: SimpleRCA 0.11 to 5.99 s per case. BARO is faster (0.06 to 0.87 s). For Nezha, Eadro, ART the time is NA, so "orders of magnitude faster than SOTA" (p. 6) is not shown in this table.

**Table 3 (p. 7): data completeness and Type I/II/III.**
- 733 of 737 cases (0.99) are "incomplete".
- All datasets: Type I 0.68, Type II 0.18, Type III 0.14, Type I and II together 0.86.
- Nezha-TT: 0.93 Type I, 0.07 Type II, 0.00 Type III. RE3-OB is the outlier: 0.30 / 0.00 / 0.70.
- Meaning: in about two of three public cases the injected service is the only one that looks wrong. In about one of five nothing looks wrong at all, so no method can be expected to find it. Only about one in seven cases needs real reasoning about propagation.
- Error in the table: Eadro-SN has Type I 0.50 and Type II 0.44, but "Type I&II" says 0.96. The sum is 0.94.

**Fig. 2 (p. 7): CPU load faults in Eadro.**
- Five small CPU-usage plots. Three injected services (ts-preserve, ts-seat, ts-verification-code) each show a block of CPU around 40 to 85 during the shaded fault window and a flat line near 0 otherwise. Two other services (ts-security, ts-station) are flat for the whole time.
- Meaning: the fault is a square wave on one service. Any bar between idle and the spike finds it. This is what a Type I case looks like.

**Fig. 3 (p. 8): pipeline diagram.** Load generator and controller drive Train-Ticket and ChaosMesh; normal and abnormal log/trace/metric sets go to a validator with rules "Status Code, Latency, Call Chain, ..."; feedback goes back to the controller. No numbers.

**Fig. 4 (p. 9): workload state machine.** Booking Request needs Passenger Selection (query existing / modify / create new, the last with nested ID and name choices), Seat Preference (window / aisle / random), Insurance (add / skip). No numbers beyond the 36 combinations.

**Table 4 and Fig. 5 (p. 10).** Table 4 lists 31 fault types in 6 rows: Resource 5, Network 6, HTTP 9, Code (JVM) 8, DNS 2, Time 1. Fig. 5 is the label tree Service > Pod > Container > Metric / Span > Function.

**Fig. 6 (p. 12): anomaly vs no anomaly per fault type.**
- Bar chart with a broken y axis (0-100 linear, then 100-1300). Values below are my reading of the bars and are approximate.
- JVMReturn has the most injections (about 1000 no-anomaly, about 20 anomaly). JVMCPUStress, TimeSkew, JVMSQLLat have hundreds of no-anomaly runs and only a few anomaly runs.
- CPUStress, NetDuplicate, DNSError, JVMGC, JVMSQLExc show no visible anomaly bar. MemStress shows at most a tiny one.
- HTTP faults are the opposite: RespReplCode, ReqReplMethod, ReqAbrt, RespAbrt, ReqReplPath are mostly or fully anomaly.
- Meaning: the kept dataset is not a sample of "faults". It is a sample of "faults that broke the entry point". HTTP-level faults pass almost always; resource stress almost never. Some kept fault types have only a handful of cases, so per-type scores for them are very noisy.
- The caption says "Three types" but the chart has two classes.

**Fig. 7 (p. 14): radar chart of eight attributes.** The new benchmark is at or near the maximum on data packs (1.4K), covered services (42), log lines (154.7M), total traces (11.2M), duration (188.1 h), max hops (7). It is not the maximum on services (RE2/RE3-TT have 69) or on metrics (GAIA 949). Axes are scaled 0-10 relative to each maximum, so it shows rank, not size.

**Table 5 (p. 14): results on the new benchmark.**

| Algorithm | Top@1 | Top@3 | Top@5 | MRR | Time (s) |
| --- | --- | --- | --- | --- | --- |
| Baro | 0.36 | 0.50 | 0.58 | 0.44 | 0.99 |
| CausalRCA | 0.22 | 0.40 | 0.42 | 0.31 | 927.11 |
| MicroDig | 0.35 | 0.61 | 0.67 | 0.48 | 19.03 |
| MicroHECL | 0.34 | 0.34 | 0.34 | 0.34 | 34.82 |
| MicroRank | 0.04 | 0.18 | 0.25 | 0.12 | 36.29 |
| MicroRCA | 0.37 | 0.50 | 0.64 | 0.45 | 35.64 |
| Nezha | 0.04 | 0.08 | 0.08 | 0.05 | 94.62 |
| Shapleyiq | 0.22 | 0.36 | 0.52 | 0.31 | 42.74 |
| SimpleRCA | 0.28 | 0.60 | 0.80 | 0.47 | 0.90 |
| DiagFusion (test set) | 0.13 | 0.17 | 0.22 | 0.16 | 3.03 |
| Eadro (test set) | 0.16 | 0.16 | 0.16 | 0.16 | 32.75 |
| Art (test set) | 0.04 | 0.08 | 0.10 | 0.06 | 8.10 |

- Meaning 1: with 42 to 50 candidate services, Top@1 of 0.37 means the best method names the right service in about 3 of 8 cases.
- Meaning 2, which the authors play down: SimpleRCA has the best Top@5 (0.80), the best Avg5 (0.58), the second-best MRR (0.47 vs 0.48), and is the fastest (0.90 s). Its Top@1 is 0.09 below the best. So the simple rule is still one of the best methods on the "hard" benchmark. The text says the result shows that "complex failure patterns in our dataset cannot be captured by simple rules" (p. 14). The table supports a weaker reading: nothing works well, and the simple rule is not worse than the complex models.
- Meaning 3: the three trained models are scored on a 20% test set, the others on the full set. The rows are not strictly comparable.
- The three deep models are the worst group (0.04 to 0.16).

**Fig. 8 (p. 15): per fault type, 25 panels, bars for Top@1, MRR, Avg@5 per algorithm.**
- As seen in the image: ContainerKill, PodKill, PodFailure, JVMMemoryStress have several tall bars (0.6 to 0.95). DNSRandom is empty for every algorithm. JVMMySQLLatency and JVMCPUStress are near zero for most. Network panels are mostly below 0.5.
- The TimeSkew panel does not look like "near-total failure": one algorithm (it appears to be CausalRCA) is at 1.0 and several others are near 0.5. The text (p. 15) says almost every model fails completely on TimeSkew. With only a few TimeSkew cases kept (Fig. 6), bars of 0.5 or 1.0 can come from one or two cases. I could not read exact values from the image.
- The caption says models do poorly on "CPU and Memory stress failure", but the text and the panel show JVMMemoryStress as one of the easiest types.

**Fig. 9 (p. 16): per algorithm, 12 panels, stacked Top@1/3/5 across fault types.**
- The y axis is "Success Rate". The caption calls it "failure rate". The axis is the right one.
- As seen: Eadro and MicroHECL panels are almost all one colour (Top@1 = Top@5). SimpleRCA has tall stacks with large Top@5 parts for many fault types. Art and Nezha are near zero almost everywhere.

**Fig. 10 (p. 17): failure causes in the 262 hard cases.** Modeling bottlenecks 47.4%, scalability issues 39.8%, signal-loss blind spots 5.8%, infrastructure-level blind spots 4.2%, semantic-gap blind spots 2.9%.
- Meaning: almost half of the failure labels are "the method's assumption is wrong for this fault". Missing data is only about 13% of the labels in total. This weakens the "observability blind spots" headline.
- It is not explained how a wrong answer gets the label "scalability issue".

**Fig. 11 (p. 17): run time vs trace count, 4 cores.** X axis 2k to 18k traces. Art is far above the rest, about 70 s rising to about 100 s. Most others rise from under 10-20 s to about 15-45 s. SimpleRCA is flat near the bottom. The legend has nine methods and does not include Eadro, though the text (p. 17) says Eadro's time is very high.

## Key findings to cite (with page numbers)

- A simple rule-based method matches or beats SOTA on existing public benchmarks; for example Top@1 0.93 vs Nezha's 0.87 on Nezha-TT, and 0.83 vs BARO's 0.50 and 0.00 on RE3-TT and RE3-SS (p. 6).
- Average Top@1 on RCAEval: BARO 0.24 vs SimpleRCA 0.58 (p. 6).
- Type I and Type II cases together are 0.86 of 737 existing cases; Type I alone 0.68 (p. 7-8, Table 3).
- 0.99 of existing cases lack at least one type of observability data by the authors' criterion (p. 7).
- 84.4% of 9,152 fault injections had no user-visible effect (p. 12-13).
- For CPUStress and MemoryStress, near 100% of first injections had no impact; the effective intensity window is narrow (p. 13).
- On the new benchmark mean Top@1 is 0.21, best 0.37 (MicroRCA), SimpleRCA 0.28 with Top@5 0.80 (p. 14, Table 5).
- CausalRCA needs 927.11 s and Nezha 94.62 s on average for an 8-minute window (p. 17).
- In 262 cases where at least 10 of 12 methods fail, 47.4% of failure labels are modeling bottlenecks and 39.8% scalability (p. 16-17).
- No single algorithm is best across fault types (p. 16).

## Quotable sentences

> "Our preliminary study reveals that simple rule-based methods can achieve performance comparable to or even surpassing state-of-the-art (SOTA) models on four widely used public benchmarks." (p. 1)

> "The threshold is dynamically determined using robust statistical methods, such as the 3-sigma rule or the 95th percentile (P95) of its historical data." (p. 4)

> "These rules are all basic and commonly used anomaly detection rules." (p. 4)

> "Effective fault injection requires careful calibration of both injection intensity and injection location to avoid undetectable weak faults, unreachable code paths, and trivially obvious strong faults." (p. 13)

> "The evidence shows that a "one-size-fits-all" approach is ineffective, highlighting a clear need for fault-aware algorithm design that tailors models to the distinct characteristics of different fault types." (p. 18)

> "Standard metrics like Top@K accuracy are insufficient because they ignore the practical costs of investigating ranked lists." (p. 18)

> "a significant methodological flaw in existing benchmarks is the often-unspoken assumption that every injected fault manifests as an observable problem." (p. 10)

## Methodology weaknesses and things glossed over

- **SimpleRCA's bars are not specified.** "3-sigma rule or P95", "(e.g., 3x)", "a predefined threshold" (p. 4). No statement on whether the bars were the same for all 11 datasets or adjusted per dataset. If they were adjusted with the labels in view, SimpleRCA's numbers are optimistic. The central result cannot be reproduced from the paper alone.
- **No sensitivity analysis anywhere.** Not for SimpleRCA's bars, not for the "twice the average" symptom rule that produces Type I/II/III (p. 7), not for the validator's thresholds (p. 10). A different multiple could move cases between types.
- **Validator details are missing.** Z-test with no significance level and no sample size; latency "hard thresholds (e.g., 10 seconds)" plus "adaptive statistical thresholds" with no formula (p. 10). The whole dataset is defined by this filter.
- **Selection bias the authors half admit.** Only faults that break entry-point SLIs are kept. This removes gray failures (p. 10, p. 18) and almost all resource-stress faults (p. 13). The benchmark then shows HTTP faults heavily. The filter itself is a threshold rule on latency and errors, close in kind to SimpleRCA.
- **The "simple rules fail" claim is overstated.** SimpleRCA has the best Top@5 and Avg5 and near-best MRR on the new benchmark (Table 5, p. 14). The data says all methods are weak, not that complex models beat the rule.
- **Mixed comparison sets.** Trained models are scored on a 20% test split, others on all cases (p. 12, 14). SOTA numbers in Table 2 are copied from the original papers (p. 6), so splits and preprocessing may differ from the SimpleRCA runs. BARO is metric-only while SimpleRCA uses three modalities.
- **Contradiction on baseline configuration.** Section 5.3 says they did "best-effort hyperparameter tuning" instead of using defaults (p. 11-12). Threats says they used "official implementations and prescribed setups" (p. 17). The intro says the methods were re-engineered (p. 2-3). No check that the re-implementations reproduce the original papers' numbers on the original datasets. A low score could be a porting problem.
- **No uncertainty.** No confidence intervals, no repeated runs, no significance tests. Some fault types have a handful of kept cases (Fig. 6), yet Fig. 8 shows per-type scores for them.
- **Only service-level labels are used** (footnote 3, p. 10), although hierarchical labels are a headline contribution.
- **Short baselines.** Each case has 4 minutes of normal data (p. 12). A P95 or 3-sigma bar from 4 minutes at about 16 QPS is noisy. The paper does not discuss this.
- **One system.** Train-Ticket only (p. 18). The paper criticises others for narrow data but its own benchmark has no second system and no cross-system test.
- **Proxy metrics for difficulty.** QPS, coverage, and max depth are used as proof of complexity (p. 13-14). The authors did not apply their own Type I/II/III analysis to the new dataset, which would be the direct test of the "fault propagation-aware" title.
- **Failure-mode coding.** 262 cases, multi-label, shares over labels (p. 16-17). No inter-rater agreement number. "Scalability" as a cause of a wrong answer is not explained.
- **Internal inconsistencies.** Fault categories: 6 (p. 1, 2, Table 4) vs "seven" (p. 9, 11). Table 3 Eadro-SN sum (0.96 vs 0.94). Fig. 9 caption vs axis. Fig. 8 caption vs text on memory stress. Fig. 11 legend lacks Eadro. Text vs Fig. 8 on TimeSkew. Avg@K is defined as an "average rank" (p. 4) but the values behave like the mean of Top@1..K.
- **Draft state.** Unfilled ACM template; data release is a promise with no link (p. 18).

## Open questions the paper leaves

- How much does SimpleRCA's accuracy move when its bars change (P95 vs P99 vs 3-sigma, 2x vs 3x vs 5x)? — We can answer the same question for our tools with (d).
- What share of the new benchmark is Type I, II, III? — Not our data, but we can run the same split on our runs.
- Would the "silent" 84.4% be visible below the application layer? Near 100% of CPU and memory stress injections had no SLI effect (p. 13). — Yes, this is where kernel traces can help: scheduler delay and memory pressure show in the kernel before any SLI moves. Our noisy-neighbour and cgroup-limit families are this case.
- Do bars set on one system carry over to another? — Not tested; our (e) addresses it.
- How long must the healthy window be for a stable P95 bar? — Not discussed; our (b) and (f) need a stated minimum.
- How to score methods beyond Top@K ("diagnostic coherence", p. 18)? — Not defined. Our margins and AUROC in (c) are one concrete answer for detection tools.
- How should a detector treat missing signal (PodKill)? — Relevant to our minimum-evidence floors.

## How we can use it

- **Related-work sentence (draft):** Fang et al. show that a rule-based method with percentile thresholds on healthy data matches or exceeds published RCA models on widely used public benchmarks, and that 86% of the cases in those benchmarks either show symptoms only at the injected service or show no clear symptom at all (Fang et al., year to verify, pp. 6-8). We therefore report a simple-rule baseline and per-fault separation margins next to accuracy.
- **Method to borrow:**
  - The simple-rule baseline (P95 of healthy data per signal, count alerts) as a required comparison (p. 4).
  - The Type I/II/III split as a dataset "easiness" report (p. 7).
  - Impact validation of every injection, with the count of rejected runs reported (p. 10, 12-13).
  - Run protocol: warm-up, healthy window, fault window, full redeploy between runs (p. 12).
  - Per-fault-type breakdown next to the total (p. 14-15).
  - Hand-coding of the cases where most methods fail (p. 16-17).
- **Compare with our results:** their best Top@1 is 0.37 on service-level localization with application telemetry (p. 14). Our task differs (kernel-trace blueprints that name a mechanism), so numbers are not directly comparable; say so if we cite them side by side.
- **Weakness or reviewer comment of ours it helps fix:** "your bars are hand-fitted and your data is easy". Ids from PLAN.md: to verify, I did not open PLAN.md.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- The paper uses no kernel data. Its telemetry is application-level: Kubernetes metrics, logs, traces, L4/L7 network telemetry (p. 10).
- Real link 1: resource-stress faults (CPUStress, MemoryStress) almost never moved the user-facing SLIs and were filtered out (p. 13). These are faults that kernel tracing can see directly. The paper's own "oracle problem" paragraph (p. 18) asks for benchmarks that include such system-level degradations. This is an argument for a kernel-trace modality.
- Real link 2: "infrastructure-level blind spots" (faults in unmonitored components such as databases, p. 17). Kernel tracing covers every process on the host, with or without app instrumentation.
- Real link 3: the "stable request rate during incidents" assumption (p. 3) and the "absence of events looks normal" problem (p. 17). Any of our tools that compares a per-request rate, or that needs a minimum number of events, has the same risk.
- Real link 4: the validation step is the same idea as our injection verification. Their 84.4% rejection rate (p. 13) is a number to quote when we report how many of our runs passed verification.
- Train-Ticket and Sock-Shop both appear (p. 4-5); both are our applications. RCAEval RE2-SS and RE3-SS have Sock-Shop cases (90 and 30) with NA for trace statistics (Table 1, p. 5).
- No agentic or LLM method is evaluated.

## To verify

- Venue, year, volume, pages, DOI of the published version. The PDF is the arXiv v2 preprint with template placeholders. Engine URL says https://doi.org/10.1145/3797100; check it and the final page numbers before citing pages.
- Whether the published version fixes: the 6 vs 7 category count, Table 3 Eadro-SN (0.96 vs 0.94), Fig. 9 caption, Fig. 11 legend.
- Exact SimpleRCA thresholds per dataset: only the released code can tell. No repository URL is in the PDF.
- Bar heights in Fig. 6 and Fig. 8 were read from images and are approximate. The TimeSkew panel in particular needs the raw numbers.
- PLAN.md ids for "weakness of ours it helps fix".

## For our threshold method

**Which of (a)-(f) it supports or contradicts**

- **(a) Classify constants: indirect support, no example.** The paper uses all three kinds without naming them. A fixed constant: the latency "hard thresholds (e.g., 10 seconds)" (p. 10). Calibrated bars: P95 or 3-sigma of historical data (p. 4), "adaptive statistical thresholds based on historical performance patterns" (p. 10). A floor-like bar: the "predefined threshold" on error-log counts (p. 4). Because they are not separated or documented, a reader cannot tell which ones would need to change on another system. This is the reporting gap our classification closes.
- **(b) Calibrated bars by a fixed rule on healthy data: supported as common practice, with a warning.** SimpleRCA does exactly this: bar = P95 or 3-sigma of the metric's history; trace alert = P95 latency at a multiple (e.g., 3x) of the normal-period baseline (p. 4). The authors call these "basic and commonly used anomaly detection rules" (p. 4). So a quantile rule on healthy data needs no special defence. The warning: these rules reach Top@1 0.28 when the true cause is not the loudest signal (p. 14, 16). A good bar-setting rule does not make the tool's logic right.
- **(c) Output the measured value, report margins and AUROC: not done in the paper; supported by its gaps.** It reports only rank metrics and says itself that "Top@K accuracy are insufficient" (p. 18). The closest thing to a margin analysis is the Type I/II/III split, which compares symptom strength at the injected service with other services (p. 7). Nothing in the paper contradicts (c).
- **(d) Sensitivity analysis: not done; the paper is an example of why it is needed.** Every threshold is given with "e.g." (p. 4, 7, 10). The headline 0.86 figure depends on a "twice the average" bar that is never varied. A reviewer could raise this against them; we should not leave the same gap.
- **(e) Leave-one-environment-out: not done; supported by its argument.** The new benchmark is one system (p. 18). The related work cites Pham et al.: results on synthetic datasets do "not reliably predict their efficacy on real-world systems" (p. 3-4). The preliminary study does apply one method across 11 datasets and 4+ systems (p. 4-6), which is the right shape, but it does not say whether bars were held fixed.
- **(f) Deterministic per-site calibration script: partly supported.** Every case carries its own healthy baseline: 4 minutes warm-up, 4 minutes normal, 4 minutes fault, with a full redeploy between cases (p. 12). Bars are taken from that same run's normal period (p. 4, 7). That is per-site (in fact per-run) calibration by a fixed recipe. The paper adds one requirement for us: the healthy data must really be healthy. They found the default JVM heap sizes caused "non-deterministic latency spikes and instability, contaminating the baseline performance" and had to fix that first (p. 9).

**How this paper sets or evaluates thresholds**

| Where | Rule | Data needed | Sample size | Guarantee |
| --- | --- | --- | --- | --- |
| SimpleRCA metrics (p. 4) | value > 3-sigma bound or P95 of history | historical values of each metric per service | not stated; in their own data the normal window is 4 minutes (p. 12) | none stated |
| SimpleRCA traces (p. 4) | service P95 latency >= a multiple (e.g., 3x) of normal-period P95 | traces from normal and fault periods | not stated | none |
| SimpleRCA logs (p. 4) | count of ERROR/FAIL/EXCEPTION lines > predefined threshold | logs | not stated | none |
| "Pronounced symptom" (p. 7) | fault-period metric or error count > preset threshold, e.g., 2x the average of the preceding normal period | normal + fault period per service | not stated | none |
| Validator, success rate (p. 10) | Z-test for a significant drop | request outcomes before and during the fault | not stated; no alpha | a Z-test assumes independent samples and enough of them; neither is discussed |
| Validator, latency (p. 10) | hard threshold (e.g., 10 s) combined with adaptive statistical thresholds from history | latency before and during | not stated | none |

- There are no statistical guarantees in the paper: no false-alarm rate, no coverage bound, no confidence interval on any bar.
- By construction a P95 bar fires on about 5% of healthy samples for each signal. With many signals per service the alert count is never zero. SimpleRCA sidesteps this by ranking services on alert count instead of deciding healthy or faulty. Our tools make a yes/no decision, so we cannot sidestep it. A higher quantile and a stated minimum healthy sample size are needed on our side.
- Thresholds are never evaluated on their own. Only the end result (Top@K) is scored.

**Evaluation design we could copy**

1. A SimpleRCA-style baseline for every blueprint family: "P95 of healthy data on the single most obvious signal". If our tool does not beat it, the bar and the logic add nothing (p. 4, 6).
2. A Type I/II/III report for our runs: is the signal strong only where the fault was injected, nowhere, or stronger somewhere else (p. 7). Type II runs should be listed and removed or reported apart, since no bar can separate them.
3. Injection validation with a reported pass rate, split by fault family (p. 10, 12-13, Fig. 6).
4. Results per fault family next to the total, because a total hides families where the tool does nothing (p. 14-15).
5. A hand review of the cases where the tool fails, coded into a few named causes (p. 16-17).
6. The warm-up / healthy / fault protocol with a clean restart between runs (p. 12).

**Criticism in the paper that applies to us**

- "Your data is easy." If most of our runs are Type I (one container, one strong signal), then wide separation margins and AUROC near 1.0 are expected and prove little (p. 7-8). We should show the Type split and include runs with propagation or with a bystander that looks worse than the cause.
- "Your injection is tuned to be seen." They state that intensity must avoid both "undetectable weak faults" and "trivially obvious strong faults" (p. 13). Bars validated only on strong injections say nothing about weak ones. This links to (d): vary fault intensity as well as the bar.
- "A simple rule would do as well." We need the baseline in point 1.
- "Assumptions break silently." Their examples: stable request rate (p. 3), faults increase event frequency (p. 17). Our tools have mechanism constants and minimum-evidence floors that encode similar assumptions. A floor that returns "not enough events, so healthy" is the PodKill mistake (p. 17). A floor should return "cannot decide", not "healthy".
- "One system." They admit it for themselves (p. 18). It applies to any bar we calibrate on one application or one host type.
- One point in our favour: they conclude that "one-size-fits-all" fails and call for "fault-aware algorithm design" (p. 18). One tool per fault mechanism, each with its own bars, is that design. But they also show the price: each fault-specific method is good on its own fault type and poor on the rest (p. 16), so cross-fault false alarms must be reported.

**Sentences we could cite**

- For "simple rules are a required baseline and public data is too easy": "simple rule-based methods can match or even surpass complex state-of-the-art (SOTA) models on four widely-used public benchmarks" (p. 2).
- For "fault intensity must be calibrated and reported": "Effective fault injection requires careful calibration of both injection intensity and injection location to avoid undetectable weak faults, unreachable code paths, and trivially obvious strong faults." (p. 13)
- For "per-mechanism tools": "The evidence shows that a "one-size-fits-all" approach is ineffective, highlighting a clear need for fault-aware algorithm design that tailors models to the distinct characteristics of different fault types." (p. 18)

## Terms

- Root cause analysis (RCA): finding which service or component started a failure.
- SOTA: state of the art, the best published methods at the time.
- SimpleRCA: the paper's own baseline; it raises threshold alerts per service on metrics, traces and logs, and names the service with the most alerts.
- 3-sigma rule: flag a value that is more than three standard deviations away from the mean of past values.
- P95: the 95th percentile; 95% of past values are below it.
- Top@K: share of cases where the true root cause is among the method's first K guesses.
- MRR (mean reciprocal rank): average of 1/rank of the true root cause; 1.0 means always ranked first.
- Avg@K: in this paper, a score between 0 and 1 that averages ranking quality over the top K guesses (the definition on p. 4 is loose).
- SLI (service level indicator): a user-facing measure such as request success rate or latency.
- Silent fault: an injected fault that causes no visible change in user-facing SLIs.
- Gray failure: a subtle, partial degradation that standard health checks do not flag.
- Type I / II / III case: the paper's split of fault cases by where the symptom shows: only at the injected service, nowhere, or stronger in other services.
- Symptom drift: the strongest symptom appears far downstream of the real cause.
- Impact-driven validation: keeping an injected fault in the dataset only if it measurably hurts user-facing SLIs.
- Oracle problem: the difficulty of deciding the "true" label; here, using SLIs as the test wrongly marks subtle real faults as ineffective.
- ChaosMesh: an open-source tool that injects faults (kill, stress, network, HTTP, JVM, DNS, clock) into Kubernetes workloads.
- Z-test: a statistical test for whether two rates or means differ by more than chance, valid for large independent samples.
- QPS: queries per second, the request load on the system.
- Service coverage rate: share of the system's services that the workload's requests actually reach.
- Observability blind spot: a fault whose needed signal is missing, in an unmonitored component, or contradicted by another signal.
- Modeling bottleneck: a failure caused by a method's built-in assumption being false for that fault.
- Metastable state: a degraded state that keeps itself going even after the original trigger is gone.
- Stratified random sampling: split the space into groups, then sample randomly inside each group so every group is represented.
- Inductive coding: reading cases one by one and building the categories from what is found, not from a fixed list.
