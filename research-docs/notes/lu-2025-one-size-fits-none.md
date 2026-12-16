# One-Size-Fits-None: slow-fault tolerance and static thresholds (Lu et al., NSDI 2025)

Engine id: P-284

Page numbers below are the printed proceedings pages (359 to 378). PDF page = printed page minus 357 (PDF page 1 is a cover sheet, PDF page 2 is printed page 359).

## Citation

- **APA:** Lu, R., Lu, Y., Jiang, Y., Xue, G., & Huang, P. (2025). One-Size-Fits-None: Understanding and enhancing slow-fault tolerance in modern distributed systems. In *Proceedings of the 22nd USENIX Symposium on Networked Systems Design and Implementation (NSDI '25)* (pp. 359-378). USENIX Association. https://www.usenix.org/conference/nsdi25/presentation/lu
- **In-text:** (Lu et al., 2025)
- **PDF:** `research-docs/papers/Lu_2025_OneSizeFitsNone.pdf`
- **Version:** published (USENIX open-access proceedings copy, with the USENIX cover page). 21 PDF pages. Page numbers are the final proceedings numbers.
- **Cite key:** lu2025onesizefitsnone

```bibtex
@inproceedings{lu2025onesizefitsnone,
  author    = {Lu, Ruiming and Lu, Yunchi and Jiang, Yuxuan and Xue, Guangtao and Huang, Peng},
  title     = {One-Size-Fits-None: Understanding and Enhancing Slow-Fault Tolerance in Modern Distributed Systems},
  booktitle = {22nd USENIX Symposium on Networked Systems Design and Implementation (NSDI 25)},
  year      = {2025},
  address   = {Philadelphia, PA},
  pages     = {359--378},
  publisher = {USENIX Association},
  isbn      = {978-1-939133-46-5},
  url       = {https://www.usenix.org/conference/nsdi25/presentation/lu}
}
```

No DOI is printed in the PDF (USENIX papers usually have none). See "To verify".

## Why it matters for our paper (2-4 lines)

This is the strongest recent evidence that fixed, hand-picked thresholds do not transfer between systems, workloads and hardware. It is a direct criticism of what our blueprint tools do today (fixed bars), so it belongs in the motivation and the threats section of the threshold method. It also gives one evaluation design we can copy (tune in one setting, test in 17 others) and one warning for our "high quantile of healthy data" rule (a quantile alone is not enough, and the wrong signal fails even with a 99.9% bound).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study (fault injection) + small tool (ADR library) |
| Data source | Own fault-injection experiments on CloudLab (CloudLab is named only in the acknowledgments, p. 370) |
| Scope (country, system, domain) | 6 open-source distributed systems: Cassandra 4.0.10, HBase 2.5.6, HDFS 3.3.6, etcd 3.5.10, CockroachDB 23.1.11, Kafka 3.5.0 (Table 1, p. 360). Plus 3 research solutions: Perseus, IASO, Copilot (p. 366-367) |
| Period | Not stated. Code links were accessed Apr 18, 2024 (refs 20-22, p. 371) |
| Sample size (N, unit) | Each experiment repeated 50 times (Fig. 2 caption, p. 362). 13 fault settings per system in the main sweep (4 filesystem delays, 4 packet-loss levels, 5 network delays, p. 360). Clusters of 3-6 nodes, checked again at 10 and 20 nodes (p. 361, 374). HBase tuning: 7,776 configurations, 540 machine hours (p. 363) |
| Main method | Inject one slow fault on one node (network delay, packet loss, filesystem delay) under a standard benchmark; measure throughput drop |
| Evaluation (metric, baseline) | Performance degradation = (avg_normal - avg_slow) / avg_normal x 100%, on throughput (p. 361). For ADR: degradation, time to detect, overhead, against vanilla, 3 static threshold pairs, and IASO (p. 369) |
| Main finding (one line, with number) | All 6 systems detect slowness with static timeouts (Finding 10, p. 365); the same 1 ms network delay costs some systems more than 25% and others need a delay 100x larger (Finding 1, p. 361); a threshold tuned for one workload made HBase fail in 11 of 18 other workload settings (p. 364) |

## Section-by-section notes

### Abstract (p. 359)

- Hardware often "fails slow" (still works, but slowly). How software tolerates this is not well understood.
- They build a testing pipeline that injects many kinds of slow faults under different workloads.
- Result: small changes give very different reactions. Existing slow-fault handling is "mostly controlled by static thresholds", which cannot follow this sensitivity.
- They build ADR, a small library that makes the thresholds adaptive.

### 1. Introduction (p. 359-360)

- Background: fail-slow hardware is common at scale (for example a NIC that suddenly drops 50% of packets) (p. 359).
- The best earlier study (Limplock, 2013) only showed worst cases, for example disk throughput slowed 1000x (p. 359). Hardware and software have changed since.
- Key difficulty: slow faults are "not binary". Even defining "tolerates a slow fault" is hard, because some slowdown is unavoidable (p. 359).
- Headline findings previewed: a 1 ms network fault can cost 25% in some systems, others need 100 ms; a "danger zone" exists where a small rise in severity gives a large rise in damage, and it is narrow; a milder fault can hurt more than a severe one (p. 359).
- The unifying claim: slow faults are non-binary AND dynamic and sensitive (to workload, severity, duration). Developers only handle the non-binary part. Handling is "controlled by static, over-conservative thresholds, which are only triggered by the most severe slow faults" (p. 359). Even when thresholds are exposed as parameters, users find them hard to tune and cannot change them at run time (p. 360).
- ADR claim: degradation "significantly reduced by 65% on average with low overhead, compared to using static thresholds" (p. 360). See weaknesses: the 65 figure in Section 6 is one example, not an average.
- Testing claim: developers only unit-test slow handling with a worst-case value (p. 360).
- Code: https://github.com/OrderLab/xinda (p. 360).

### 2. Methodology (p. 360-361)

- **Systems:** six, in Java, Go and Scala, latest stable versions at study time (Table 1, p. 360).
- **Benchmarks:** standard ones instead of hand-made micro-benchmarks: YCSB (read-only, write-only, mixed), etcd's v3 benchmark, sysbench for CRDB, MRBench and TeraSort for HDFS, OpenMessaging for Kafka (p. 360).
- **Load:** tuned so all nodes are highly used: "if one node crashes, the throughput of the remaining nodes does not increase significantly" (p. 360). Meaning: the system is run near saturation, so any slowdown shows up in throughput. This makes the degradation numbers larger than they would be on a lightly loaded system.
- **Fault injection:** at the filesystem and network layer, not in hardware. Tools: blockade (uses Linux `tc`) for network, charybdefs (FUSE) for filesystem (p. 360, Appendix A p. 374).
- **Severity levels and why:** packet loss 1%, 10%, 40%, 70%; network delay 100 us, 1 ms, 10 ms, 100 ms, 1 s; filesystem delay 1 ms, 10 ms, 100 ms, 1 s. Each range is backed by a field study (Azure 2% to 100% loss; Microsoft tail latency ms to thousands of ms; Alibaba slow disks hundreds of us to nearly 1 s) (p. 360). Good practice: severity levels come from field data, in 10x steps.
- **Location:** one node per experiment; leader or follower where roles are fixed (HBase, HDFS, etcd); an arbitrary node for CRDB, Kafka, Cassandra (p. 360).
- **One fault at a time,** justified by field data: Alibaba, 248 K SSDs over 10 months, 304 fail-slow drives, all on different nodes; Nutanix, 39 K nodes over 7 months, 232 independent tickets (p. 361).
- **Duration:** from 30 s to the whole experiment (p. 361).
- **2.1 Pipeline** (Fig. 1, p. 361): init, 30 s warm-up (excluded from analysis), injection, recovery. Client runs on a separate node. 3-6 node clusters; 10 and 20 nodes in Appendix B.
- **2.2 Data collection** (p. 361): throughput time series and tail latency from benchmark logs. Main metric is the degradation formula above. The "normal" level is the same run's own pre-fault average. So each run is its own baseline.

### 3. Nuanced Slow-Fault Tolerance (p. 361-364)

**3.1 How systems react to varying slow faults (p. 361-362, Fig. 2)**

- Finding 1: same fault, very different effect. CRDB and etcd need 100 ms of delay for a >25% drop; Cassandra, HBase and Kafka need only 1 ms. Cassandra, HBase, Kafka reach 70% degradation at 10 ms (p. 361).
- Implication (p. 361): infrastructure and systems are monitored separately with "one-size-fits-all alerts", which miss small faults that are damaging for a particular system. They ask for "System-specific and cross-layer slowness monitoring".
- Finding 2: degradation is not monotonic in severity. CRDB filesystem delay: 44% at 1 s, less than 48% at 10 ms. Kafka: 68% at 1 s vs 74% at 10 ms. etcd leader: more packet loss gives less degradation, because a very slow leader misses heartbeats and gets replaced (p. 362).
- Finding 3: within one system, fault types differ "by up to 10x". Examples given: CRDB filesystem 47% vs network delay 13% (3.6x); etcd delay 45% vs packet loss, 1.7x (p. 362). No 10x example is shown in the text.
- Finding 4: a slow follower can hurt more than a slow leader in etcd: 45% vs 31% under packet loss (1.5x), up to 68% (p. 362). Cause is in 4.2.2.

**3.2 Do resource limits amplify slow faults? (p. 362, Fig. 3)**

- Finding 5: more CPU makes normal performance better but the same fault worse. etcd, 10 ms delay, 32 GB: degradation 7%, 26%, 72% at 1, 2, 5 cores. Reason: baseline request latency falls from 74 ms to 10 ms with more cores, so a fixed 10 ms delay is a larger share (p. 362). Memory hardly matters (etcd is CPU-bound).
- Implication: "The slow-fault alerting and actions need to be resource-aware and recalibrate upon resource changes." (p. 362)
- What it means: degradation is a ratio against the healthy baseline. When the baseline moves, any bar expressed in absolute units stops meaning the same thing.

**3.3 How workloads affect slow tolerance (p. 362-363, Fig. 4, Table 2)**

- Finding 6: effect depends strongly on workload, up to 7.2x in Raft-based systems. etcd at 10 ms delay: 85% (read-only), 18% (mixed), 15% (write-only), a 5.7x spread. Kafka async 20% vs sync 3% (6.7x). Cassandra and HBase vary less (1.3x and 1.1x on average) (p. 363).
- Finding 7: "danger zones". Defined as the severity range where degradation goes from 10% to 50% (p. 363). etcd read-only: 1 ms to 2 ms (text) / 0.5-2 ms leader, 1-3 ms follower (Table 2). Cassandra: 0.2-3 ms, 0.1-2 ms, 0.1-1 ms for read, mixed, write (p. 363).
- Implication: danger zones are narrow ("only a few milliseconds of delay or less than a few percentage points of packet loss"), so early alerting on them needs fine-grained monitoring (p. 363).

**3.4 Does tuning configurations help? (p. 363-364, Fig. 5)**

- They tune HBase for a 100 ms network delay. Keyword search for "slow" and "timeout" gives 120 places; 10 configurable settings (used in 43 files) are kept. 7,776 combinations, 540 machine hours (p. 363).
- Best combination: 27% degradation instead of 98% with defaults, on the tuned workload (p. 363).
- Then the same best configuration is tested on 18 workload settings (3 thread counts x 2 record counts x 3 patterns). It gives >90% degradation on read-only workloads. With 32 clients it gives 48%, while a "suboptimal" configuration gives 34% (p. 364).
- Worse: HBase fails at least once in 11 of the 18 settings, all heavier than the tuned one. Worst case: 35 of 50 runs fail (read-only, 1M records, 32 threads) (p. 364).
- Finding 8: tuning helps only "within controlled environments" and can harm availability elsewhere. Implication: "Relying on static, fine-tuned configurations makes a system's slow-fault tolerance fragile." (p. 364)

**3.5 Can tail latency capture slow faults? (p. 364, Fig. 6)**

- Finding 9: tail latency under-reports slow faults because the slow period produces few samples and the normal period produces many.
- etcd, 10 ms delay on the leader, 150 s runs: p99.9 rises by only 0.4 ms to 7.2 ms (0.3% to 5.5%) as the fault lasts 30 s to 150 s, while throughput degradation is about 40% for every duration (p. 364, Fig. 6b read from the image).
- Concrete case from Copilot's MultiPaxos evaluation: a 90 s fault in a 100 s run gives 900 latency samples; the 10 s normal part gives 300K (p. 364). So p99 is set by the normal part.
- p99 only shows the fault when degradation is severe (>=83% Cassandra, >=68% Kafka, >=98% HBase) and long (>=90 s Cassandra, >=120 s Kafka and HBase) (p. 364).
- They recommend throughput degradation as an extra signal.

**3.6 Other findings (p. 364):** pointers to Appendix E (recovery time), F (residual impact), G (versions).

### 4. Current Practices to Handle Slowness (p. 365-366)

**4.1 Detection (Table 3, Fig. 7, p. 365)**

- Finding 10: "All studied systems use static timeouts."
- Common two-stage logic: a warning threshold (WT); then either a count of warnings (WC) or a larger fatal threshold (FT) triggers a stronger action (p. 365).
- Values: Cassandra slow query 500 ms; CRDB disk write 5 s warn / 20 s fatal; CRDB log flush 10 s / 20 s; etcd /livez 5 s, count 3; HBase WAL sync 100 ms, count 100 in one minute, fatal 10 s; HDFS 30 s; Kafka 30 s / 2 min (Table 3, p. 365).

**4.2 Mitigation (p. 365-366)**

- 4.2.1, Finding 11: leader re-election only helps when the fault is bad enough to break heartbeats (etcd heartbeat timeout 100 ms; CRDB lease interval 6 s). Mild faults stay under the bar and hurt for the whole duration (p. 365).
- 4.2.2, Finding 12: the gRPC client balancer keeps its connection to a mildly slow etcd follower because the keepalive still passes. Server knows, client does not (p. 365).
- 4.2.3, Finding 13: HBase's log-roll trigger (sync > 10 s, or more than 100 slow syncs of >100 ms in one minute) is too conservative. With a 1 s delay for 60 s (degradation >98%) only 32 slow syncs were counted, so the log roll never fired (p. 366). Reason: the system is so slow that it cannot even produce 100 events in the window. A count threshold assumes a healthy event rate.
- 4.2.4, Finding 14: newer practice is "fail early" (kill the slow process, for example CRDB `maxSyncDuration=20s`). Risk: cascading failures; telling a truly severe fault from noise is hard (p. 366).

**4.3 Testing (p. 366)**

- Slow-fault handling is tested with unit tests that `sleep` past the threshold (for example `sleep("30s")` in etcd) and assert the action. No system uses end-to-end fault injection.
- Finding 15: tests cover "the functionality instead of the effectiveness and robustness of their triggering conditions in practice".

### 5. State-of-the-Art Solutions (p. 366-367, Fig. 8)

- **Perseus** (offline, storage devices): fit a polynomial regression of latency vs throughput on healthy data, take the 99.9% prediction upper bound, flag points above it. Re-implemented and applied to HBase end-to-end latency and throughput. It "fails to detect slow faults in HBase even under our most severe delay of 1 s" (p. 366). Reason: for SSDs a fault raises latency while throughput stays moderate; in HBase a 10 ms delay already cuts throughput by 83%, so the faulty points move to a region where the fitted bound is very loose (p. 366, Fig. 8a).
- **IASO** (peer comparison of timeout counts): depends on the systems' own timeouts. HBase only emits many timeouts once delay reaches 100 ms (its own 100 ms threshold), so IASO misses milder faults (p. 367, Fig. 8b).
- **Copilot** (two leaders): 35% degradation even at 100 us; best only at 10 ms. Cause: three static settings, a 10 ms fast-takeover timeout, a 100 ms heartbeat interval, a 1 s heartbeat-missing interval (p. 367, Fig. 8c).

### 6. An Adaptive Fail-Slow Detection Library (p. 367-370)

**6.1 Limits of existing solutions (p. 367):** Perseus and IASO treat the system as a black box for operators. The authors want detection inside the code, at function-call level.

**6.2 ADR (p. 367-369, Fig. 9, Fig. 10)**

How ADR sets its threshold, exactly:

- It wraps an existing comparison `X > T` where `X` is a traced variable (for example WAL sync time) and `T` the old static threshold (Fig. 10, p. 369).
- **Value window:** each new `X` goes into a sliding window. Until the window is full, the old static `T` is used. After that the threshold is the 99th percentile of the window, `X_p99` (p. 368).
- **Frequency window:** update frequency = 1 s / (time since last update). Upper and lower bounds are mean + 1 standard deviation and mean - 1 standard deviation of the frequency window (p. 368).
- **Decision:** a value above `X_p99` is marked slow only if the frequency is also falling. Frequency up for a while = heavier workload, reset all windows. Frequency down for a while + values slow for a while = fatal. Frequency down but values normal = lighter workload, reset (p. 368).
- **Window length:** 10 x current frequency, so about 10 seconds of samples (p. 368).
- **"For a while":** more than half of the most recent `n` records, with `n` = number of updates in the last second (p. 368).
- `isFatal()` also fires "if the latest value exceeds the default threshold" (p. 369). So the old static fatal bar stays as a fallback.
- Why the second signal: "This does not mean ADR will always treat 1% of total responses as slow" (p. 368). A p99 bar alone flags 1% of healthy samples by construction; the frequency check removes those.
- Limitations stated by the authors (p. 369): cannot detect faults present at start-up; may misclassify a fault that starts exactly at a workload change; assumes developers know where to check.

**6.3 Evaluation (p. 369-370, Fig. 11-13, Table 4)**

- ADR is about 400 lines, in Java and Go, put into HBase and CRDB. In HBase 57 candidate variables were found, 9 fit and are traced (p. 369).
- Each run 5 minutes, fault for 2 minutes starting at 90 s, 50 repeats (p. 369).
- Baselines: vanilla; Static-1 (1 ms / 10 ms), Static-2 (10 ms / 100 ms), Static-3 (100 ms / 1 s) (Table 4, p. 369); IASO with reboot and with shutdown, tuned by the authors.
- HBase, 100 ms delay: vanilla 97%, ADR 32%, Static-2 37%, IASO-RB 38%, IASO-SD 54% (p. 369).
- CRDB averages: vanilla 52%, Static-2 3%, Static-3 44%; ADR "a 7% performance gain" (p. 370).
- Across workloads (100 ms delay): ADR lowers degradation from 98% to as low as 10%. It does nothing for read-only workloads because all traced variables are on the write path (p. 370). Reductions: 16-80% (mixed) and 43-90% (write-only) in HBase; 20-96% and 5-66% in CRDB (p. 370).
- Zero cluster failures with ADR, against the failures of the tuned static configuration in 3.4 (p. 370).
- Time to detect: 1.3 s (mixed) and 0.9 s (write-only) on average (p. 370).
- Overhead: 2.8% on average (p. 370).
- Workload switch at 120 s (Fig. 13): throughput with and without ADR is about the same (p. 370).

### 7. Related Work (p. 370)

- Failure studies in general; then complex failure modes: gray failure, partial failure, metastable failure, limplock, silent semantic violations; fail-slow hardware studies.
- Their position: they move from hardware to the effect on software, and from worst cases with micro-benchmarks (Limplock) to many severities with realistic workloads.
- Tolerance techniques: speculative execution, Copilot, DepFast.

### 8. Conclusion (p. 370)

- Existing efforts "do not accommodate the highly dynamic and sensitive characteristics of slow faults". A simple adaptive design helps.
- No separate threats-to-validity or future-work section exists in the paper.

### Appendix A. Fault injection tools (p. 374)

- blockade = Docker-based, uses Linux `tc` for delay, loss, partition. charybdefs = FUSE filesystem with a Thrift RPC interface.

### Appendix B. Larger cluster size (p. 374-376, Fig. 14-18, 20)

- Checks Findings 1-7 on CRDB and etcd at 10 and 20 nodes.
- etcd leader, mixed workload, network delay 100 us / 1 ms / 10 ms / 100 ms / 1 s: 3 nodes 0.5%, 2%, 19%, 75%, 96%; 10 nodes 0.5%, 1%, 9%, 51%, 88%; 20 nodes 0.1%, 0.3%, 7%, 46%, 74% (p. 374). Meaning: bigger clusters absorb the same fault better, so absolute numbers do not transfer across cluster sizes, only the shape does.
- 10-node CRDB read-only: 82% at 100 ms filesystem delay vs 34% at 1 s (2.4x), so non-monotonic again (p. 374).
- B.2 (Fig. 17, p. 375): 1 s delay on etcd leader. 20 nodes, 32 GB: 76%, 82%, 67% at 1, 2, 5 cores. The authors call this "consistent with our Finding 5". See weaknesses.
- B.3 (p. 375-376): 10-node etcd at 10 ms: 84%, 9%, 4% for read / mixed / write (up to 21x). Danger zone for 10-node etcd read-only on the follower: 10 ms to 50 ms (p. 376). Compare 1-3 ms at 3 nodes (Table 2). So the danger zone itself moves by about 10x with cluster size.

### Appendix C, D (p. 376, Fig. 19, 21)

- Diagrams only: leader re-election when heartbeats fail; gRPC balancer sticking to a slow but alive node.

### Appendix E. Time to recover (p. 376-377, Fig. 22)

- Recovery time = time until throughput is again above avg_normal - sd_normal (one standard deviation below the pre-fault mean) (p. 376).
- Delay faults: about 0.8 s (network) and 1.0 s (filesystem) on average. Packet loss: 0.8 s, 3.6 s, 7.1 s at 10%, 40%, 70% (p. 377).
- More degradation does not mean longer recovery: CRDB 22% at 1 ms recovers in 0.92 s, 72% at 1 s recovers in 0.78 s (p. 377).

### Appendix F. Residual impact (p. 377-378, Fig. 23)

- Ratio avg_residual / avg_normal. etcd follower after 70% loss: 77% of normal. CRDB and Cassandra overshoot (1.13x, 1.08x), Kafka 1.4x because buffered messages flush after the fault (p. 377-378).

### Appendix G. Cross-version analysis (p. 378, Fig. 24, Table 5)

- etcd 3.0.0 (2016), 3.4.0 (2019), 3.5.10 (2023); HDFS 3.0.0 (2017), 3.2.1 (2019), 3.3.6 (2023). Degradation hardly changes across versions. "there is no significant improvement in the slow-fault tolerance of these systems over time" (p. 378).

## Tables and figures explained

All figures and tables below were looked at as rendered page images.

- **Table 1 (p. 360):** the six systems, versions, benchmarks.
- **Fig. 1 (p. 361):** timeline of one run: init, warm-up, fault window (flexible start and length), recovery. Throughput is sampled the whole time.
- **Fig. 2 (p. 362):** the main result. Bars = % throughput lost, per system, for 13 fault settings; darker = more severe; error bars are 95% confidence intervals over 50 repeats. What it means: there is no single delay value that is "bad" for all systems. HDFS bars stay low (roughly under 25%) for all faults; HBase and Cassandra are near 100% from 10 ms of network delay. Several groups (CRDB filesystem, etcd leader packet loss, Kafka) go down again at the highest severity. Some error bars are wide (CRDB, etcd, Kafka), so single-run conclusions would be unsafe.
- **Fig. 3 (p. 362):** heat map, etcd degradation by CPU cores (1, 2, 5) and memory (8, 16, 32 GB) for four faults. Rows (memory) are almost identical; columns (CPU) differ a lot: 10 ms delay gives 7-9% at 1 core and 72-75% at 5 cores. At 100 ms delay everything is 78-97%, so the effect saturates. Meaning: the same fault looks 10x worse on a faster machine because the healthy baseline is faster.
- **Fig. 4 (p. 363):** degradation vs network delay 0-10 ms, per workload. Cassandra curves rise steeply from 0 and are close together. etcd read-only jumps to about 50% by 2 ms; mixed and write-only stay under about 20% up to 10 ms. The pink box marks the 10%-50% band.
- **Table 2 (p. 363):** danger zones per system and workload. Units: ms of network delay, % packet loss. Most are 1-3 units wide. "N/A" = no steep region (CRDB and etcd with writes, Kafka batch, HDFS). Meaning: for a bar placed on fault severity, the safe margin between "fine" and "half the throughput gone" is often a factor of 2 to 10 only.
- **Fig. 5 (p. 364):** top: degradation of the tuned HBase configuration in 18 workload settings; the blue bar (the tuned setting: mixed, 10K records, 8 threads, as read from the image) is about 27%, read-only bars are near 100%. Bottom: failed runs out of 50; red appears in 11 settings. Meaning: a threshold set that was the best of 7,776 on one setting is among the worst on others.
- **Fig. 6 (p. 364):** (a) p90 to p99.99 latency vs fault duration; bars barely move, the relative increase panel stays within about -5% to +15% with wide error bars. (b) throughput degradation is about 40% for every fault duration from 30 s to 150 s. Meaning: the latency quantile misses a fault that costs 40% of throughput.
- **Table 3 / Fig. 7 (p. 365):** the static thresholds in each system and the shared warn / count / fatal logic. The values span 100 ms to 2 min with no stated derivation.
- **Fig. 8 (p. 367):** (a) Perseus: healthy points (blue) at 10K-13K ops/s around 1 ms; fitted upper bound rises steeply toward zero throughput; faulty points sit at low throughput and high latency, on or under the line, so none are flagged. (b) IASO: timeouts per second stay near 0 for 1 ms and 10 ms, about 3-5 for 100 ms (my reading), about 25-30 for 1 s. (c) Copilot vs MultiPaxos vs EPaxos: Copilot has the smallest degradation only at 10 ms; at >=200 ms Copilot is above 90%.
- **Fig. 9 (p. 368):** ADR flow: value window and p99, frequency window and mean +/- std bounds, two state checkers.
- **Fig. 10 (p. 369):** the two-line change in HBase (`isWarn`, `isFatal`).
- **Table 4 (p. 369):** the three static threshold pairs, each 10x the previous.
- **Fig. 11 (p. 369):** HBase degradation per method at 1 ms, 10 ms, 100 ms, 1 s. Static-1 is marked "Failed" in all four groups (cluster failure). At 1 ms all methods look about equal (near 47%, my reading), so ADR gives no visible gain there. At 10 ms ADR is lower than the others but with a very wide error bar. At 100 ms and 1 s ADR is about 30%. Vanilla and Static-3 stay near 97-100% at 100 ms.
- **Fig. 12 (p. 369):** HBase + ADR in 18 workload settings. (a) read-only bars near 100% (no help); mixed and write-only mostly 10-50%, with two bars near 75-80%. (b) time to detect: off the chart (5 s or more) for read-only; mostly under 3 s otherwise; dashed line near 1 s. (c) overhead between about -1% and 8%, dashed average 2.8%.
- **Fig. 13 (p. 370):** throughput over time with a workload switch at 120 s; ADR and vanilla lines overlap, with one short dip for ADR after the switch in each panel (my reading).
- **Fig. 14, 15 (p. 375):** etcd at 10 and 20 nodes, same shape as Fig. 2: read-only is hit hardest, packet loss >=10% is near 80-100%.
- **Fig. 16 (p. 375):** CRDB filesystem delay at 10 and 20 nodes; the 1 s bar is lower than the 100 ms bar; wide error bars at 20 nodes.
- **Fig. 17 (p. 375):** etcd, 1 s delay, by CPU and memory. 10 nodes: all cells 84-90% (saturated, no trend). 20 nodes: 64-93% with no clear direction.
- **Fig. 18, 20 (p. 376):** etcd degradation vs delay up to 1 s at 10 and 20 nodes, leader and follower. Read-only saturates near 100% by about 100 ms; mixed and write-only rise slowly.
- **Fig. 19, 21 (p. 376):** logic diagrams, no data.
- **Fig. 22 (p. 377):** recovery time; under 2 s for delays, up to about 20 s for 70% packet loss with very wide error bars.
- **Fig. 23 (p. 377):** residual ratio; near 1.0 for most, Kafka about 1.4-1.6, etcd follower and HBase below 1 after 70% loss.
- **Fig. 24 / Table 5 (p. 378):** degradation by version; bars are nearly the same across versions.

## Key findings to cite (with page numbers)

- All six studied systems detect slowness with static timeouts (Finding 10, p. 365).
- A 1 ms network delay degrades Cassandra, HBase and Kafka by more than 25%; CRDB and etcd need 100 ms for the same effect (p. 361).
- etcd under a 10 ms delay: 7%, 26%, 72% degradation with 1, 2, 5 CPU cores, because the healthy request latency drops from 74 ms to 10 ms (p. 362).
- etcd under a 10 ms delay: 85%, 18%, 15% degradation for read-only, mixed, write-only workloads (p. 363).
- Danger zones (10% to 50% degradation) are often only a few ms of delay or a few points of packet loss wide (p. 363, Table 2).
- Best of 7,776 HBase configurations for one fault and workload (27% vs 98% default, 540 machine hours) fails at least once in 11 of 18 other workload settings; worst case 35 of 50 runs fail (p. 363-364).
- p99.9 latency rises only 0.3% to 5.5% under a 10 ms injected delay; a 90 s slow period gives 900 samples against 300K from 10 s of normal operation (p. 364).
- HBase's "100 slow syncs in 60 s" trigger saw only 32 slow syncs during a 1 s delay that cost more than 98% of throughput (p. 366).
- A 99.9% prediction bound fitted on healthy latency-vs-throughput data (Perseus) detected no slow fault in HBase, even at 1 s delay (p. 366).
- ADR (p99 of a sliding window, cross-checked with update frequency): HBase at 100 ms delay goes from 97% to 32% degradation; best static pair 37% (p. 369). Detection in 0.9-1.3 s; 2.8% overhead (p. 370).
- Slow-fault tolerance did not improve across versions of etcd (2016-2023) and HDFS (2017-2023) (p. 378).

## Quotable sentences

> "The existing slowness handling mechanisms are controlled by static, over-conservative thresholds, which are only triggered by the most severe slow faults." (p. 359)

> "Infrastructures (e.g., network) and systems (e.g., a database) are often monitored independently and use one-size-fits-all alerts." (p. 361)

> "The slow-fault alerting and actions need to be resource-aware and recalibrate upon resource changes." (p. 362)

> "Relying on static, fine-tuned configurations makes a system's slow-fault tolerance fragile." (p. 364)

> "Tail latency is not always reliable in capturing slow faults. The latency measurements are prone to under-representing the severity of slow faults due to the dilution by abundant measurements from the normal (fast) period." (Finding 9, p. 364)

> "Current testing of slow-fault handling mechanisms focuses on the functionality instead of the effectiveness and robustness of their triggering conditions in practice." (Finding 15, p. 366)

> "ADR calculates the 99th percentile as an adaptive threshold. This does not mean ADR will always treat 1% of total responses as slow." (p. 368)

## Methodology weaknesses and things glossed over

- No detection accuracy numbers: no false-alarm rate, precision, recall or AUROC for ADR or any baseline. ADR is judged only by end-to-end throughput after mitigation. We cannot tell how often ADR fires on a healthy system.
- No fault-free control runs for ADR are reported, apart from the workload-switch plot (Fig. 13) which shows throughput only.
- ADR has its own fixed constants: p99, mean +/- 1 standard deviation, window = 10 x frequency, "more than half", n = last second of updates (p. 368). None is justified or varied. The paper criticises static thresholds and then adds five of them, one level up.
- ADR keeps the old static threshold as a fallback (before the window fills, and inside `isFatal`) (p. 368-369). So the static bar is not removed, only supplemented.
- The static baselines are three points 10x apart (Table 4). A finer sweep might find a static pair as good as ADR. In CRDB, Static-2 already gives 3% degradation against ADR's 7% gain (p. 370), so the gap is small there.
- "Always better even than the optimal static settings" (p. 369): in Fig. 11 at 1 ms all bars look equal, and at 10 ms ADR's error bar is very wide. The claim is stronger than the figure.
- The "65%" number: Section 1 says degradation is "reduced by 65% on average" (p. 360); Section 6.3 gives 65 as one example (97% to 32% at 100 ms, which is 65 percentage points) (p. 369). No average of that size is computed in the text.
- Finding 3 says "up to 10x" but the examples are 3.6x and 1.7x (p. 362).
- Appendix B.1 has sentences that do not match their own numbers: packet loss 10% and delay 37% is described as "much more sensitive ... to packet loss than network delay" (p. 374); and a 100 ms delay on "the leader or the follower" gives "8% and 51%" while a few lines above the 10-node leader value at 100 ms is 51% (p. 374). The order of leader and follower is unclear.
- Appendix B.2: 76%, 82%, 67% for 1, 2, 5 cores is not increasing, and the 10-node panel is flat at 84-90%, yet it is called consistent with Finding 5 (p. 375). The fault there is 1 s, which saturates; the 10 ms case that showed the effect was not repeated.
- Faults are injected with `tc` and FUSE, not real slow hardware. Real fail-slow faults are often intermittent; these are constant.
- The load is tuned to near saturation (p. 360). Degradation percentages would be smaller, and danger zones wider, on a lightly loaded system.
- Hardware of the test machines is not described (CloudLab appears only in the acknowledgments).
- ADR was integrated into 2 of 6 systems; it does not help read-only workloads (p. 370).
- Perseus was moved from device level to end-to-end system level before being judged (p. 366). That is outside what it was designed for, so "fails" is partly a result of the port.
- No threats-to-validity section.

## Open questions the paper leaves

- How often does an adaptive percentile bar fire on healthy runs? Our tools output measured values, so we can report this directly (false alarms on healthy runs, per environment).
- Does a bar calibrated on healthy data in one environment hold in another, when expressed relative to that environment's own baseline? The paper shows absolute bars do not transfer; it does not test relative ones. Our leave-one-environment-out design can answer this.
- How sensitive is ADR to its own constants (p99 vs p95 vs p99.9, 1 vs 2 standard deviations)? Not tested. Our x0.5 / x2 analysis is the kind of check that is missing here.
- Can kernel-level signals (run-queue wait, block I/O latency, TCP retransmits) see a mild slow fault that application timeouts miss? The paper asks for "cross-layer slowness monitoring" (p. 361) and does not build it. This is what our kernel-trace blueprints do.
- What is the smallest number of healthy samples needed for a stable p99 bar? The paper uses about 10 seconds of samples with no analysis.

## How we can use it

- **Related-work sentence (draft):** Lu et al. (2025) inject slow faults into six distributed systems and find that all of them detect slowness with static timeouts, that the same fault has very different effects across systems, workloads and hardware, and that a threshold set tuned for one workload caused failures in 11 of 18 others. This motivates setting bars from each site's own healthy data instead of fixing them by hand.
- **Method to borrow:** (1) the "tune in one setting, test in all others" experiment of Section 3.4; (2) severity sweeps in fixed steps taken from field data, with 50 repeats and 95% confidence intervals; (3) the danger-zone idea (severity range between 10% and 50% effect) as a way to report how much margin a bar has; (4) each run uses its own pre-fault window as the baseline.
- **Compare with our results:** our per-blueprint separation margins can be set next to their danger-zone widths (Table 2): a margin smaller than about 2x is in the range where they see systems tip over. We can also report false alarms on healthy runs, which they do not.
- **Weakness or reviewer comment of ours it helps fix:** to verify against PLAN.md (ids not checked here). It answers the expected question "why not simply hand-tune each bar?" (Section 3.4) and "why calibrate per site?" (Findings 1, 5, 6).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Injection uses Linux `tc` (netem) through blockade, the same mechanism as our network fault recipes. Their severity grid (100 us to 1 s delay; 1% to 70% loss) is a field-backed grid we can reuse for intensity calibration (p. 360).
- "System-specific and cross-layer slowness monitoring is needed" (p. 361) is a direct argument for kernel-level evidence next to application signals.
- Finding 9 (latency quantiles diluted by the healthy period) applies to any blueprint tool that takes a quantile over a whole trace window. A fault that slows the system produces fewer events, so its share of the samples falls. Tools should compare windows of equal time, not pool all events.
- Finding 13 (a count threshold that cannot be reached because the system is too slow to produce events) applies to our minimum-evidence floors: a floor like "at least N events" can hide the worst cases.
- Finding 2 (non-monotonic effect, because a recovery mechanism kicks in at high severity) is a warning for RCA: a more severe fault can look milder in application metrics. Kernel evidence of the fault itself (queueing delay, drops) does not have this problem.
- Mild faults on a faster machine look worse (Finding 5). Our single-host and multi-host environments have different baselines, so relative measures are needed.

## To verify

- DOI: none printed in the PDF. Check whether USENIX or DBLP lists one before adding a `doi` field.
- The exact tuned workload in Fig. 5 (blue bar) was read from the image as mixed / 10K records / 8 threads; the text does not state it.
- Values marked "my reading" in the figures section were read from the rendered images, not from text.
- PLAN.md weakness ids for the "How we can use it" section.
- Machine specifications of the CloudLab nodes: not in the paper; check the artifact repository if needed.

## For our threshold method

**How this paper sets or evaluates thresholds**

- *What it studies:* static thresholds in six systems (Table 3, p. 365). No derivation rule is given for any of them; the authors call them "empirical" (p. 366).
- *What it proposes (ADR, p. 368):* bar = 99th percentile of a sliding window of the variable's own recent values. Data needed: the variable's own history on that node, about 10 seconds of samples (window = 10 x updates per second). Before the window is full, the old static bar is used. A value above the bar counts only if the update rate has also fallen below mean - 1 standard deviation; "sustained" = more than half of the last second's samples.
- *Sample size:* not analysed. The window is whatever 10 seconds gives (for example 10K samples at 1 K updates/s, 1K at 100/s).
- *Guarantees:* none. No false-alarm bound, no statistical statement. The only stated property is informal: p99 alone would flag 1% of samples, and the frequency check is meant to stop that (p. 368).
- *Assumptions:* the recent window is healthy (a fault present at start-up is not detected, p. 369); workload changes show up as a change in update rate, and faults do not start exactly at such a change (p. 369).
- *How it evaluates:* end-to-end throughput degradation after mitigation, time to detect, overhead; 50 repeats; 4 severities x 18 workload settings; baselines are 3 static pairs 10x apart and IASO (p. 369-370). No accuracy metrics.

**Which of (a)-(f) it supports or contradicts**

- **(a) classify constants: supports, indirectly.** Table 3 (p. 365) mixes what we would call calibrated bars (100 ms slow sync) with evidence floors (100 slow syncs per minute, 3 failed checks). The paper treats them all the same way and shows both kinds fail (p. 366). ADR itself keeps fixed constants (p99, 1 standard deviation, 10x, "more than half") without comment. That is a good example for why a classification is needed: some constants are part of the mechanism and some depend on the site, and a paper should say which is which.
- **(b) bars from healthy data by a fixed rule (high quantile): supports, with two warnings.** Support: ADR is exactly "a high quantile of the unit's own recent data", and it beats hand-set bars (p. 369). Warning 1: a quantile bar alone gives a fixed share of false alarms on healthy data; the authors needed a second, independent signal and a persistence rule (p. 368). Warning 2: Perseus's 99.9% bound from healthy data found nothing, because the fault moved the system to an operating region the healthy data never covered (p. 366). A healthy-data quantile only works if the measured value under fault leaves the healthy range in the direction the bar watches.
- **(c) tools output the measured value; report margins and AUROC: neither supported nor contradicted by a result, but the gap helps us.** The paper reports no accuracy metric at all. Its dose-response curves (Fig. 4, Table 2) show why margins matter: the step from 10% to 50% effect is often within a factor of 2-10 in severity. One caution from Finding 2 (p. 361-362): the effect is not monotonic in severity, so a measured value may fall again for the most severe faults. AUROC over mixed severities can hide this; report it per severity level too.
- **(d) sensitivity analysis (x0.5, x2): supports.** Their static baselines differ by 10x and the outcome goes from "cluster fails" (Static-1) to "fault not handled" (Static-3) (Fig. 11, p. 369). Section 3.4 shows the best of 7,776 settings is fragile (p. 364). They do not test small changes around a bar, and they do not test ADR's own constants. Our x0.5 / x2 check is finer than theirs and fills that gap.
- **(e) leave-one-environment-out: supports strongly.** Section 3.4 is a "fit on one, test on the rest" experiment over 18 workload settings, with the result that the fitted configuration fails in 11 of them (p. 364). Findings 1, 5, 6 and Appendix B show the three axes along which a bar breaks: system, hardware resources, workload, cluster size (p. 361-363, 374-376). Those are the axes our held-out environments should cover.
- **(f) deterministic per-site calibration script: supports the per-site part, challenges the "calibrate once" part.** "recalibrate upon resource changes" (p. 362) supports calibration per site. But the paper's main point is that even a per-site bar goes stale when workload or resources change (p. 360, 364). ADR recalibrates continuously and resets on workload change. For us: calibrate from the healthy part of the same run or the same deployment state, record the conditions (cores, load level) with the bar, and say when it must be re-run.

**Evaluation design we could copy**

- Fit bars in one environment, test in every other one, and report both miss rate and failures (their Fig. 5, p. 364). This is leave-one-out in the direction "train on one"; we can run both directions.
- Severity grid in fixed multiplicative steps taken from field studies (p. 360), so each blueprint is tested on mild faults and not only on strong ones.
- 50 repeats per cell with 95% confidence intervals (Fig. 2). We will have fewer repeats; say so.
- Report the range of severity between "no effect" and "large effect" per fault (danger zone, p. 363) next to our separation margin.
- A workload-change control (Fig. 13, p. 370): show the tool does not fire when only the load changes.

**Criticism in the paper that applies to us**

- Our bars are static thresholds, the paper's main target (p. 359-360). We need to show that after per-site calibration they are not "one size".
- Over-conservative bars catch only severe faults (Finding 13, p. 366). Bars fitted on strong injections would have the same problem. Test on mild intensities.
- Validation on worst-case inputs proves the code path, not the bar (Finding 15, p. 366). Our fault recipes at one fixed intensity are close to this.
- Count-based floors can be unreachable under the fault (32 of 100 needed events, p. 366). Check each minimum-evidence floor against the slowest faulty runs.
- Quantiles over a window that mixes healthy and faulty time are diluted (Finding 9, p. 364). Check every tool that takes a percentile over the whole trace.
- A tuned bar looks best where it was tuned (Finding 8, p. 364). Any bar we adjusted after seeing our own runs must be re-tested on runs it has not seen.

**Sentences we could cite**

- For the motivation: "The existing slowness handling mechanisms are controlled by static, over-conservative thresholds, which are only triggered by the most severe slow faults." (p. 359)
- For per-site calibration: "The slow-fault alerting and actions need to be resource-aware and recalibrate upon resource changes." (p. 362)
- For not hand-tuning: "Relying on static, fine-tuned configurations makes a system's slow-fault tolerance fragile." (p. 364)

## Terms

- Fail-slow (slow fault): a component that still works but much more slowly than normal, instead of stopping.
- Limplock: a state where one slow component makes a whole cluster crawl.
- Performance degradation (in this paper): the share of normal throughput that is lost during the fault, in percent.
- Danger zone: the range of fault severity over which the loss goes from 10% to 50%.
- Static threshold / static timeout: a fixed number in code or configuration that decides when something counts as slow.
- Warning threshold, warning count, fatal threshold (WT, WC, FT): the three fixed numbers in the common two-stage detection logic (warn once, then act after many warnings or one very large value).
- Tail latency (p99, p99.9): the response time that only the slowest 1% (or 0.1%) of requests exceed.
- Dilution (of a percentile): when the slow period produces few samples, the percentile is set by the many normal samples and hides the fault.
- Raft: a common protocol where one leader node orders all writes and followers copy them.
- Leader re-election: followers pick a new leader when the old one stops sending heartbeats.
- Heartbeat / keepalive: a small periodic message that shows a node or connection is alive.
- Write-ahead log (WAL) and log roll: the file where changes are written first; rolling closes it and starts a new one, in HBase on other data nodes.
- Fail early (escalation to fail-stop): killing a very slow process on purpose so the rest of the system treats it as crashed.
- ADR (Adaptive Detection at Runtime): the paper's library that replaces a fixed bar with the 99th percentile of recent values, checked against the rate of updates.
- Update frequency (in ADR): how many times per second the watched variable gets a new value; a fall suggests a fault or a lighter load.
- Perseus: an earlier detector for slow storage devices that fits latency against throughput on healthy data and flags points above an upper bound.
- IASO: an earlier detector that compares timeout counts between peer nodes.
- Copilot: a consensus protocol with two leaders, built to tolerate one slow node.
- blockade / charybdefs: the tools used to inject network faults (via Linux tc) and filesystem faults (via FUSE).
- YCSB: a standard benchmark for key-value and database systems with read, write and mixed workloads.
