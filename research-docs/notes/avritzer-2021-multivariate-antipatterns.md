# Multivariate characterization and detection of software performance antipatterns (Avritzer et al., 2021)

Engine id: P-302

## Citation

- **APA:** Avritzer, A., Britto, R., Trubiani, C., Russo, B., Janes, A., Camilli, M., van Hoorn, A., Heinrich, R., Rapp, M., & Henß, J. (2021). A multivariate characterization and detection of software performance antipatterns. In *Proceedings of the 2021 ACM/SPEC International Conference on Performance Engineering (ICPE '21)*. ACM. https://doi.org/10.1145/3427921.3450246
- **In-text:** (Avritzer et al., 2021)
- **PDF:** `research-docs/papers/Avritzer_2021_MultivariateAntipatterns.pdf`
- **Version:** The PDF carries the ACM reference block (ICPE '21, April 19-23, 2021, Virtual Event, France, 12 pages) but no printed proceedings page numbers. All page numbers below are PDF pages 1-12. The proceedings page range is not in the PDF (to verify).
- **Cite key:** avritzer2021multivariate

```bibtex
@inproceedings{avritzer2021multivariate,
  author    = {Avritzer, Alberto and Britto, Ricardo and Trubiani, Catia and Russo, Barbara and Janes, Andrea and Camilli, Matteo and van Hoorn, Andr{\'e} and Heinrich, Robert and Rapp, Martina and Hen{\ss}, J{\"o}rg},
  title     = {A Multivariate Characterization and Detection of Software Performance Antipatterns},
  booktitle = {Proceedings of the 2021 ACM/SPEC International Conference on Performance Engineering (ICPE '21)},
  year      = {2021},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3427921.3450246}
}
```

`pages` is left empty: the PDF only says "12 pages" (p. 1). To verify.

## Why it matters for our paper (2–4 lines)

- It is a published example of a bar that is **computed from healthy data by a fixed rule**: pass/fail = average + 3 standard deviations of the response time with no load (p. 7). This is the same idea as our step (b). Use it in literature and method.
- It says that earlier antipattern detectors rely on "pre-defined thresholds" (p. 1, p. 3). We can cite this as the state of practice that we want to improve.
- It is also a **warning example**. It has no accuracy numbers, no ground truth, one system, and one hand-set bar (slope 0.1) with no reason given. Our steps (c), (d), (e) fill exactly these holes. Use it in discussion.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method paper with one industrial case study and a small survey |
| Data source | One load-testing session on an Ericsson telecom system, plus a questionnaire (p. 3) |
| Scope (country, system, domain) | One real-time telecom system, more than 20 subsystems, service-oriented architecture, Ericsson (p. 3) |
| Period | Load test in December 2019; workshop in June 2020 (p. 3, p. 8) |
| Sample size (N, unit) | 1 system, 1 load-test session of 21 hours, 7 load levels (40% to 100%, 100% = 16k transactions per second), 12 services; survey: 30 workshop participants, 8 answered (p. 3, p. 8) |
| Main method | Each service becomes one point (normalized distance to baseline, slope of response time against load). Each antipattern becomes one point from an M/G/1 queueing model. A service is matched to the nearest antipattern by Euclidean distance (p. 4-8) |
| Evaluation (metric, baseline) | Big-O complexity compared with the heuristics of Wert's thesis [7]; a perceived-usefulness survey. **No accuracy, precision or recall** (p. 8-11) |
| Main finding (one line, with number) | Online detection cost is O(Φn·N) against O(Φn²) for earlier heuristics; 5 of 12 services named as scalability choke points; 1 antipattern matched (Status Updates to Expensive Database Call) (p. 1, p. 7, p. 11-12) |

## Section-by-section notes

### Abstract (p. 1)

- Earlier antipattern (SPA) detection looks for trends in monitored variables "using pre-defined thresholds" (p. 1).
- Goal: a detection method cheap enough for CI/CD pipelines.
- Method: statistical analysis of load-test response times, layer by layer, then a distance function matches results to antipatterns.
- Results claimed: top five choke-point services found automatically, one SPA found automatically, a survey of domain experts.
- Claim: the method "grows linearly" (p. 1).

### 1. Introduction (p. 1-2)

- Finding scalability choke points is expensive. It needs load tests and expert analysis (p. 1).
- Earlier methods [3, 6-8] search over all candidate antipatterns and all monitored data. With N load tests, M antipatterns and worst heuristic cost H_M, the cost is O(H_M · N) (p. 1).
- Their method costs O(Φn · N). Φn is the length of the response-time series per load test. N is the number of load levels, "which can usually be bound by a small constant" (p. 2).
- Tools used: POSAC (a way to place multi-variable profiles on two axes) and their earlier response-time scalability method [9] (p. 2).
- Seven antipatterns are covered (p. 2):
  - Application Hiccups: repeated violations of the baseline response time.
  - Continuous Violated Requirements: violation at every load level.
  - Traffic Jam: high variability of response time.
  - The Stifle: many short database calls.
  - Expensive Database Call: few long database calls.
  - Empty Semi Trucks: many short messages.
  - The Blob: one component that acts as a central processor.
- Research questions (p. 2): RQ1 how to build such a method for CI/CD; RQ2 its computational complexity; RQ3 its perceived usefulness.
- Note: none of the three RQs asks whether the detection is correct.

### 2. Background and related work (p. 2-3)

- 2.1: a poset is a set where some pairs are ordered. Here service e1 > e2 only if **every** variable of e1 is larger. A Hasse diagram draws this order (p. 2).
- POSAC [10] extends the one-dimension Guttman scale to several dimensions (p. 2).
- 2.2 literature:
  - Design-time detection with first-order logic rules [3]; ranking of antipatterns in Palladio models [4] (p. 2).
  - Test-time or run-time detection with a decision tree of performance problems [5]; load testing plus profiling for Java [6] (p. 2-3).
  - Wert's thesis [7]: uses response time, CPU, network and database utilization, and trend algorithms (p. 3).
  - [3] compares monitored signatures "with predefined thresholds" (p. 3).
  - PADProf [6, 8]: logic-based detection worked on one large Java system, but "additional research and testing was required to generalize the application to other systems" (p. 3).
  - [17]: a framework to inject antipatterns (Ramp, One Lane Bridge) (p. 3).
- Stated gap: no computationally cheap method for CI/CD (p. 3). The gap is about cost, not about how thresholds are set.

### 3. Research design (p. 3)

- 3.1 the case: Ericsson real-time telecom system, more than 20 subsystems, hard performance requirements, "expected to handle millions of users per second" (p. 3). Main parts: network, network interface subsystem, processor subsystem, database.
- 3.2 data:
  - One load-testing session of 21 hours.
  - Load from 40% to 100% in steps of 10%. 100% = 16k transactions per second.
  - Frequency of each load level in real operation: 40% = 0.24, 50% = 0.05, 60% = 0.14, 70% = 0.10, 80% = 0.14, 90% = 0.24, 100% = 0.10 (p. 3). These add to 1.01 (my sum), so they are rounded.
  - Collected December 2019. Covers 12 services.
  - Questionnaire data for RQ3.

### 4. The proposed approach (p. 3-4)

- Figure 1 has five steps (p. 4): (1) extract operational data; (2) "What": compute pass/fail from a baseline measured "under small workload"; (3) "Where": order services in a poset and pick the worst; (4) "How": match to antipatterns; (5) model and simulation, "left as future research".
- Two coordinates per service (p. 4):
  - **Slope**: slope of a linear regression of the maximum response time (y) against load level (x). It says how fast the service gets worse as load grows.
  - **Normalized distance** nd = 2 · M / (M + B), where M is the measurement and B the baseline (Equation 1, p. 4). nd = 1 when M = B, below 1 when better than the baseline, above 1 when worse. It can never reach 2.
- Antipattern characterization is offline. Detection is online and its cost does not depend on the number of antipatterns (p. 4).

### 4.1 SPA characterization (p. 4-5)

- Each antipattern is modelled as a single-server M/G/1 queue (Poisson arrivals, any service-time distribution). Reason given: antipatterns mostly create single-service bottlenecks [20] (p. 4).
- Pollaczek-Khinchine formula: W = λ·X2 / (2(1 − λX)), T = X + W. X and X2 are the first and second moments of service time, λ the arrival rate (Equation 2, p. 5).
- Per antipattern (p. 5):
  - Application Hiccups: M/G/1 with vacations (pauses like garbage collection). Adds V2/(2V) to W (Equation 3).
  - Continuous Violated Requirements: M/D/1 (constant service time) with service time above the baseline.
  - Traffic Jam: M/G/1 with higher variability.
  - The Stifle: M/Ek/1, Erlang with k stages, one stage per serial database call.
  - Expensive Database Call: M/G/1 with a long-tail service time.
  - Empty Semi Trucks: same model as The Stifle.
  - The Blob: same model as Expensive Database Call.
- Two pairs of antipatterns share the same model. They differ only in which service and which numbers were plugged in.

### 4.2 Analytical model parametrization (p. 5-6)

- The authors call this "an illustration of one possible calibration" (p. 5). So the antipattern points are examples, not validated signatures.
- Table 1 (p. 5) gives the model, the real service used, the calibration rule and the moments X, X2. See the table section below.
- Result: Table 2 and Figures 2-3 give each antipattern's (nd, slope) point.
- The authors admit that some antipatterns are clearly separated (Expensive DB Call) and others are "quite close to each other" (The Blob and The Stifle). They write: "There is a need for extending our approach by evaluating accuracy of detection and near neighbours SPA detection" (p. 6).

### 4.3 SPA detection (p. 6-7)

- POSAC meaning of the axes: x (normalized distance) is the impact on the user; y (slope) is the risk that the user will be hit as load grows (p. 6).
- Six steps (p. 7):
  1. Define the scalability baseline, as in [9, 16].
  2. Compute (slope, nd) per service.
  3. Define f(sl, nd) that describes the antipatterns (Figure 3).
  4. Pick the services with the largest impact: the top two rows of the Hasse diagram (Figure 5). For this system: Status-updates, Offline, Resources-update, DB-Data-Management, Recompose.
  5. Define a detection function D(f(sl, nd), s_i(sl, nd)) (Equation 4). Here it is Euclidean distance. Status Updates is matched to Expensive Database Call.
  6. Detection = evaluating D.

### 4.4 Illustration of the proposed approach (p. 7-8)

- **The threshold rule**: pass/fail is "the average + 3 · standard deviations of the no-load response time measurement", taken from [16] (p. 7).
- Four quadrants (p. 8), cut at **slope = 0.1** and **nd = 1**:
  - Low risk / low impact: slope < 0.1, nd < 1.
  - High risk / low impact: slope > 0.1, nd < 1.
  - High risk / high impact: slope > 0.1, nd > 1.
  - Low risk / high impact: slope < 0.1, nd > 1.
- Detection overlays the service points on the antipattern points, after "slope normalization", and uses a distance function (p. 8).
- No reason is given for the 0.1 cut. No units are given for slope.

### 5.1 Evaluation method (p. 8)

- Part 1: Big-O comparison with "some of the algorithms" of [7] (RQ2).
- Part 2: workshop in June 2020 at Ericsson, 30 participants. A questionnaire with 10 questions, 8 on demographics and general opinion, 2 on usefulness. Eight people answered (p. 8).

### 5.2.1 Computational efficiency, RQ2 (p. 9-10)

- In earlier work the training phase "consists mostly of threshold definitions for each of the analyzed SPAs [3, 6-8]" (p. 9).
- Earlier heuristics [7], worst case (Table 5, p. 9): Hiccups Φn², Continuous Violated Requirements Φn², Traffic Jam Φn², Stifle σn·Φn, Expensive DB Call σn·Φn, Empty Semi Trucks τn, Blob δn. Sum: 3Φn² + 2σn·Φn + τn + δn (Equation 5).
- This method: offline O(M·N), which they reduce to O(M) because N is "usually a number less than 10" (p. 10). Online O(Φn·N) (p. 10).
- This is analysis on paper only. No run time was measured.

### 5.2.2 Perceived usefulness, RQ3 (p. 10-11)

- Respondents: 38% testers; 63% have more than 10 years in IT; most have 1 to 5 years in performance testing (p. 10).
- **63% set pass/fail criteria manually** (Figure 11, p. 10).
- Minimum granularity needed: raw log 37%, service 38% (p. 10); the figure shows antipattern level 25% (p. 11).
- Table 6 (p. 11): agreement that the method would reduce cost, raise quality and so on.
- Table 7 (p. 11): biggest challenge is "Analyzing the Performance Test Outcomes" (16%).
- Table 8 (p. 11): 75% rate Traffic Jam and Expensive DB Calls as large impact.

### 6. Threats to validity (p. 11)

- Reliability: several researchers involved; results "verified with the help of Ericsson experts". Survey results depend on who answered.
- Internal: the system may be affected by factors not in the data. Respondent bias.
- Construct: only one method per construct.
- External: "the evaluation used data from just one system from one company" (p. 11). Results are "strongly bound by the context".
- Not mentioned as a threat: no ground truth, no accuracy, the unjustified 0.1 cut, the calibration choices in Table 1.

### 7. Conclusion and future work (p. 11-12)

- Claim: linear O(Φn) against O(Φn²) (p. 11-12).
- Claim: needs only response-time logs, which load tests already have (p. 12).
- Claim: quality, testing cost and reliability each got "over 87%" agree plus strongly agree (p. 12).
- Future work (p. 12):
  - Accuracy analysis on more Ericsson projects, including "the sensitivity of the methodology to different approaches to further assess SPA model calibration".
  - Integration into automated test tools.
  - Simulation with Palladio, injecting antipatterns to "validate recall and precision".
- So accuracy, sensitivity and transfer are all left open by the authors themselves.

### Acknowledgments and references (p. 12)

- Funding: eSulab Solutions, MIUR PRIN SEDUCE, EU Horizon 2020 RADON (grant 825040).
- 27 references. The threshold rule comes from [16] (Avritzer et al., ECSA 2018) and [9] (Avritzer et al., JSS 2020). These two are the real source for the baseline rule; this paper only reuses it.
- No appendix.

## Tables and figures explained

All figures and tables were looked at as page images (pages 4, 6, 7, 8, 10, 11).

- **Figure 1 (p. 4), process diagram.** Five boxes; three are shaded as the paper's contribution (what, where, how). The box labels point to "Equation 1", "Figure 6" and "Figure 7", which do not match the text (the text uses Figure 4/7 for "where" and Figure 6 for "how"). A small sign of a rushed paper.
- **Table 1 (p. 5), how each antipattern was given numbers.**
  - Hiccups: control service, X = 5.01, X2 = 88.1, "add vacation variability".
  - Continuous Violated Requirements: interrogation + c, "add c=5 to baseline", X = 26.95, X2 = 0.
  - Traffic Jam: control, "double variability", X = 5.01, X2 = 177.6.
  - Stifle: interrogation, 10 stages, X = 99.5, X2 = 1089.4.
  - Expensive DB Call: enquiry, "double X", X = 7.2, X2 = 327.6.
  - Empty Semi Trucks: control, 10 stages, X = 50.1, X2 = 276.1.
  - Blob: database management, "double X", X = 6.6, X2 = 71.98.
  - Meaning: every antipattern is a real service of the **same** system with a hand-picked change (double, +5, 10 stages). No units are given. The changes are not justified. These choices decide where each antipattern sits on the map.
- **Table 2 and Figure 3 (p. 6), antipattern points at 90% load.**
  - Hiccups (1.74, 130.42); Continuous Violated Requirements (1.08, 0.00); Traffic Jam (1.72, 260.84); Stifle (1.60, 80.54); Expensive DB Call (1.59, 334.51); Empty Semi-trucks (1.47, 40.55); Blob (1.51, 79.56).
  - Meaning: the nd values of six of seven antipatterns lie between 1.47 and 1.74, a narrow band. Almost all the separation is in the slope. Blob and Stifle differ by 0.09 in nd and about 1 in slope (79.56 against 80.54), so they cannot be told apart in practice.
  - Traffic Jam slope is exactly twice Hiccups (260.84 against 130.42), a direct result of "double variability".
- **Figure 2 (p. 6), antipattern points at loads 40% to 90%.** Each antipattern is a horizontal row of six dots: the slope stays the same and nd grows with load. The Blob moves from about 0.57 to about 1.5 and Expensive DB Call from about 0.58 to about 1.6 (read from the plot). Meaning: at low load some antipatterns sit left of nd = 1, so they would "pass" the baseline. An antipattern's position depends on the load at which you look.
- **Table 3 (p. 7), the 12 real services at 90% load.**
  - Adjustment (0.38, −1.88); Enquiry (1.30, 0.43); Interrogation (1.14, 0.88); Resources Read (0.91, 0.45); Resources Update (0.85, 14.56); Status Updates (1.57, 35.95); Control (1.30, 0.90); DB Data Management (1.46, 1.28); Internal Communication (0.82, 0.13); Offline (1.73, 0.01); Online (0.94, 0.92); Recompose (1.22, 1.35).
  - Meaning (my count from the table): 7 of 12 services have nd > 1, so they fail the baseline at 90% load. 10 of 12 have slope > 0.1, so they are "high risk". A bar that flags 10 of 12 services does not discriminate much.
  - Scale gap: the largest real slope is 35.95; antipattern slopes go up to 334.51 (Table 2). The real services sit almost flat on the antipattern map.
- **Figure 4 (p. 7), services at 90% load with quadrant labels.** Status Updates = high impact, high risk. Resources Update = low impact, high risk. Offline = high impact, low risk. Adjustment = low impact, low risk. Ten of the twelve points are squeezed near slope 0 on a 0-35 axis.
- **Figure 5 (p. 7), Hasse diagram.** Top row: Status-Updates, Offline. Second row: Resources-Update, DB-Data-Manage, Recompose. Bottom: Adjustment. The "top five" are simply the top two rows. No rule is given for why two rows and not one or three.
- **Figure 6 (p. 8), detection overlay.** Antipatterns are drawn as coloured vertical and horizontal lines; services as blue dots; the y axis is "normalized slope" from −0.2 to 1.0. Status Updates sits at about (1.57, 1.0), on the Expensive Database Call lines. A second bubble, "Empty Semi-trucks", has an arrow to DB-Data-Management. The text never mentions this second match; the abstract says one SPA was found.
  - My reading of the plot: service slopes and antipattern slopes seem to be scaled each by their own maximum. Status Updates (35.95, the largest service slope) is at 1.0, and Expensive DB Call (334.51, the largest antipattern slope) is also at 1.0. Traffic Jam's line is near 0.78 (260.84/334.51) and Resources Update is near 0.4 (14.56/35.95). If so, the steepest service always lands at the height of the steepest antipattern. The paper does not state the normalization rule, so this needs checking.
- **Figure 7 (p. 8).** Same points as Figure 4 with lines at nd = 1.0 and slope 0. Axis labels state the bars: "slope > 0.1 failed scalability trend" and "normalized distance > 1 failed performance requirement baseline".
- **Table 4 and Table 5 (p. 9).** Notation and worst-case cost per earlier heuristic. The quadratic term comes from two nested loops over the response-time series. Paper analysis only.
- **Figures 8-12 (p. 10-11), survey pie charts.** Roles: tester 38%, developer 25%, software developer 13%, domain architect 12%, line manager 12%. Performance-testing experience: 1 to 5 years 75%, less than 1 year 12%, more than 10 years 13%. Pass/fail criteria: manually 63%, partially automated 25%, do not specify 12%. With 8 respondents each 12-13% is one person, so "63% manually" is 5 people.
- **Table 6 (p. 11), perceived usefulness** (strongly agree / agree / neutral / disagree): testing cost 25/62/0/13; deployment cost 38/37/13/12; time to deploy 38/37/25/0; software quality 75/12/0/13; power efficiency 13/62/25/0; reliability 63/25/0/12. Meaning: 7 of 8 people agree on the main items and one person disagrees. These are opinions after a workshop talk, not measured benefits.
- **Table 7 (p. 11), challenges.** Top: analysing test outcomes 16%, defining a test strategy 15%, testing done too late 15%. The percentages do not fit 8 single answers, so it was probably multi-choice; the paper does not say.
- **Table 8 (p. 11), perceived impact of each antipattern.** Large impact: Expensive DB Calls 75%, Traffic Jam 75%, Stifle 50%, Hiccups 50%, Continuous Violated Requirements 50%. Empty Semi-Trucks: 50% "don't know".

## Key findings to cite (with page numbers)

- Earlier SPA detectors look for trends on monitored variables "using pre-defined thresholds" (p. 1; repeated p. 3).
- In earlier work the training phase "consists mostly of threshold definitions for each of the analyzed SPAs" (p. 9).
- The pass/fail bar is computed automatically as average + 3 standard deviations of the no-load response time (p. 7).
- A service is described by two numbers: slope of maximum response time against load, and nd = 2·M/(M+B) (p. 4).
- Quadrant cuts are slope 0.1 and nd 1 (p. 8).
- Five of 12 services are named as choke points; one service (Status Updates) is matched to one antipattern (Expensive Database Call) (p. 7).
- Online cost O(Φn·N) against O(Φn²) for earlier heuristics (p. 9-10, p. 11-12).
- 63% of 8 respondents set pass/fail criteria manually (p. 10).
- Accuracy, sensitivity to calibration, and precision/recall by injection are future work (p. 12).
- Evaluation used "just one system from one company" (p. 11).

## Quotable sentences

> "The state of the art on automated detection of SPAs [3, 6–8] contains algorithms that analyze detailed monitoring data to detect trends on several monitored variables (e.g., response time, CPU utilization, number of threads) and using pre-defined thresholds." (p. 3)

> "In the analyzed literature, the training phase consists mostly of threshold definitions for each of the analyzed SPAs [3, 6–8]" (p. 9)

> "calculates the pass/fail criteria as the average + 3 · standard deviations of the no-load response time measurement" (p. 7)

> "Most of the respondents answered that they manually set the pass/fail criteria used in their performance testing efforts (63%, Figure 11)" (p. 10)

> "There is a need for extending our approach by evaluating accuracy of detection and near neighbours SPA detection." (p. 6)

> "the evaluation used data from just one system from one company" (p. 11)

> "Specifically, we would like to investigate the sensitivity of the methodology to different approaches to further assess SPA model calibration." (p. 12)

## Methodology weaknesses and things glossed over

- **No accuracy evaluation at all.** No precision, recall, false-alarm rate or AUROC. The single detection (Status Updates = Expensive Database Call) is not checked against the code or a database trace. The paper only says results were "verified with the help of Ericsson experts" (p. 11), with no detail.
- **No ground truth.** Nobody knows which antipatterns the 12 services really have. So the method cannot be scored.
- **The slope cut of 0.1 has no stated reason and no units** (p. 8). With it, 10 of 12 services are "high risk" (my count from Table 3).
- **The baseline rule assumes a bell-shaped distribution.** Mean + 3 standard deviations has a known false-alarm rate only for roughly normal data. Response times usually have a long right tail. The paper states no guarantee and no assumption.
- **The baseline data is not described.** The rule uses "no-load" response time (p. 7), or "small workload" (p. 4), but the load test starts at 40% (p. 3). How many samples, over how long, and from which run is not said. The details are in [16] and [9].
- **Which measurement M is compared to B is unclear.** Page 4 says maximum response time. Comparing a maximum with a mean + 3 SD bar makes failing easy, which may explain why 7 of 12 services fail.
- **Circular calibration.** The antipattern templates are built from services of the same system that is then tested (Table 1). The "double", "+5" and "10 stages" choices are hand-picked and the authors call them "one possible calibration" (p. 5).
- **Stifle numbers are not explained.** It uses the interrogation service with 10 stages and X = 99.5, while Empty Semi Trucks uses control (5.01) with 10 stages and gets 50.1. The paper does not show how 99.5 follows.
- **Antipatterns overlap.** Blob and Stifle are almost the same point. Two pairs share one queueing model. The authors admit the closeness (p. 6) but still use nearest-neighbour matching, which always returns some antipattern, with no "none of these" option and no maximum distance.
- **Scale mismatch.** Antipattern slopes reach 334.51, service slopes reach 35.95. The match needs a "slope normalization" that the paper never defines (p. 8).
- **Figure 6 shows a second match** (DB-Data-Management to Empty Semi-trucks) that the text does not report.
- **The linear regression has 6 or 7 points** (one per load level). The fit quality is never shown. One high point decides the slope.
- **One load level decides the result.** All service results are for 90% load only. Figure 2 shows nd moves a lot with load.
- **Efficiency is argued, not measured.** No timing. The comparison is with "some of the algorithms" of one thesis [7]. The conclusion says O(Φn) while the analysis gives O(Φn·N).
- **Survey is weak evidence.** 8 of 30 answered, all from the company that hosts the study, after a talk by the authors. "Majority (38%)" is not a majority. "Over 87%" is 87% for two of the three items in Table 6.
- **M/G/1 assumptions are not tested.** Poisson arrivals and a single server are assumed for a system with a load balancer and many subsystems. Validation by simulation is future work (p. 4, p. 12).

## Open questions the paper leaves

- How accurate is the matching? Precision and recall by fault injection are named as future work (p. 12). Our dataset has labelled injections, so our tools can report exactly this.
- How much do the results change when the calibration changes? Named as future work (p. 12). Our step (d) answers this for our bars.
- Does a baseline rule fitted on one system work on another? Only one system here (p. 11). Our step (e) tests this.
- Is mean + 3 SD better or worse than a high quantile for long-tailed timing data? Not discussed. We could compare the two rules on our healthy runs.
- How much healthy data is needed for a stable baseline? Not stated. We could report bar stability against the number of healthy runs.
- What should a detector say when nothing matches? Not handled. Our tools already have a "no finding" outcome.

## How we can use it

- **Related-work sentence (draft):** Detectors of software performance antipatterns have mostly relied on thresholds defined in advance for each pattern (Avritzer et al., 2021). Avritzer et al. (2021) replace one of them with a bar computed from healthy data, the mean plus three standard deviations of the response time without load, but they do not report detection accuracy and they evaluate on a single system.
- **Method to borrow:**
  - The ratio to a healthy baseline, nd = 2·M/(M+B) (p. 4), as a unitless way to report "how far from healthy". It is bounded between 0 and 2, so it is easy to compare across services and sites.
  - The split of offline characterization from cheap online detection (p. 4).
  - Reporting the measured value per service in a table (Table 3), not only pass/fail.
- **Compare with our results:** No accuracy number exists in this paper to compare with. We can only contrast evaluation designs.
- **Weakness or reviewer comment of ours it helps fix:** ids in PLAN.md not checked (to verify). It helps with the expected reviewer comment "your thresholds are hand-fitted": it shows a peer-reviewed precedent for baseline-derived bars, and shows what a paper looks like when sensitivity and transfer are missing.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- No kernel tracing. The method uses only response-time logs from load tests (p. 12).
- Real link 1: the Stifle and Empty Semi Trucks antipatterns (one request fans out into many short calls) are the same behaviour as our `call_fanout` blueprints. The paper models them as k serial stages (p. 5).
- Real link 2: Application Hiccups (pauses such as garbage collection, p. 5) is the same family as our scheduling and stall blueprints. The paper infers it from response time only; a kernel trace can see the pause directly.
- Real link 3: slope of latency against load is a signal we do not use. Our runs are mostly at one load level, so it is not directly usable.
- No link to agentic RCA.

## To verify

- Proceedings page range for ICPE '21 (not in the PDF).
- Whether the PDF is the publisher version or an author copy (no printed page numbers).
- The exact baseline procedure (sample size, duration, what "no-load" means) in [16] Avritzer et al., ECSA 2018, and [9] Avritzer et al., JSS 2020. This paper only names the rule.
- The slope normalization in Figure 6 (my reading: each set divided by its own maximum; the paper does not say).
- Whether Table 7 was a multi-choice question.
- PLAN.md ids for the "hand-fitted thresholds" weakness.

## For our threshold method

### How this paper sets and evaluates thresholds

- **Rule:** pass/fail bar per service = average + 3 · standard deviation of the response time measured with no load (p. 7; "small workload" on p. 4). The rule comes from [9, 16].
- **Data it needs:** response-time measurements of each service in a healthy, unloaded state, plus load-test response times at several load levels. Nothing else (p. 12).
- **Sample size:** not stated for the baseline. The whole study is one 21-hour session, 7 load levels, 12 services (p. 3).
- **Guarantees:** none stated. No false-alarm rate, no confidence level. Mean + 3 SD gives a known rate only if the data is roughly normal; the paper does not state or test this.
- **Other bars:** nd = 1 follows from the definition (measurement equals baseline, p. 4). Slope = 0.1 is fixed by hand with no reason (p. 8). Antipattern templates use hand-picked factors: "double", "c=5", "10 stages" (Table 1, p. 5).
- **Evaluation of the thresholds:** none. No sensitivity test, no second system, no accuracy.

### (a) Classify constants: partial support, by example

- The paper has all three of our classes but does not name them. nd = 1 is a definition-level constant. Mean + 3 SD is a calibrated bar from healthy data. Slope 0.1 and the Table 1 factors are hand-set (p. 4, 5, 7, 8).
- Because it does not separate them, a reader cannot tell which numbers would change on another system. This is a concrete argument for our classification.

### (b) Calibrated bars by a fixed rule from healthy data: supports

- This is the paper's "What" step: "Calculate pass/fail criteria based on automatically computed baseline requirements from load test response time measured under small workload" (p. 4).
- Difference from our plan: it uses mean + 3 SD, we plan a high quantile. A quantile needs no shape assumption, which suits long-tailed kernel timing data. We should say this when we cite the paper.
- The practitioner need is shown: 63% of respondents set pass/fail criteria manually (p. 10; n = 8).

### (c) Tools output the measured value; margins and AUROC: supports the first half only

- The paper reports continuous values per service (Table 3, p. 7) and normalizes them to the baseline (Equation 1, p. 4). This supports "output the value, not only the verdict".
- It reports no separation margin and no AUROC. The authors see that Blob and Stifle are too close (p. 6) but do not measure it. Our margin and AUROC reporting is what is missing here.

### (d) Sensitivity analysis: not done; the authors ask for it

- Future work: "investigate the sensitivity of the methodology to different approaches to further assess SPA model calibration" (p. 12).
- Table 3 shows why it matters: Internal Communication has slope 0.13 against a bar of 0.1, and Offline has 0.01. A bar ×2 (0.2) would move Internal Communication to "low risk". Small bar changes flip labels.

### (e) Leave-one-environment-out: not done; admitted as a threat

- One system, one company (p. 11). The antipattern templates are even calibrated on the same system (Table 1).
- PADProf, cited here, had the same limit: "additional research and testing was required to generalize the application to other systems" (p. 3).
- Supports the need for (e). Nothing in the paper contradicts it.

### (f) Deterministic per-site calibration script: supports

- The baseline rule is deterministic and needs only healthy response times, so it can run in a CI/CD pipeline (p. 4, p. 7).
- The offline/online split (p. 4, p. 9-10) is the same shape as "calibrate once per site, then run the fixed tool".
- The cost argument (linear in the series length, p. 10) supports that per-site calibration can be cheap.

### Evaluation design we could copy

- Very little. Useful pieces only:
  - A per-service table of the measured values next to the bar (Table 3).
  - A scatter plot with the bars drawn as lines, so the reader sees how far each case is from the bar (Figures 4 and 7).
  - A threats section using the Runeson and Höst categories: reliability, internal, construct, external (p. 11).
- Do not copy: Big-O instead of accuracy, a survey as the main evidence, a single load level.

### Criticism in it that applies to us

- "Pre-defined thresholds" as a weakness of earlier detectors (p. 1, p. 3, p. 9). Our about 100 blueprints with fixed bars are in this group until the method (a)-(f) is in place.
- Circular calibration: templates fitted on the same system they are tested on. Our bars were fitted on our own runs; only (e) shows they transfer.
- Nearest-match with no "none" outcome and near-duplicate classes (Blob/Stifle). We should check our look-alike blueprints the same way and report which pairs cannot be separated.
- External validity: one system, one company (p. 11). We have two applications plus partner traces, which is better, but still few environments.

### Sentences we could cite

- For "fixed bars are the state of practice": "The state of the art on automated detection of SPAs [3, 6–8] contains algorithms that analyze detailed monitoring data to detect trends on several monitored variables (e.g., response time, CPU utilization, number of threads) and using pre-defined thresholds." (p. 3)
- For "a bar from healthy data by a fixed rule has precedent": the approach "calculates the pass/fail criteria as the average + 3 · standard deviations of the no-load response time measurement" (p. 7).
- For "practitioners still set bars by hand": "Most of the respondents answered that they manually set the pass/fail criteria used in their performance testing efforts (63%, Figure 11)" (p. 10). Say n = 8 when citing.

## Terms

- Software performance antipattern (SPA): a common bad design or coding habit that makes a system slow, such as one request making many small database calls.
- Normalized distance (nd): 2·M/(M+B), a number that is 1 when the measurement equals the healthy baseline, above 1 when worse, below 1 when better.
- Scalability slope: the slope of a straight line fitted to response time against load level; it says how fast a service gets worse as load grows.
- Pass/fail baseline: the response-time bar a load test must stay under; here it is the mean plus three standard deviations of the response time with no load.
- M/G/1 queue: a model of one server with random (Poisson) arrivals and any service-time distribution.
- Pollaczek-Khinchine (P-K) formula: the closed formula for the average waiting time in an M/G/1 queue, using the mean and second moment of service time.
- M/G/1 with vacations: an M/G/1 queue where the server sometimes pauses (for example for garbage collection).
- Erlang-k (M/Ek/1): a service time made of k steps in a row; used here for one request that makes k serial calls.
- Poset (partially ordered set): a set where some pairs can be ranked and others cannot; here one service ranks above another only if it is worse on both coordinates.
- Hasse diagram: a drawing of a poset with the highest-ranked items on top.
- POSAC (Partial Order Scalogram Analysis by Coordinates): a method from social science that places multi-variable profiles on two axes while keeping their order.
- Big-O complexity: an upper bound on how the number of computing steps grows with the input size.
- CI/CDD pipeline: automated build, test and deploy steps that run many times per day.
- Load level: the share of the maximum request rate used in a test; here 100% is 16k transactions per second.
- The Stifle / Empty Semi Trucks: antipatterns where one operation is split into many small database calls or many small messages.
- The Blob: an antipattern where one component handles most of the messages and becomes a bottleneck.
- Application Hiccups: an antipattern of repeated short periods of slow response, often from pauses such as garbage collection.
- Traffic Jam: an antipattern of highly variable response time caused by queuing at a software resource.
