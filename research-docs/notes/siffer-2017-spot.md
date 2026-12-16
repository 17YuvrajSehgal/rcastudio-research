# SPOT / DSPOT: thresholds from extreme value theory (Siffer et al., KDD 2017)

Engine id: P-281

## Citation

- **APA:** Siffer, A., Fouque, P.-A., Termier, A., & Largouet, C. (2017). Anomaly detection in streams with extreme value theory. In *Proceedings of the 23rd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD '17)* (pp. 1067-1075). ACM. https://doi.org/10.1145/3097983.3098144
- **In-text:** (Siffer et al., 2017)
- **PDF:** `research-docs/papers/AnomalyDetectionInStreamsWithExtremeValu.pdf`
- **Version:** published (ACM proceedings copy, 9 pages). Page numbers below are the proceedings pages 1067-1075 (PDF page 1 = p. 1067, PDF page 9 = p. 1075).
- **Cite key:** siffer2017spot

```bibtex
@inproceedings{siffer2017spot,
  author    = {Siffer, Alban and Fouque, Pierre-Alain and Termier, Alexandre and Largouet, Christine},
  title     = {Anomaly Detection in Streams with Extreme Value Theory},
  booktitle = {Proceedings of the 23rd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD '17)},
  year      = {2017},
  pages     = {1067--1075},
  publisher = {ACM},
  address   = {Halifax, NS, Canada},
  doi       = {10.1145/3097983.3098144}
}
```

## Why it matters for our paper (2-4 lines)

This is the standard reference for "set the threshold by a rule, not by hand". The user gives a risk q, and the method computes the bar from healthy-looking data. It is the one method that claims it can put a bar ABOVE the largest value ever seen, which is what we would need with few healthy runs. But it needs about 1000 independent samples of one stream, and it gives no error bar on the result. So for us it is a method to cite and to compare against in the method and related-work sections, not one we can use as-is on tens of runs.

## At a glance

| Item | Detail |
| --- | --- |
| Type | method (two algorithms: SPOT, DSPOT) with a small empirical check |
| Data source | synthetic Gaussian noise; MAWI network captures; ACE satellite magnetic field (SPIDR); EDF stock price from Google Finance (pp. 1073-1074) |
| Scope (country, system, domain) | one univariate, unimodal time series at a time; network security, physics, finance |
| Period | MAWI 17 and 18 Aug 2012; magnetic field 1 Jan to 1 Jun 1995; EDF 6 to 9 Feb 2017 (pp. 1073-1074) |
| Sample size (N, unit) | synthetic: 15000 values x 100 runs; MAWI: 1000 calibration windows of 50 ms, then one 15-minute capture; magnetic: 2000 calibration + 15801 values; EDF: 1062 calibration + 379 values (pp. 1073-1074) |
| Main method | Peaks-over-threshold: fit a Generalized Pareto Distribution to the values above a high quantile t, then extrapolate to the quantile for risk q (eq. 1, p. 1069) |
| Evaluation (metric, baseline) | relative error of the threshold vs the true Gaussian quantile; TPR/FPR and one ROC curve on MAWI; two plots judged by eye. **No baseline method is compared.** |
| Main finding (one line, with number) | On MAWI at q = 10^-4: "a true positive rate equal to 86% with less than 4% of false positives" (p. 1073) |

## Section-by-section notes

### Abstract (p. 1067)

- Most outlier detectors need a hand-set threshold or an assumed distribution.
- The paper proposes a detector for a streaming univariate series, built on Extreme Value Theory (EVT).
- Claim: no hand-set threshold and no distribution assumption. "the main parameter is only the risk, controlling the number of false positives" (p. 1067).
- They say the method is useful more widely "for automatically setting thresholds" (p. 1067). This is the part we care about.

### 1. Introduction (pp. 1067-1068)

- The problem is stated exactly (p. 1067): for a stream of iid observations X_t, find a threshold z_q so that the probability of X_t > z_q is lower than q, "for q as small as desired".
- Note the word **iid** is already in the problem statement. Independence is assumed from line one.
- The motivating story is the 1953 North Sea flood. The wave height is X_t and the dike height is z_q. Engineers had to pick a dike height for waves never seen before. That is the same shape as our problem: a bar for a healthy value larger than any we recorded.
- Main contribution: outlier detection for "high throughput streaming univariate and unimodal time series" (p. 1067). **Unimodal** is a stated limit, said once and never tested.
- Two algorithms: SPOT for a stationary stream, DSPOT for a stream with drift (pp. 1067-1068).
- Second contribution: two numerical improvements to the GPD fit (p. 1068).

### 2. Related work (p. 1068)

- Their definition of an anomaly follows Chandola et al.: normal data sits in high-probability regions, anomalies in low-probability regions.
- Distance-based stream methods (STORM, CORM, DBOD-DS) "need user defined thresholds which could be a real hindrance in practice" (p. 1068).
- Statistical methods assume a distribution (Gaussian, mixture).
- The key sentence for us is about Laxhammar and Falkman's conformal-style method: its probability threshold is "lower-bounded by 1/(k + 1) where k is the number of training elements. Thus it needs a huge training sample if we want a very low false positive rate" (p. 1068). This is the same 1/(n+1) limit we already took from Bates 2023 and Umsonst 2022. SPOT is presented as the way around it.

### 3. Background (pp. 1068-1070)

- Why not an empirical quantile: for rare or never-seen events "the empirical method will not give accurate estimation (an unprecedented event would have a probability equal to zero)" (p. 1068).
- **3.1 Extreme value distributions (pp. 1068-1069).** The Fisher-Tippett-Gnedenko result: under "a weak condition", the maximum of many iid values follows one family of distributions (EVD), whatever the original distribution. One number, the extreme value index gamma, sets the tail shape. Table 1 (p. 1069): gamma > 0 heavy tail (Frechet), gamma = 0 exponential tail (Gamma; the Gaussian also has gamma = 0, p. 1068), gamma < 0 bounded tail (Uniform).
- **3.2 Power of EVT (p. 1069).** It is the max-version of the central limit theorem. Estimating gamma directly is hard. Hill's and Pickands' estimators "give good results only for certain tail behaviors" (p. 1069).
- **3.3 Peaks-over-threshold (p. 1069).** Pickands-Balkema-de Haan theorem: the amount by which a value exceeds a high threshold t follows a Generalized Pareto Distribution (GPD) with shape gamma and scale sigma, in the limit as t goes to the end of the distribution. This gives equation (1):

  z_q ≈ t + (sigma/gamma) * ( (q*n/N_t)^(-gamma) - 1 )

  where t is the high initial threshold, n the number of observations, N_t the number of peaks (values above t), q the risk.
- What equation (1) means in plain words: N_t/n is the measured share of values above t. q divided by that share says how much rarer the target is than "above t". The fitted tail shape then says how far above t you must go to be that much rarer. Nothing in the formula stops z_q from being larger than the largest observed value. This is the extrapolation.
- The theorem is a limit statement ("t → tau"). At a finite t the GPD is only an approximation. The paper gives no bound on that approximation error.
- **3.4 Maximum likelihood (pp. 1069-1070).** gamma and sigma are fitted by maximum likelihood on the excesses Y_i = X_i - t. The likelihood assumes "n independent realizations" (p. 1069).
- Convergence (p. 1070): "In a strict GPD case", the estimate converges to a Gaussian as N_t → ∞ when gamma > -1/2, at rate sqrt(N_t). So the accuracy depends on **the number of peaks N_t**, not on n. With t at the 98% quantile, N_t is about 2% of n. And the guarantee is asymptotic and only for data that is exactly GPD.
- **Grimshaw's trick (p. 1070).** The two-parameter fit is reduced to finding the roots of one scalar equation u(x)v(x) = 1. All roots must be found and the one with the best likelihood kept.

### 4. Our contribution (pp. 1070-1072)

- **4.1 Initialization / Algorithm 1 POT (p. 1070).** Take n observations. Set t to a high empirical quantile. Collect the excesses over t. Fit the GPD. Compute z_q from equation (1). Return z_q and t.
- **4.2 (p. 1070).** The initial batch "is not labeled and is not considered as a ground truth". They call it "a calibration step", not training. So the batch may contain anomalies, and the paper does not study what that does to the fit.
- **4.2.1 SPOT, stationary case (pp. 1070-1071, Algorithm 2).**
  - Calibrate on the first n values, "n ∼ 1000" (p. 1070).
  - For each new value: above z_q → flag as anomaly, and do NOT use it to update the model. Between t and z_q → a "peak": add to the peak set, refit, update z_q. Below t → normal, only the counter goes up.
  - Only the peaks are stored, so memory is small.
  - Stated condition: "the stream must contain values from the same distribution, so this distribution cannot been time-dependent (what we call stationary)" (p. 1070).
  - Works the same way for lower bounds, and both sides can be run together (p. 1071).
- **4.2.2 DSPOT, drifting case (pp. 1071-1072, Algorithm 3).**
  - SPOT cannot follow, for example, "a mid-term seasonality" (p. 1071).
  - DSPOT runs SPOT on X'_i = X_i - M_i, where M_i is the moving average of the last d **normal** values. Flagged anomalies do not enter the window, so the window "might be non continuous" (p. 1071).
  - The stationarity assumption moves from X_i to the residual X'_i (p. 1071).
  - It adds one parameter, d, the window size. The real threshold at time i is M_i + z_q (p. 1071).
  - So DSPOT only removes a moving LEVEL. If the spread of the data changes over time, the residuals are still not stationary. The paper does not say this.
- **4.3 Numerical optimization (p. 1072).**
  - Proposition 4.1 narrows the interval where the roots can be, with a short proof.
  - Roots are found by minimising the sum of w(x_k)^2 with L-BFGS-B from k ≈ 10 starting points spread over each interval, with epsilon ≈ 10^-8. They say Grimshaw's own routine can give "uncertain results" because it needs a sign change that is not checked (p. 1072).
  - This is a numerical search. It is repeatable only if the starting points are fixed. It can miss a root; the paper does not report how often.
- **4.3.3 Initial threshold t (p. 1072).** "its value is not paramount except that it must be 'high' enough". Higher t = lower bias but fewer peaks = higher variance. t must be below z_q. "In practice we set t to a high empirical quantile (98%)". A smarter choice by mean excess plot "is less stable and likely to output absurd values". No experiment varies t.

### 5. Experiments (pp. 1072-1075)

- Code is public (reference [1], github.com/Amossys-team/SPOT, p. 1075).
- **5.1 Reliability (p. 1073, Figure 5).** q = 10^-3. Gaussian white noise, 15000 independent values, true quantile z_th ≈ 3.09. Batch sizes n = 300, 500, 1000, 2000, 5000, each run 100 times. Metric: mean of |z_SPOT - z_th| / z_th. They conclude the error "is low and decreases", all curves meet, so "n is not a paramount parameter", but n must not be too small "otherwise the initialization step is likely to fail because of a lack of peaks to perform the GPD fit. Generally, we use n ≃ 1000" (p. 1073).
- **5.2.1 Intrusion detection (p. 1073, Figure 6).** MAWI captures, 15 minutes a day. Feature: ratio of SYN packets in 50 ms windows. Calibrated on the last 1000 values of 17/08/2012, run on 18/08/2012. Flagging every flow in a triggered window gives TPR 86% with under 4% false positives at q = 10^-4.
- **5.2.2 q as false-positive regulator (pp. 1073-1074, Figure 7).** A ROC curve from varying q. "Values of q between 10^-3 and 10^-5 allow to have a high TPr while keeping a low FPr: this leaves some room for error when setting q" (p. 1073).
- **5.3.1 Magnetic field with DSPOT (pp. 1073-1074, Figure 8).** n = 2000 calibration, 15801 values after, q = 10^-3, d = 450. No labels. "After 9000 minutes, the upper bound seems higher than expected" (p. 1074). Reason given: early peaks leaned upward, later ones downward, and DSPOT "keeps a global memory of all peaks encountered". Suggested fix: keep only the last k peaks. Not implemented or tested.
- **5.3.2 Stock prices with DSPOT (p. 1074, Figure 9).** EDF price per minute. 1062 calibration values (6 to 8 Feb 2017), 379 test values (9 Feb), q = 10^-3, d = 10. It flags the drop around 11:00 after a plant explosion. One event, judged by eye.
- **5.4 Performance (pp. 1074-1075, Table 2).** Laptop i5-5300U, 8 GB. 100 Gaussian runs of 15000 values, q = 10^-3, n = 1000, d = 50 for the drift runs. They conclude it handles "more than 1000 values a second" (p. 1075). The peak set grows without limit; it "could be upper-bounded" like a wide sliding window "without loss of accuracy" (p. 1075). That last claim is not tested.

### 6. Conclusion (p. 1075)

- Claims: no distribution assumption, no hand-set threshold, first use of EVT for outliers in streams ("To the best of our knowledge").
- Future work: "extend this work to the multivariate case and to non-iid observations" (p. 1075). This is the authors saying the method as published is for iid data.
- They name "automatic thresholding" as an immediate use, saying it "can provide thresholds with strong statistical guarantees" (p. 1075). The paper never states these guarantees as a theorem or a confidence interval.

### Appendices

None. The paper ends with the reference list on p. 1075.

## Tables and figures explained

All figures and tables were looked at as rendered page images.

- **Table 1 (p. 1069).** Three tail shapes and their gamma. Meaning for us: the method covers heavy, exponential and bounded tails with one formula. Many of our tool outputs are bounded (ratios in 0..1, like their SYN ratio), which is the gamma < 0 case.
- **Figure 1 (p. 1069).** Tail curves for gamma = 1, 0, -0.8. The gamma = -0.8 curve hits zero near x ≈ 1.25; the gamma = 1 curve is still about 0.13 at x = 6. Meaning: a small error in the fitted gamma moves a far-out quantile a lot. The extrapolated bar is only as good as the estimate of gamma.
- **Figure 2 (p. 1069).** A sketch only: the GPD is fitted to the far tail of an unknown curve. No data.
- **Figure 3 (p. 1071).** Sketch of calibration then stream, with t (peaks line) below z_q (flag line).
- **Figure 4 (p. 1071).** Sketch of DSPOT: the bars are measured from a moving local level M.
- **Figure 5 (p. 1073).** Mean relative error of the threshold (in %) against number of observations, one curve per initial batch size. Values read from the plot, so approximate: at the start the n = 300 curve is near 12 to 14%, n = 500 near 10%, n = 1000 and 2000 near 6%, n = 5000 near 4%. All curves meet near 2.5% at 15000 observations.
  - What this means: the error does not go to zero in the range shown. It flattens around 2.5%.
  - A 2.5% error in z sounds small, but the risk moves more. My own arithmetic for a standard Gaussian (not in the paper): z = 3.09 ± 2.5% is 3.01 to 3.17, which is a true false-alarm rate of about 0.0013 to 0.0008 against a target of 0.001. At 12% error (n = 300 start), z is 2.72 to 3.46, a true rate of about 0.0033 to 0.0003. So with a small batch the real false-alarm rate can be about 3 times off in either direction.
  - This is a mean over 100 runs. No spread or worst case is shown. A single site calibrating once gets one draw, not the mean.
  - Only the Gaussian (gamma = 0) is tested. It is the easy case. No heavy-tail, bounded or autocorrelated data.
  - With t at the 98% quantile, n = 300 means about 6 peaks and n = 1000 about 20 peaks (my arithmetic from p. 1072). The whole fit rests on those few points.
- **Figure 6 (p. 1073).** SYN ratio over about 900 s. The threshold (dashed line) sits near 0.12 to 0.15 and is almost flat. Flagged windows are red and reach up to about 0.85. Meaning: the attacks are far above the bar. This is an easy separation case, so it says little about how exact the bar is.
- **Figure 7 (p. 1074).** ROC points on MAWI, read from the plot (approximate): q = 8·10^-6 → FPR ≈ 0.35%, TPR ≈ 0%; q = 9·10^-6 → ≈ 1.3%, ≈ 22%; q = 10^-5 → ≈ 2.0%, ≈ 74%; q = 5·10^-5 → ≈ 2.6%, ≈ 77%; q = 8·10^-5 → ≈ 3.7%, ≈ 86%; q = 6·10^-3 → ≈ 4.4%, ≈ 87%.
  - Above q = 10^-5 the result is flat: q can move by a factor of 600 and TPR stays 74 to 87%. This is the "room for error".
  - Below it there is a cliff: from q = 10^-5 to 9·10^-6 (a 10% change) TPR falls from about 74% to about 22%. The authors do not comment on this.
  - The FPR is 2 to 4% while q is 10^-4 or less. So the measured false-positive rate is NOT q. The FPR here counts flows inside flagged windows, a different unit from the windows q is defined on. The paper never checks that the share of flagged healthy windows is close to q on real data.
  - One capture day, one feature. No AUROC number is given.
- **Figure 8 (p. 1074).** Magnetic field with upper and lower DSPOT bounds. The bounds follow the signal. After about 9000 minutes the upper bound sits near 12 to 15 nT while the signal stays below about 10. Meaning: a bar learned in one regime stays too loose in the next. This is a visible failure of "learn once, keep forever" under a regime change.
- **Figure 9 (p. 1074).** EDF price with a lower bound; the drop to about 9.06 euros near 11:00 is flagged. One event.
- **Table 2 (p. 1075).** Time per iteration T in microseconds and stored-peak ratio M in %. Mean: SPOT 351 / 1.90%, DSPOT 391 / 2.02%, bi-SPOT 772 / 4.18%, bi-DSPOT 591 / 4.02%. Worst: SPOT 959 / 2.70%, DSPOT 883 / 3.49%, bi-SPOT 1733 / 5.58%, bi-DSPOT 1053 / 5.79%. Best: SPOT 141 / 1.40%, DSPOT 197 / 1.07%, bi-SPOT 373 / 2.79%, bi-DSPOT 272 / 2.74%.
  - M ≈ 2% is just the 98% quantile showing up: about 2% of values are peaks.
  - "More than 1000 values a second" holds for the mean. In the worst case bi-SPOT takes 1733 µs, which is about 577 values a second (my arithmetic).
  - Cost is not a concern for us. Our calibration is offline.

## Key findings to cite (with page numbers)

- The threshold comes from equation (1), z_q ≈ t + (sigma/gamma)((qn/N_t)^(-gamma) - 1), from a GPD fitted to the excesses over a high threshold t (p. 1069).
- Methods based on an empirical probability threshold cannot go below 1/(k+1) for k training elements, so they need "a huge training sample" for a very low false-positive rate (p. 1068).
- Defaults: initial batch n ≈ 1000 (pp. 1070, 1073); initial threshold t = 98% empirical quantile (p. 1072).
- On Gaussian noise at q = 10^-3 the mean relative error of the threshold falls with more data and all batch sizes from 300 to 5000 end near the same value (p. 1073, Figure 5).
- If n is too small, "the initialization step is likely to fail because of a lack of peaks to perform the GPD fit" (p. 1073).
- MAWI at q = 10^-4: TPR 86%, under 4% false positives (p. 1073).
- q between 10^-3 and 10^-5 gives similar results (p. 1073, Figure 7).
- DSPOT's upper bound stayed too high after a regime change because it keeps all past peaks (p. 1074).
- Extension to non-iid data is left as future work (p. 1075).

## Quotable sentences

> "the main parameter is only the risk, controlling the number of false positives." (p. 1067)

> "Can we set a threshold z_q such that for any t ≥ 0, the probability to observe X_t > z_q is lower than q (for q as small as desired) ?" (p. 1067)

> "its possible values are lower-bounded by 1/(k + 1) where k is the number of training elements. Thus it needs a huge training sample if we want a very low false positive rate." (p. 1068)

> "the empirical method will not give accurate estimation (an unprecedented event would have a probability equal to zero)." (p. 1068)

> "the stream must contain values from the same distribution, so this distribution cannot been time-dependent (what we call stationary)." (p. 1070)

> "we just have to ensure that n is not too small, otherwise the initialization step is likely to fail because of a lack of peaks to perform the GPD fit. Generally, we use n ≃ 1000." (p. 1073)

> "In practice we set t to a high empirical quantile (98%)." (p. 1072)

> "we would like to extend this work to the multivariate case and to non-iid observations." (p. 1075)

## Methodology weaknesses and things glossed over

- **No baseline.** SPOT is never compared with a plain empirical quantile, a mean + k·sigma rule, or a hand-set bar. So the paper does not show that EVT is better than the simple rule on the same data.
- **"No assumption on the distribution" is too strong.** The method assumes iid, stationary, unimodal data, a distribution inside an EVT domain ("under a weak condition", p. 1068), and a t high enough for the GPD limit to hold. These are assumptions on the data.
- **Independence is assumed but the real data is a time series.** 50 ms network windows, minute-by-minute stock prices and magnetic readings are all correlated in time. Peaks then come in clusters and the effective number of independent peaks is lower than N_t. The paper does not test or correct for this. It only lists non-iid as future work (p. 1075).
- **No uncertainty on z_q.** No confidence interval, no finite-sample bound. "Strong statistical guarantees" (p. 1075) is said but not shown. The only evidence is a mean error curve on Gaussian data.
- **Reliability tested on one easy distribution.** Gaussian only (gamma = 0), q = 10^-3 only. Nothing for heavy tails, bounded data, discrete or count data, or q far below 1/n.
- **q is not checked against the real false-alarm rate on real data.** On MAWI the reported FPR (flows) is 2 to 4% for q ≤ 10^-4 (windows). Different units; the paper does not reconcile them.
- **The cliff in Figure 7 is ignored.** A 10% change in q near 10^-5 drops TPR from about 74% to about 22%.
- **Hand-set numbers remain.** n ≈ 1000, t = 98%, d (450, 10 and 50 in three experiments, with no rule for choosing), k ≈ 10 starts, epsilon ≈ 10^-8. "Single parameter" (p. 1068) is not accurate for DSPOT. No sensitivity test for t or d.
- **Unlabeled calibration batch.** If it contains anomalies, they become "normal" peaks and raise the bar. Not studied.
- **Flagged values never update the model.** If the first bar is too low, real healthy extremes are flagged and thrown away, so the bar can never learn it was too low. This is my reading of Algorithm 2 (p. 1071); the paper does not discuss it.
- **DSPOT only removes a moving mean.** A change in spread is not handled. And the global peak memory makes the bar stale after a regime change (shown in Figure 8, fix suggested but not tested).
- **Small real-data evaluation.** One labeled day of one dataset. The two DSPOT cases have no labels and are judged by eye.
- **The 86% / under 4% numbers** depend on labeling every flow in a flagged 50 ms window. That is a property of their labeling, not of the threshold rule.

## Open questions the paper leaves

- How wide is the uncertainty of z_q for a given N_t? (We could answer this for our data with a bootstrap over healthy runs.)
- How well does the extrapolation hold for q far below 1/n, on non-Gaussian data? (Testable on our data: fit on part of the healthy runs, check the miss rate on the rest.)
- What is the smallest N_t that gives a usable fit? The paper only says about 1000 samples at 98%, so about 20 peaks.
- What happens with correlated samples, such as many windows from the same run? (Directly our case.)
- Does a bar fitted on one system transfer to another? The paper always calibrates and tests on the same stream. (Our leave-one-environment-out test answers this for our bars.)
- How should t and d be chosen by rule?

## How we can use it

- **Related-work sentence (draft):** "Extreme-value methods such as SPOT set a threshold from a user-chosen risk by fitting a Generalized Pareto tail to the largest healthy values, and so can place the bar above every value seen so far (Siffer et al., 2017). They assume independent, stationary samples and about a thousand of them per stream, which a campaign of tens of healthy runs per environment does not provide."
- **Method to borrow:** (1) the framing "the user chooses a risk, the rule computes the bar"; (2) the two-stage idea: a moderate empirical quantile where data is dense, then a fitted tail above it; (3) calibrating on residuals from a local baseline (DSPOT) as a way to remove a per-site level; (4) reporting detection results over a sweep of the risk parameter.
- **Compare with our results:** as an optional baseline, run POT on per-window tool outputs from healthy runs and compare its bar with our rule's bar and with the hand-fitted bar. Report it as a heuristic, because windows inside one run are not independent.
- **Weakness or reviewer comment of ours it helps fix:** answers the likely reviewer question "why not use EVT / SPOT instead of your rule?". PLAN.md ids not checked by this reader; to fill in.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- SPOT is widely used as the thresholding step in AIOps anomaly detectors on metrics. The paper itself has no kernel tracing and no microservices.
- Real link: our blueprint tools output one number per run or per window (a wait time, a ratio, a count). SPOT is a candidate rule to turn healthy values of such a number into a bar. The MAWI feature (a ratio in 0..1 over fixed windows) has the same form as several of our tool outputs.
- Kernel-trace windows inside one run are strongly correlated (same load phase, same scheduler state). That breaks the iid assumption the method starts from.

## To verify

- "23rd" in the proceedings title is from memory of the ACM record, not printed on the pages read. The pages show only "KDD '17, August 13-17, 2017, Halifax, NS, Canada" and the DOI. Check against the ACM page before citing.
- All values quoted from Figures 5 and 7 were read off the plots by eye. They are approximate.
- The Gaussian tail probabilities in the Figure 5 note are my own arithmetic, not the paper's.
- Whether the public SPOT code fixes the optimizer's starting points (needed for a deterministic calibration script). Not stated in the paper.

## Terms

- Extreme Value Theory (EVT): the part of statistics that describes the largest (or smallest) values of a distribution, without needing to know the whole distribution.
- Extreme value index (gamma): one number that says how heavy the tail is; positive = heavy tail, zero = exponential-like tail, negative = the values have a hard upper limit.
- Peaks-over-threshold (POT): pick a high threshold t, keep only the amounts by which values exceed it, and fit a tail model to those amounts.
- Generalized Pareto Distribution (GPD): the two-parameter (shape gamma, scale sigma) distribution that excesses over a high threshold follow in the limit.
- Initial threshold (t): the high empirical quantile (98% in the paper) above which values count as "peaks" used for the fit; it is not the alarm bar.
- Risk (q): the probability the user accepts that a normal value goes over the final bar z_q.
- z_q: the final alarm threshold, the estimated quantile at level 1 - q.
- SPOT: Streaming POT; calibrate once on an initial batch, then flag values above z_q and refit when new peaks arrive.
- DSPOT: SPOT applied to the value minus a moving average of the last d normal values, to follow a drifting level.
- Stationary: the distribution of the values does not change over time.
- iid: independent and identically distributed; each sample is drawn from the same distribution and tells nothing about the next one.
- Concept drift: the normal behavior of a stream changes over time.
- Grimshaw's trick: a way to turn the two-parameter GPD maximum-likelihood fit into a root search on one variable.
- Maximum likelihood estimation (MLE): choose the parameter values that make the observed data most probable.

## For our threshold method

**How the rule sets a threshold.** Take n healthy-looking values. Set t = the 98% empirical quantile (p. 1072). Fit a GPD (gamma, sigma) to the excesses over t by maximum likelihood (pp. 1069-1070). Compute z_q = t + (sigma/gamma)((qn/N_t)^(-gamma) - 1) (eq. 1, p. 1069). The only user input is the risk q.

**Data and sample size.**
- Initial batch: "n ∼ 1000" (p. 1070), "Generally, we use n ≃ 1000" (p. 1073). Used: 1000 (MAWI), 2000 (magnetic), 1062 (stock).
- Initial quantile: 98% (p. 1072). So about 20 peaks at n = 1000 (my arithmetic).
- Risk q: 10^-3 to 10^-5 in the experiments (pp. 1073-1074). q must be small enough that z_q is above t (p. 1072), so q < 0.02 with the default t.
- Smallest batch tested: 300, on Gaussian data only, with about 12 to 14% mean error in the threshold at the start (Figure 5, p. 1073, read from the plot).
- Too few samples: the fit "is likely to fail because of a lack of peaks" (p. 1073). The fit accuracy scales with sqrt(N_t), the number of PEAKS (p. 1070).
- **For us:** with 30 healthy runs and one value per run, a 98% quantile leaves 0 or 1 peak. The method cannot run. Lowering t to get peaks (say 80%, 6 peaks) breaks the "t must be high" condition and leaves a 2-parameter fit on 6 points. So SPOT does not solve our few-runs problem at run level. It only becomes usable if we count windows inside runs as samples, and then independence fails.

**Assumptions and what breaks them.**
- iid observations (p. 1067; likelihood on p. 1069). Broken by autocorrelated windows from one run. Non-iid is future work (p. 1075).
- Stationary (p. 1070). Broken by load phases, warm-up, different sites. DSPOT only fixes a moving mean.
- Univariate and unimodal (p. 1067). Broken if healthy values have two modes (for example idle vs loaded, or two environments pooled).
- Tail shapes: all three (gamma positive, zero, negative) in principle (Table 1, p. 1069). The MLE guarantee quoted is for gamma > -1/2, and for "a strict GPD case" (p. 1070). Only gamma = 0 is tested.
- t high enough for the GPD limit (p. 1072). No check is offered.
- Calibration batch mostly free of anomalies. Not stated, but needed.

**How DSPOT handles drift.** It subtracts a moving average of the last d normal values and runs SPOT on the residual (p. 1071). d is hand-picked (450, 10, 50). It keeps every past peak, so after a regime change the bar stays wrong (Figure 8, p. 1074). For us the idea maps to "calibrate on the value relative to the site's own healthy baseline", which helps transfer of a level, not of a spread.

**Extrapolation beyond the largest healthy value.** Yes. This is the main selling point: the empirical method gives an unseen event probability zero (p. 1068), and conformal-style thresholds cannot go below 1/(k+1) (p. 1068), while eq. (1) accepts any q "as small as desired" (p. 1067). **Stated reliability:** only Figure 5. Gaussian data, q = 10^-3, mean error over 100 runs falling to about 2.5% after 15000 observations. Note that with n ≥ 1000, q = 10^-3 is not even below 1/n, so Figure 5 hardly tests extrapolation past the sample maximum. There is no confidence interval and no test at q far below 1/n. So we cannot cite this paper as proof that an extrapolated bar holds a stated false-alarm rate. We can cite it as the method that makes the extrapolation.

**How the authors evaluate.** Threshold error against the known Gaussian quantile (p. 1073); TPR/FPR and a ROC over q on one labeled day of MAWI (pp. 1073-1074); two unlabeled plots judged by eye (p. 1074); time and memory (p. 1075). No baseline, no cross-system test.

**Against our design (a)-(f).**
- (a) classify constants: **partly supports, with a warning.** SPOT replaces one bar with q, but brings its own constants (n, the 98% level, d). In our classes, q is a policy choice, the 98% level and n are minimum-evidence style constants, and z_q is the calibrated bar. A "threshold-free" method still has constants that must be listed and justified.
- (b) calibrated bars by a fixed rule from healthy data: **supports the idea**, and it is the best-known example. **Does not fit our sample size.**
- (c) tools output the measured value; report margins and AUROC: **supports.** They sweep q and show a ROC (Figure 7), which needs the raw values. They give no AUROC number and no margin, so we would report more than they do.
- (d) sensitivity (bar x0.5, x2): **supports, and shows why it is needed.** Figure 7 is flat over a wide q range and then has a cliff. A x0.5 / x2 test on the bar is the same kind of check and would expose such a cliff. They do no sensitivity test on t or d.
- (e) leave-one-environment-out: **not supported, not contradicted.** Calibration and test are always on the same stream. The paper's design is per-stream calibration, which is the opposite of transfer. This is a gap we fill.
- (f) deterministic per-site calibration script: **supports.** Algorithm 1 (p. 1070) is exactly a per-site calibration step. It is deterministic only if the root-search starting points are fixed. The Figure 8 result warns that a site must re-calibrate after a regime change.

**Criticism that applies to us.**
- Our sample unit is a run, and we have tens of them. The method needs about 1000 samples for about 20 peaks.
- Using windows as samples gives numbers but not independence. Any risk q we would then claim is not backed by the paper.
- A two-parameter tail fit on a handful of peaks can move the far quantile a lot (Figure 1 shows how strongly gamma changes the tail).
- An extrapolated bar has no stated error bar here. If we extrapolate, we must add our own (bootstrap over runs) and say it is a heuristic.
- Pooled healthy runs from several environments are likely not unimodal. Calibrate per environment or on baseline-relative values.
- Many of our tool outputs are counts or bounded ratios. The paper tests neither discrete data nor the bounded-tail case.

**Sentences to cite.**
- For the limit of the plain quantile: "its possible values are lower-bounded by 1/(k + 1) where k is the number of training elements. Thus it needs a huge training sample if we want a very low false positive rate." (p. 1068)
- For the data need of the EVT rule: "we just have to ensure that n is not too small, otherwise the initialization step is likely to fail because of a lack of peaks to perform the GPD fit. Generally, we use n ≃ 1000." (p. 1073)
