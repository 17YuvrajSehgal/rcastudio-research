# Finite sample guarantees for quantile estimation: detector threshold tuning (Umsonst, Ruths, Sandberg)

Engine id: P-311

## Citation

- **APA:** Umsonst, D., Ruths, J., & Sandberg, H. (2022). Finite sample guarantees for quantile estimation: An application to detector threshold tuning. arXiv:2105.12239v3 [eess.SY]. {Published journal, volume, pages and DOI: to verify. The PDF only shows the placeholder header "GENERIC COLORIZED JOURNAL, VOL. XX, NO. XX, XXXX 2021".}
- **In-text:** (Umsonst et al., 2022)
- **PDF:** `research-docs/papers/Umsonst_2022_QuantileThresholdTuning.pdf`
- **Version:** preprint, arXiv v3 dated 28 Apr 2022, "Submitted: 09 July 2021" (p. 1). It uses an IEEE journal template but names no journal. Page numbers here (1-8) are the preprint's and may differ from a published version.
- **Cite key:** umsonst2022quantile

```bibtex
@misc{umsonst2022quantile,
  author  = {Umsonst, David and Ruths, Justin and Sandberg, Henrik},
  title   = {Finite sample guarantees for quantile estimation: An application to detector threshold tuning},
  year    = {2022},
  eprint  = {2105.12239},
  archivePrefix = {arXiv},
  primaryClass  = {eess.SY},
  note    = {v3, 28 Apr 2022. Journal, volume, pages, doi: to verify}
}
```

## Why it matters for our paper (2-4 lines)

It gives the formal base for our rule (b): a bar that gives a wanted false alarm rate IS a quantile of the tool's output on healthy data, and the quantile can be taken from sorted healthy samples with no assumption on the distribution (pp. 1, 3). It also tells us how many healthy samples that needs (about 2,180 for a 95% quantile within 1 point, p. 6), and shows the guarantee breaks when samples are correlated (34.1% misses instead of 5%, p. 7). We use it in the method section (how bars are set, how many healthy runs are needed) and in threats to validity (our samples are few and not independent).

## At a glance

| Item | Detail |
| --- | --- |
| Type | theory + method, with a small simulation and one lab experiment |
| Data source | Simulated draws (chi-square with 4 degrees of freedom, Levy, a simulated CUSUM detector) and one real run of the Temperature Control Lab (TCLab: two heaters, two temperature sensors) (pp. 6-7) |
| Scope (country, system, domain) | Control systems / fault and attack detection. Not software systems |
| Period | One real experiment of 15379 s at 1 s sampling (p. 7) |
| Sample size (N, unit) | Simulation: 1000 thresholds per case, each scored on 10^6 fresh samples (p. 6). Real data: 13,601 detector outputs (k = 1779 to 15379), 10000 random train/test splits per quantile level (p. 7) |
| Main method | Threshold = an order statistic (sorted sample) at the wanted quantile. Three distribution-free formulas for how many i.i.d. healthy samples are needed: DKW inequality, Vysochanskij-Petunin inequality, beta confidence interval (pp. 4-5) |
| Evaluation (metric, baseline) | Share of estimated thresholds whose real false alarm rate falls outside the wanted band [target - eps, target + eps]. Must be at most rho. The three formulas are compared with each other. No outside baseline. No detection rate is measured |
| Main finding (one line, with number) | With gamma = 0.95, eps = 0.01, rho = 0.05 the beta formula needs 2180 samples against 18460 for DKW (Fig. 3 legend, p. 6); it holds on i.i.d. data (4.2% and 2.4% outside, p. 6) but fails on correlated data (34.1% outside, p. 7) |

## Section-by-section notes

### Abstract (p. 1)

- The goal is to tune a detector threshold so the false alarm rate is acceptable.
- This is hard because the distribution of the detector output is usually unknown.
- Key idea: the threshold that gives the wanted false alarm rate is a quantile of the output distribution. So estimate the quantile from samples using order statistics (sorted values).
- Three distribution-free guarantees for finite samples: one from the DKW inequality, one from the Vysochanskij-Petunin inequality, one from exact confidence intervals of a beta distribution.
- Checked on simulated data and on real data from the Temperature Control Lab.

### I. Introduction (pp. 1-2)

- Motivation: missed anomalies in critical systems (2003 Northeast Blackout, Ukrainian power grid attack) (p. 1).
- False alarms have a real cost. In a survey, of 460 anaesthetists who said they deliberately turned off an alarm device, 68.2% gave too many false alarms as a reason (p. 1). This is a citable number for "why false alarms matter".
- The ROC curve is named as the usual tool to judge a detector: detection rate against false alarm rate for different tunings (p. 1). The paper does not use it later.
- Three ways to tune from data: supervised (healthy + faulty data), unsupervised, and semi-supervised (healthy data only). The paper takes the semi-supervised way: only nominal (healthy) data (p. 1).
- They use i.i.d. samples of the detector output under nominal behaviour to find a threshold whose false alarm rate is close to the target with high probability (p. 1).
- The open point they attack: "It is not clear though how many samples of the detector output are needed" (p. 1).
- Two contributions: (1) three formulas for the needed sample size; (2) validation with simulated and real data (pp. 1-2).
- The guarantees use only the detector output samples and do not depend on how the detector computes its output (p. 2). This is what makes the result usable for any tool, ours included.
- Related work (p. 2): closed-form tuning under a Gaussian assumption [13]; a distributionally robust approach that needs finite moments [14]; a Wasserstein-distance detector with sample-based tuning that needs a light-tailed input [15]; M-estimation [16]. Their claim: their approach needs no detector structure and no distribution knowledge.
- They also say a minimum sample count matters "so that the detector threshold might be adjusted adaptively over time" (p. 2). The paper does not do adaptive tuning.
- Notation (p. 2): gamma is written as an irreducible fraction n1/n2. Order statistics are the sorted samples, smallest first. (The text says "ith largest element" but the ordering shown is smallest to largest; a wording slip.)

### II. Problem formulation (pp. 2-3)

**A. Tuning detector thresholds**

- Setting: a control loop with an anomaly detector on the controller side (Fig. 1, p. 2). The detector output y_D is one real number. Large means abnormal. Alarm when y_D > J_D (p. 2).
- They note that in other uses a small value can mean abnormal (a similarity score) (p. 2). Their results cover that by symmetry.
- **Assumption 1** (p. 2): under nominal conditions the detector output is a random variable with a continuous CDF. They justify a fixed (stationary) distribution by saying an industrial process is controlled around a steady state (pp. 2-3).
- Trade-off: a large threshold gives few false alarms but usually a lower detection rate (p. 3).
- They do not model anomalies at all. Reason given: the nature of anomalies is mostly unknown, so "it is simpler to focus only on the nominal case" (p. 3).
- Target (eq. 1, p. 3): find the smallest J_D with prob{y_D <= J_D} >= gamma. The false alarm probability is then at most 1 - gamma. Smallest, because a huge threshold trivially meets the false alarm target and kills detection.
- **Assumption 2** (p. 3): the detector output does not depend on the threshold. Detectors with reset (CUSUM or MEWMA with resetting) break this and are left for future work.

**B. The problem of guaranteeing a false alarm rate**

- Definition 1 (p. 3): the gamma-quantile is the smallest value y with F(y) >= gamma. The wanted threshold equals this quantile.
- The estimator (eq. 2, p. 3): sort N i.i.d. healthy samples. The threshold is a weighted mix of two neighbouring sorted values, number floor(N*gamma) and number floor(N*gamma)+1, with weight beta. This is the same form as the quantile functions in common statistics packages [8].
- Important point (p. 3): they do NOT measure how close the estimated threshold value is to the true value. They measure how close the resulting false alarm rate is to the target. Reason: depending on the shape of the distribution, a small change in the threshold value can cause a large change in the false alarm rate.
- **Problem 1** (p. 3): find N such that prob{ |F(estimated threshold) - gamma| <= eps } >= 1 - rho. In words: with probability at least 1 - rho, the real false alarm rate is within eps of the target.
- Asking for a two-sided band (not only "at most") stops the trivial answer of a very large threshold (p. 3).

### III. Finite sample guarantees (pp. 4-6)

**A. DKW inequality (p. 4)**

- DKW bounds how far the empirical CDF from N samples can be from the true CDF: prob{|F - F_N| <= eps} >= 1 - 2*exp(-2*N*eps^2) (eq. 3).
- Proposition 1: N = ceil( ln(2/rho) / (2 * eps^2 * n2) ) * n2. N must be a multiple of n2 so that N*gamma is a whole number.
- It is conservative because DKW covers the whole CDF, while we only need one point (p. 4).

**B. Vysochanskij-Petunin inequality (pp. 4-5)**

- Lemma 1 (p. 4), the most useful fact in the paper: if you sort N i.i.d. samples and take the m-th one, the true CDF value at that sample, F(y_(m)), follows a Beta(m, N+1-m) distribution. Its mean is m/(N+1) and its variance is m(N+1-m) / ((N+1)^2 (N+2)). Neither depends on the data distribution. This is why the result is distribution-free.
- Theorem 1 (p. 4): N = k*n2 - 1, with k = ceil( (1/n2) * ( 4*gamma*(1-gamma) / (9*rho*eps^2) - 1 ) ), threshold = sorted sample number floor(N*gamma)+1. Conditions: 4*gamma*(1-gamma) > 9*rho*eps^2 and rho <= 1/6.
- Chebyshev's inequality would also work, with looser conditions but a larger sample size (p. 5).

**C. Beta confidence intervals (p. 5)**

- Lemma 2 (p. 5): a closed-form confidence interval for a Beta(m, N+1-m) variable, from Thulin [12]. It is correct "up to order O(N^(-3/2))". The interval can be lopsided (lower and upper widths differ).
- Theorem 2 (p. 5): for gamma in [0.5, 1), N = k*n2, with k given by eq. 8 (uses the upper rho/2 quantile of the standard normal, z). Threshold = sorted sample number N*gamma.
- For gamma below 0.5 the same k applies to 1 - gamma (p. 5).

**D. Discussion and comparison (pp. 5-6)**

- Choose eps <= min(gamma, 1 - gamma) so the band stays inside [0, 1] (p. 5).
- All three sample sizes grow with 1/eps^2 (p. 5). Meaning: halving the allowed error in the false alarm rate costs four times the healthy samples.
- They differ in rho: ln(1/rho) for DKW, 1/rho for Vysochanskij-Petunin, z_(rho/2) for beta. The beta one scales best for rho in (0, 0.5] (p. 5).
- Fig. 2 (p. 6): beta gives the smallest N for every gamma tested. Vysochanskij-Petunin beats DKW only when gamma is outside (0.294, 0.706), so only for quantiles near 0 or 1 (p. 6).
- According to [12], the beta bounds are "(nearly) exact if N >= 40" (p. 6).

### IV. Numerical examples (pp. 6-8)

- Code is public: https://github.com/DavidUmsonst/FiniteSampleGuaranteesForQuantileEstimation (p. 6).

**A. Evaluation of sample guarantees (pp. 6-7)**

- Design: estimate the threshold from N samples; repeat N_T = 1000 times; score each threshold's real false alarm rate on 10^6 new samples (p. 6).
- Three cases: (1) i.i.d. chi-square(4), light tail; (2) i.i.d. Levy, heavy tail; (3) the trajectory of a non-parametric CUSUM without reset (eq. 10, delta = 6, input 4-dimensional Gaussian). Case 3 is on purpose NOT i.i.d.: each sample depends on the one before (p. 6).
- Settings: gamma = 0.95, eps = 0.01, rho = 0.05. So the false alarm rate should be in [0.04, 0.06] in 95% of the trials. beta = 0 in eq. 2 (p. 6).
- Only the smallest (N_beta) and largest (N_DKW) sample sizes are tested. Fig. 3's legend gives N_DKW = 18460 and N_beta = 2180 (p. 6).
- Results, i.i.d.: chi-square with N_beta: 4.2% outside (42 of 1000). Levy with N_beta: 2.4% outside. With N_DKW: none outside in both (p. 6).
- Results, correlated CUSUM: with N_beta 34.1% outside; with N_DKW 0.3% outside (p. 7). They state clearly that DKW only passes here because it is conservative, and "in principle there is no guarantee in either case" (p. 7).
- Their fix (p. 7): collect more data than the minimum and randomly subsample an approximately i.i.d. subset. The formulas give the size of the subset, NOT the size of the correlated pool needed. That pool size is left as future work.

**B. Tuning with real data (pp. 7-8)**

- TCLab: two heaters held at 40 C by an LQG controller, 1 s sampling. The residual (measured minus Kalman-predicted) is normalised by an estimated mean and covariance, then fed to the CUSUM of eq. 10 with delta = 3 (p. 7).
- No closed-form threshold is known for this CUSUM, which is why a sample-based rule is needed (p. 7).
- Data: 15379 s. Steady state from about k >= 780. Mean and covariance from the first 1000 steady-state samples (k = 780 to 1779). Detector outputs from k = 1779 to 15379 form the data set D (p. 7).
- Evaluation = Repeated Training/Test Splits [23]: draw N_beta samples from D at random without replacement, set the threshold, compute the false alarm rate on the rest of D. Repeat N_T = 10000 times per gamma (p. 7).
- Nine levels: gamma = 0.95, 0.955, ..., 0.99. eps = 0.01, rho = 0.05. At least 11421 test samples at every level (p. 7).
- Result (Fig. 4): the median false alarm rate sits almost exactly on the target for all nine levels. The worst share outside the band is 4.77%, at target 0.045 (gamma = 0.955) (p. 7). So the 5% promise holds, with little room.
- For gamma = 0.95 (Fig. 5): 4.64% outside the band (p. 7), against 34.1% for sequential sampling in the simulation.
- Their explanation: random picking makes it unlikely that neighbouring (correlated) samples land together in the training set. The test set is still strongly correlated, and the guarantee held on it anyway (p. 7).

### V. Conclusion (p. 8)

- Threshold = quantile. Three guarantees. The beta one scales best and needs the fewest samples.
- "Simulations showed that the i.i.d. assumption is important and can lead to violations of the guarantees." (p. 8)
- Random instead of sequential sampling avoids the problem without changing how the detector runs online (p. 8).
- Future work (p. 8): handle non-i.i.d. output directly instead of by random subsampling; handle non-stationary output distributions; guidance for real-time threshold selection.

### Threats to validity / limitations

- There is no such section. The limits are only in the assumptions (pp. 2-3), the non-i.i.d. discussion (p. 7) and the future work (p. 8).

### Appendices

- None. The paper is 8 pages including references.

## Tables and figures explained

All figures were looked at as rendered page images (pp. 2, 6, 8). The paper has no tables.

- **Fig. 1 (p. 2).** Block diagram: plant, controller, anomaly detector. The detector reads actuator signals and sensor measurements and outputs y_D, compared with J_D. It carries no result.
- **Fig. 2 (p. 6).** Needed sample size (y axis, up to 2.5 x 10^4) against gamma from 0.01 to 0.99, for rho = 0.05, eps = 0.01. Read from the plot (approximate): DKW is a flat line at about 18,500; Vysochanskij-Petunin is an arch that peaks at about 22,000 at gamma = 0.5; beta is a lower arch that peaks at about 10,000 at gamma = 0.5. All arches fall towards 0 at both ends. Meaning: the median is the most expensive quantile to pin down to +-1 point; extreme quantiles need fewer samples for the same absolute eps. But note the catch: near gamma = 0.99 an absolute eps of 0.01 is as big as the false alarm rate itself (band 0 to 0.02), so the "cheap" tail is cheap only because the relative error allowed is huge.
- **Fig. 3 (p. 6).** Three stacked histograms of the real false alarm rate of 1000 thresholds, x axis 0.03 to 0.07, vertical dash-dotted lines at 0.04 and 0.06. Blue = N_DKW = 18460 samples, orange = N_beta = 2180. Top (chi-square) and middle (Levy): blue is a narrow spike at 0.05; orange is wider but mostly inside the lines. Bottom (CUSUM, correlated): orange is spread almost flat over the whole axis, far outside the lines; blue is wider than in the other two but still mostly inside. Meaning: 8.5 times fewer samples (2180 against 18460) is enough when samples are independent, heavy tail or not. With dependent samples the same count gives a false alarm rate that can be anywhere from about 3% to 7% when 5% was asked.
- **Fig. 4 (p. 8).** Nine box plots of the real false alarm rate (y, 0 to 0.08) against the target (x, 0.01 to 0.05), with the +-eps band shaded. Each box sits on the diagonal with its median on the target. Whiskers stay about inside the band; red outlier marks sit above and below it. Meaning: on real, correlated data, random subsampling brings the result back in line with the theory at all nine levels. Worst case 4.77% outside (p. 7), just under the 5% allowed.
- **Fig. 5 (p. 8).** Histogram of 10000 real false alarm rates for gamma = 0.95, bell shape centred on 0.05, lines at 0.04 and 0.06, peak bin a little above 800. 4.64% outside (p. 7). Meaning: compare with the flat orange histogram at the bottom of Fig. 3. Same detector type, same sample count; the only change is random instead of sequential sampling.

## Key findings to cite (with page numbers)

- The threshold that gives an acceptable false alarm rate equals the gamma-quantile of the detector output distribution under nominal conditions (pp. 1, 3).
- For the m-th sorted sample of N i.i.d. samples, F(y_(m)) ~ Beta(m, N+1-m) with mean m/(N+1), whatever the data distribution (Lemma 1, p. 4).
- For gamma = 0.95, eps = 0.01, rho = 0.05: N_beta = 2180, N_DKW = 18460 (Fig. 3 legend, p. 6).
- All three sample sizes scale with eps^-2 (p. 5).
- i.i.d. data, N_beta: 4.2% (chi-square) and 2.4% (Levy) of false alarm rates outside [0.04, 0.06]; allowed 5% (p. 6). Holds for light and heavy tails (p. 7).
- Correlated CUSUM trajectory, N_beta: 34.1% outside; N_DKW: 0.3% outside; "in principle there is no guarantee in either case" (p. 7).
- Real TCLab data with random subsampling: at most 4.77% outside over nine levels; 4.64% at gamma = 0.95 (p. 7).
- Beta bounds are "(nearly) exact if N >= 40" (p. 6).
- 68.2% of 460 anaesthetists who deliberately turned off an alarm device named too many false alarms as a reason (p. 1; from their ref. [3]).

## Quotable sentences

> "A detector threshold that provides an acceptable false alarm rate is equivalent to a specific quantile of the detector output distribution." (p. 1)

> "All three finite guarantees are based on samples from the detector output only and the results are distribution-free and independent of how the anomaly detector determines its output." (p. 2)

> "Since it is simpler to focus only on the nominal case instead of trying to consider all possible anomalous behaviors, we will focus on finding a threshold that guarantees an acceptable false alarm rate." (p. 3)

> "depending on the shape of the probability distribution even small changes from the the [sic] threshold JD can lead to large deviations in the false alarm rate." (p. 3)

> "Therefore, the sample size obtained in Theorem 2 is the smallest sample size that fulfills the probabilistic guarantees given Nbeta i.i.d. samples, but it is sensitive to violations of the i.i.d. assumption." (p. 7)

> "Simulations showed that the i.i.d. assumption is important and can lead to violations of the guarantees." (p. 8)

## Methodology weaknesses and things glossed over

- **Detection rate is never measured.** The paper only controls false alarms. A threshold that meets the false alarm target can still miss every fault. The ROC curve is named on p. 1 and never used. For us this means the paper supports only half of an evaluation.
- **Stationarity is assumed, not tested** (Assumption 1, pp. 2-3). One healthy distribution, fixed in time. Training and test samples come from the same single run of the same rig. Nothing is said about a threshold tuned on one system and used on another. Non-stationary output is future work (p. 8).
- **The real-data check is one rig, one detector, one run** (13,601 samples, p. 7). The 10000 splits all reuse the same pool, so the trials are not independent. 4.77% and 4.64% are close to the 5% limit, with no error bar on them.
- **Random subsampling is a heuristic.** It has no proof. The paper says the formulas give the size of the subset but not the size of the correlated pool needed (p. 7). On the rig the pool was about 6 times the subset (13,601 against 2180); whether a smaller ratio works is unknown.
- **Theorem 2 is called exact but rests on an approximation** "up to order O(N^(-3/2))" (Lemma 2, p. 5). It is backed by a citation saying it is nearly exact for N >= 40 (p. 6), not by a proof here.
- **Small mismatch between theory and experiment.** Theorem 2 needs the threshold to be sorted sample number N*gamma (p. 5). The experiments use eq. 2 with beta = 0 (pp. 6, 7), which is sorted sample number floor(N*gamma)+1. With N = 2180 one position is a tiny shift, but it is not the estimator the theorem covers. Also eq. 2 states beta in (0, 1) (p. 3) while Proposition 1 uses beta in [0, 1) (p. 4).
- **Continuous CDF assumed** (Assumption 1, "for the sake of simplicity", p. 2). Outputs with ties (counts, ratios that are often exactly 0) are not covered. Many of our tools output counts.
- **Absolute eps hides a large relative error in the tail.** With eps = 0.01 and target false alarm rate 0.01 (gamma = 0.99), the allowed band is 0 to 0.02: a factor of two either way. The paper tests this level (p. 7) without comment.
- **gamma must be a "nice" fraction.** N is a multiple of n2 (or one less). For gamma = 0.95, n2 = 20. For gamma = 0.999, n2 = 1000. Not a real problem but it fixes the sample counts one can use.
- **No comparison with other threshold methods** (bootstrap intervals, extreme value / peaks-over-threshold, conformal prediction). Only its own three bounds are compared.
- **Detectors whose output depends on the threshold are excluded** (Assumption 2, p. 3).

## Open questions the paper leaves

- How many correlated samples are needed, not only how many independent ones? (p. 7, stated as future work) - We could report this for our data: how many healthy runs, and how many windows per run, the bars need.
- What happens when the healthy distribution differs between systems or changes over time? (p. 8) - This is exactly our transfer question. Our leave-one-environment-out test would answer it for kernel-trace tools.
- What detection rate do quantile-set thresholds give? Not studied. - We measure it (separation margins, AUROC).
- Does the guarantee survive discrete outputs with ties? Not studied. - We could check on our count-type tools.
- What can be promised with a small N, for example 20 to 50 healthy runs? The paper only solves "given eps, find N". The reverse ("given N, what eps") follows from Lemma 1 but is not worked out.

## How we can use it

- **Related-work sentence (draft):** A threshold that gives a chosen false alarm rate is a quantile of the detector's output on healthy data, and it can be estimated from sorted healthy samples without any assumption on the distribution; the number of independent samples needed grows with the inverse square of the allowed error in the false alarm rate (Umsonst et al., 2022).
- **Method to borrow:** (1) Set each calibrated bar as an order statistic of the tool's healthy output (eq. 2, p. 3). (2) Judge the bar by the false alarm rate it gives, not by its value (Problem 1, p. 3). (3) Use Lemma 1 (p. 4) to state what a given number of healthy runs can promise. (4) Draw calibration samples at random from a larger pool, not as consecutive windows (p. 7). (5) Repeated random train/test splits of the healthy pool, reporting the share of splits whose false alarm rate leaves the band (p. 7, Figs. 4-5).
- **Compare with our results:** No numbers to compare directly (different domain, no detection rate). We can compare design: they report "share of thresholds outside the +-eps band"; we can report the same for our bars on held-out healthy runs.
- **Weakness or reviewer comment of ours it helps fix:** "the bars are hand-fitted" and "how much healthy data does a new site need". {PLAN.md ids: to verify.}

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- No direct link to kernel tracing or RCA. The domain is control systems.
- The real link is statistical. Our blueprint tools turn a kernel trace into one number and compare it with a bar. That is the paper's "detector output" and "threshold". The result does not depend on how the output is computed (p. 2), so it applies to a tool that reads sched_switch events as well as to a Kalman residual.
- The i.i.d. warning applies strongly to trace data. Windows cut from one trace are consecutive samples of one process, like the CUSUM trajectory that gave 34.1% misses (p. 7).

## To verify

- Published venue, volume, pages, DOI. The PDF names no journal.
- The exact curve values in Fig. 2 (read from the plot, approximate).
- PLAN.md ids for the reviewer comments this helps with.
- Our own calculations below (marked "our calculation") are not in the paper. Check them before citing.

## For our threshold method

**How this paper sets thresholds, exactly**

- Rule: bar = the gamma-quantile of the tool's output on healthy data, taken as an order statistic: sort N healthy outputs, take number floor(N*gamma)+1 (eq. 2 with beta = 0, pp. 3, 6).
- Data needed: healthy (nominal) outputs only. No fault data (pp. 1, 3).
- Sample size: N from Theorem 2 (eq. 8, p. 5). For a 95% quantile, false alarm rate within +-1 point, 95% confidence: 2180 independent samples (p. 6). DKW would ask for 18460 (p. 6). N grows with 1/eps^2 (p. 5).
- Guarantee: with probability at least 1 - rho, the real false alarm rate is within eps of the target 1 - gamma (Problem 1, p. 3).
- Assumptions: samples independent and from the same distribution (p. 3); continuous CDF, fixed in time (Assumption 1, p. 2); the output does not depend on the bar (Assumption 2, p. 3). No assumption on the shape of the distribution; heavy tails are fine (p. 7).
- How it evaluates: the share of estimated thresholds whose real false alarm rate is outside the band, on fresh data (simulation, p. 6) or on repeated random train/test splits of one pool (real data, p. 7).

**Which of (a)-(f) it supports or contradicts**

- **(a) classify constants: not addressed.** The paper has one kind of constant only, the calibrated threshold. One side link: the detector's own parameters (delta in the CUSUM, the normalising mean and covariance) are fixed BEFORE the threshold is tuned and from separate samples (k = 780 to 1779 for the normalisation, later samples for the threshold, p. 7). That is the same split as ours: fix mechanism constants first, then calibrate the bar on other data.
- **(b) fixed rule from healthy data, a high quantile: strongly supported.** This is the paper's whole point (pp. 1, 3). It uses gamma from 0.95 to 0.99 (p. 7). It also gives the reason healthy-only is acceptable: the kinds of anomaly are mostly unknown (p. 3). **But the sample size is a problem for us.** 2180 independent healthy samples per bar is far more than our healthy runs per environment. Two honest ways out:
  - State what our N can promise, using Lemma 1 (p. 4). Our calculation, not in the paper: if the bar is the largest of N independent healthy values (m = N), the expected false alarm rate is 1 - N/(N+1) = 1/(N+1). For N = 20 that is about 4.8%; for N = 50 about 2%. The full Beta(N, 1) distribution gives the spread.
  - Or state the eps our N buys. Our calculation from the leading term of Lemma 2 (p. 5): eps is about z * sqrt(gamma(1-gamma)/N). For gamma = 0.95 and N = 100 that is about 0.043, so a "5%" bar could really give about 1% to 9% false alarms.
- **(c) tools output their measured value; margins and AUROC: partly supported.** Assumption 2 (p. 3) needs an output that does not depend on the bar; a tool that reports its raw measured value meets it. The paper names the ROC curve as the standard way to judge a detector (p. 1). It does not compute AUROC or margins, so it gives no support for those beyond the mention. Watch out: if a minimum-evidence floor changes what value a tool reports, the output depends on a constant and Assumption 2 needs a second look.
- **(d) sensitivity, bar x0.5 and x2: mild criticism.** The paper says a small change in the threshold VALUE can give a large change in the false alarm rate, depending on the distribution's shape (p. 3), and for that reason it measures error on the false alarm rate scale, not the value scale. So x0.5 and x2 mean different things for different tools. We should report, next to each scaled bar, the false alarm rate on healthy data (or the healthy quantile the scaled bar lands on).
- **(e) leave-one-environment-out: not supported by evidence here, but motivated.** The paper assumes one fixed healthy distribution (pp. 2-3) and tests only within one run. A different environment is a different distribution, which is outside every guarantee in the paper; the authors list non-stationary distributions as future work (p. 8). So this paper cannot be cited as showing that quantile bars transfer. It can be cited to say the guarantee is per-distribution, which is the reason we need (e) and (f).
- **(f) deterministic per-site calibration script: supported.** The estimator is one sort and one index (eq. 2, p. 3), the form used by standard statistics packages (p. 3), and the code is public (p. 6). The paper's motivation for a minimum sample count is exactly re-tuning (p. 2). One conflict: their fix for correlated data is RANDOM subsampling (p. 7). To stay deterministic we fix the seed, or take a fixed stride that is longer than the correlation length, or use one value per run.

**Evaluation design we could copy**

- Repeated random train/test splits of the healthy pool: calibrate on a random subset, measure the false alarm rate on the rest, repeat many times, report the share of splits outside a stated band (p. 7, Figs. 4-5). They use 10000 repeats.
- A box plot of achieved false alarm rate against target false alarm rate over several quantile levels, with the allowed band shaded (Fig. 4, p. 8). One figure shows whether the rule is calibrated across levels.
- A negative control: run the same rule on sequential (correlated) samples and show it fails (Fig. 3 bottom, p. 6; 34.1%, p. 7). We could show per-window calibration against per-run calibration the same way.
- Test on a light-tailed and a heavy-tailed case (p. 6). For us: tools with well-behaved outputs and tools with rare large spikes.

**Criticism in it that applies to us**

- Independence. Windows from the same trace, and runs taken back to back on the same VM, are not independent. The paper's own correlated case missed the band 34.1% of the time against the promised 5% (p. 7). Any coverage claim of ours must count independent units (runs, or runs on separate days), not windows.
- Sample size. With eps tied to 1/sqrt(N), a few tens of healthy runs cannot pin a 95% or 99% quantile tightly. We must say this and report the uncertainty of each bar.
- Stationarity. A bar calibrated on one environment has no guarantee on another (pp. 2-3, 8).
- Ties. The theory needs a continuous output (p. 2); count-type tool outputs break that.
- False alarms only. A quantile bar says nothing about detection (p. 3). We need the fault-side numbers (margins, AUROC) from our own data.

**Sentences we could cite**

- For rule (b): "A detector threshold that provides an acceptable false alarm rate is equivalent to a specific quantile of the detector output distribution." (p. 1)
- For the threat about correlated samples: "Simulations showed that the i.i.d. assumption is important and can lead to violations of the guarantees." (p. 8)

## Terms

- Quantile (gamma-quantile): the value below which a share gamma of the data falls; the 0.95-quantile has 95% of healthy values under it.
- Order statistic: the i-th value after sorting the samples from smallest to largest.
- False alarm rate: the share of healthy cases in which the detector still raises an alarm.
- i.i.d. (independent and identically distributed): every sample comes from the same distribution and tells nothing about the others.
- Distribution-free: a result that holds for any shape of data distribution, with no assumption such as "Gaussian".
- Finite sample guarantee: a promise that holds for a stated, limited number of samples, not only as the number goes to infinity.
- Empirical CDF: the step function that, for each value, gives the share of samples at or below it.
- DKW (Dvoretzky-Kiefer-Wolfowitz) inequality: a bound on how far the empirical CDF from N samples can be from the true CDF, anywhere.
- Vysochanskij-Petunin inequality: a bound on how far a single-peaked random variable can be from its mean, tighter than Chebyshev's.
- Beta distribution: a distribution on values between 0 and 1; here it describes the true CDF value at a sorted sample.
- Confidence parameter rho and accuracy eps: the guarantee says the false alarm rate is within eps of the target with probability at least 1 - rho.
- CUSUM detector: a detector that adds up deviations over time and alarms when the running sum passes a threshold; its consecutive outputs are strongly correlated.
- Residual: the difference between a measured value and the value a model predicted.
- Semi-supervised tuning: setting the detector using healthy (nominal) data only, with no labelled faults.
- Repeated Training/Test Splits: split one data set at random into a tuning part and a testing part many times and collect the results.
- Stationary: the distribution of the signal does not change over time.
- ROC curve: detection rate plotted against false alarm rate as the threshold is moved.
