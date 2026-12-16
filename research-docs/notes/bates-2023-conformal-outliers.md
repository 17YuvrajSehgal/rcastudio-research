# Testing for outliers with conformal p-values (Bates et al.)

Engine id: P-285

## Citation

- **APA:** Bates, S., Candès, E., Lei, L., Romano, Y., & Sesia, M. (2023). Testing for outliers with conformal p-values. *The Annals of Statistics*. https://doi.org/10.1214/22-AOS2244 (volume, issue and pages: to verify, see "To verify")
- **In-text:** (Bates et al., 2023)
- **PDF:** `research-docs/papers/Bates_2023_ConformalOutliers.pdf`
- **Version:** preprint. The PDF is arXiv:2104.08279v3, dated May 26, 2022 on the title page (arXiv stamp: 25 May 2022) (p. 1). It is 81 pages: main text pp. 1-25, references pp. 25-31, appendices pp. 32-81. All page numbers in these notes are pages of this arXiv PDF. The journal version has different page numbers and may have moved material to a supplement.
- **Cite key:** bates2023conformaloutliers

```bibtex
@article{bates2023conformaloutliers,
  author  = {Bates, Stephen and Cand{\`e}s, Emmanuel and Lei, Lihua and Romano, Yaniv and Sesia, Matteo},
  title   = {Testing for Outliers with Conformal p-values},
  journal = {The Annals of Statistics},
  year    = {2023},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {10.1214/22-AOS2244},
  note    = {arXiv:2104.08279v3; volume, number and pages to verify}
}
```

The authors are listed alphabetically (footnote, p. 1). The DOI comes from our engine record for P-285, not from the PDF.

## Why it matters for our paper (2-4 lines)

This is the statistics behind our step (b): "set the bar at a high quantile of healthy data". The paper shows what that rule guarantees and what it does not. The false-alarm rate is right only on average over many possible healthy data sets. One site with one small healthy set can be well above the target. The paper gives the exact spread (a Beta distribution), a fix that holds for a chosen share of sites, and a way to bound the false-alarm rate for every possible bar at once. We use it in the method section (how bars are set, how many healthy runs are needed) and in threats to validity (the guarantee needs healthy and test data from the same distribution).

## At a glance

| Item | Detail |
| --- | --- |
| Type | theory + method, with simulations and benchmark experiments |
| Data source | Simulated Gaussian mixture in 50 dimensions (p. 19); 7 public outlier benchmarks: ALOI, Cover, Credit card, KDDCup99, Mammography, Digits, Shuttle (Table 1, p. 22) |
| Scope (country, system, domain) | General statistics for outlier detection. Not about software systems |
| Period | Not applicable |
| Sample size (N, unit) | Simulation: 1000 training + 1000 calibration points, 100 independent data sets, each with 100 test sets of 1000 points (p. 19). Real data: 6,714 to 286,048 inliers and 156 to 3,511 outliers per data set (Table 1, p. 22) |
| Main method | Split conformal p-values (rank of a new score among healthy calibration scores), plus a new "calibration-conditional" adjustment built from a simultaneous bound on the empirical CDF (Theorem 4, p. 9) |
| Evaluation (metric, baseline) | False discovery rate (FDR) and power, both computed per calibration set; mean and 90th percentile over calibration sets. Baseline = the classical (marginal) conformal p-value (pp. 19-24) |
| Main finding (one line, with number) | The classical p-value keeps FDR near the target on average but not per data set: at target 0.2 its 90th-percentile FDR is 0.228 to 0.297 on 6 of 7 data sets; the adjusted one stays at 0.148 to 0.202 but loses power, e.g. Digits 0.417 to 0.096 (Table 2, p. 23) |

## Section-by-section notes

### Abstract (p. 1)

- Task: decide if new points come from the same distribution as a clean reference set, or are outliers.
- Conformal p-values are valid "marginally" (on average over reference sets) and are dependent across test points, because they share one reference set.
- Three results: (1) the dependence is of a good kind (positive), so the Benjamini-Hochberg procedure still controls the false discovery rate on average; (2) a new p-value that is valid given the one reference set you have, with high probability; (3) a confidence bound on the false positive rate of any detector as a function of its threshold.

### 1. Introduction (pp. 1-5)

**1.1 Problem statement (pp. 1-2).**
- Data: 2n clean points, i.i.d. from an unknown distribution. Half train a scoring function ŝ, half (the calibration set, n points) are held out (p. 2). The split need not be half and half (p. 2).
- ŝ can be any one-class classifier. Small score = more likely an outlier (p. 2).
- The problem with detectors alone: "they do not directly provide a null distribution for the classification scores ŝ evaluated on true inliers, or any particular threshold to limit the rate of false positives" (p. 2). This is exactly our situation with hand-set bars.
- If the true CDF F of healthy scores were known, F(score) would be an exact p-value. It is not known, so the empirical CDF of the n calibration scores is used, with a correction g (eq. 1, p. 2).
- Training data are treated as fixed. All randomness is in the calibration and test data (p. 2).

**1.2 Preview of contributions (pp. 3-4).**
- Classical (marginal) p-value, eq. 3 (p. 3): (1 + number of calibration scores ≤ the test score) / (n + 1). Figure 1 (p. 3) shows it as "count the calibration points to the left".
- Its guarantee, eq. 2 (p. 3): P(p ≤ t) ≤ t for an inlier, where the probability is over the test point AND the calibration set.
- What this means: if 100 teams each draw their own calibration set, the false-alarm rate is right on average over the teams. A single team with one fixed calibration set can be above the target (p. 3).
- The p-values of different test points are not independent, since all use the same calibration set (p. 3).
- New "calibration-conditional validity" (CCV), eq. 4 (p. 4): with probability at least 1-δ over the calibration set, P(p ≤ t | data) ≤ t for all t at once. δ is chosen by the user. Meaning: valid for at least a share 1-δ of teams.
- Note: the sentence under eq. 4 says "the latter" guarantees this, but it means eq. 4 (the former). Small wording slip (p. 4).

**1.3 Related work (pp. 4-5).**
- Setting is fully non-parametric: only a clean external data set is used, no model of the data (p. 4).
- Closest earlier work is Vovk [41], which gives calibration-conditional coverage for one fixed level. This paper's bounds hold for all levels at once (p. 4).
- The paper uses sample splitting only. Splitting is "necessary for us in theory because our high-probability bounds require the independence of the data points in addition to their exchangeability" (p. 5).
- Link to tolerance regions (Wilks, Wald, Tukey): a region that holds at least a given share of the population with a given confidence, e.g. 80% of the population with probability 99% (p. 5). CCV p-values are the testing version of that idea.

### 2. Marginal conformal inference for outlier detection (pp. 5-8)

**2.1 Negative result: Fisher's combination test fails (pp. 5-6).**
- Fisher's test combines m p-values to test "no outlier in this batch". It assumes independent p-values.
- Lemma 1 (p. 6): any two null conformal p-values have correlation 1/(n+2), for any transformation.
- Theorem 1 (p. 6): with m = γn test points, the real type-I error goes to Φ̄(z₁₋α/√(1+γ)), not α.
- What the numbers mean: at α = 5% and three times more test points than calibration points (γ = 3), the false-alarm rate is 20.5%, four times the target. As γ grows it goes to 50%. For an unlucky calibration set it is much worse: the 90th percentile of the conditional error is 71.7% at γ = 3 (p. 6).
- A corrected critical value exists, eq. 6 (p. 6).

**2.2 Positive result: p-values are PRDS (pp. 6-7).**
- PRDS = a strong form of positive dependence (Definition 1, p. 6).
- Theorem 2 (p. 7): marginal conformal p-values are PRDS on the inliers.
- Corollary 1 (p. 7): so Benjamini-Hochberg (BH) at level α controls FDR at π₀α ≤ α, where π₀ is the share of true inliers. Again only on average over calibration sets (p. 7).
- Remark 1 (p. 7): equivalent to a "semi-supervised BH" from a later paper [73].

**2.3 Storey's correction is safe too (pp. 7-8).**
- Storey's correction estimates π₀ and makes BH less conservative. In general it can fail under PRDS. Theorem 3 (p. 8) shows it still controls FDR at α for conformal p-values, with λ = K/(n+1) for an integer K.

### 3. Calibration-conditional conformal p-values (pp. 8-17)

**3.1 Warm up: the false positive rate for one calibration set (pp. 8-9).**
- FPR(α; D) = the real false-alarm rate when you flag at p ≤ α, given your calibration set (eq. 9, p. 8).
- Proposition 1 (from Vovk [41], p. 8): with ℓ = floor((n+1)α), FPR(α; D) follows a Beta(ℓ, n+1-ℓ) distribution, for continuous scores. This is exact and needs no assumption on the score distribution.
- Examples (p. 8, Figure 2 p. 9): with 100 calibration points and target 0.1 there is a "non-negligible probability" that the real FPR is above 0.15. With 1600 points it is "very unlikely" to be above 0.12. But at target 0.01, even 1600 points can give a real FPR above 0.015.
- Rule of thumb: "the coefficient of variation (relative spread) of the FPR is approximately proportional to (|Dcal|α)^(-1/2)" (p. 8). Meaning: what matters is n × α, the number of healthy points expected beyond the bar. A stricter bar (smaller α) needs many more healthy points for the same relative accuracy.
- This is a pointwise result (one fixed α). Multiple testing needs a bound that holds for all levels at once (p. 8).

**3.2 Generic adjustment (p. 9).**
- Theorem 4 (p. 9): take any increasing sequence b₁ ≤ ... ≤ bₙ such that, for n uniform random numbers sorted in order, every i-th smallest is below bᵢ with probability ≥ 1-δ (eq. 10). Map a marginal p-value i/(n+1) to bᵢ (eq. 11). The result satisfies eq. 4.
- So the whole problem reduces to an upper confidence band for the empirical CDF. Different bands give different power.
- Cost example (p. 9): n = 1000, δ = 0.1, a marginal p-value of about 0.025 becomes about 0.0377.

**3.3 Simes adjustment (pp. 9-10).**
- Uses a generalized Simes inequality (Proposition 2, eq. 12, p. 10) with k = n/2.
- Exact in finite samples. Tight for the smallest p-values; gives 1 (no information) for the upper part.
- Smallest possible adjusted p-value: 1 - δ^(2/n) ≈ 2 log(1/δ)/n. At δ = 0.1 this is 4.61/n, so 0.0046 for n = 1000, compared with the marginal minimum of about 0.001 (p. 10).
- DKWM band (eq. 13, p. 10) adds the same amount sqrt(log(2/δ)/2n) everywhere. That is far too large for small p-values. The text says it maps the smallest p-value to "> 0.1" in this example (p. 10). Figure 3 on the same page shows about 0.04. See "To verify".

**3.4 Asymptotic adjustment (pp. 10-11).**
- Uses a result of Eicker [85] on the standardized empirical process. Formula in eq. 15 (p. 11), with constant cₙ(δ) (p. 11).
- Valid only for large n, not exactly in finite samples (p. 11).
- Smallest adjusted p-value ≈ (1 + cₙ(δ))/n = 4.09/n ≈ 0.0041 at n = 1000, δ = 0.1, close to Simes' 0.0046 (p. 11). It is tight for all p-values, not only the smallest.

**3.5 Monte Carlo adjustment (pp. 11-12).**
- Takes the minimum of the Simes and asymptotic curves (eq. 16, p. 12), then tunes the asymptotic parameter δ̂ by bisection so that eq. 10 holds. The probability in eq. 10 is estimated by simulating uniform samples of size n (p. 12).
- Valid in finite samples, up to simulation error. Takes "a few seconds on a personal computer" for δ = 0.1 and n up to 10,000 (p. 12).
- Extra detail: above p = 1/2 the curve is replaced by a tangent straight line, because large p-values are never rejected anyway (p. 12).

**3.6 Power analyses (pp. 13-17).**
- Power cannot be studied without a model of outliers, so the authors compute the "effective level": a test at level α on adjusted p-values equals a test at some smaller level α′ on marginal p-values. The gap α - α′ is the cost (p. 13).
- 3.6.1 One hypothesis (pp. 13-14): asymptotic adjustment loses a factor of order (log log n)/n, DKWM loses O(1/√n), Simes loses a constant share forever (eq. 18, p. 13). Figure 5a (p. 14).
- 3.6.2 Needle in a haystack, one strong outlier among m points with Bonferroni (pp. 14-15): Simes is slightly better in the limit, DKWM has zero power (Figure 5b, p. 14).
- 3.6.3 Fisher's test of the global null (pp. 15-16): Theorem 5 (p. 15). All adjustments are conservative. Simes becomes useless (effective level goes to 0); asymptotic is best. The paper admits that for Fisher's test the special correction of Theorem 1 can beat CCV p-values (p. 16).
- 3.6.4 BH (pp. 16-17): the asymptotic adjustment costs at most a factor √(2 log log n), and the cost vanishes when the number of rejections grows faster than log log n. Simes costs a constant factor that never vanishes (p. 17).
- Take-away: Monte Carlo ≈ asymptotic for large n, and ≈ Simes for small n. It is the recommended default.

### 4. Extensions beyond conformal p-values (pp. 17-18)

**4.1 Simultaneous confidence bounds for the false positive rate (pp. 17-18).**
- This is the part closest to our tools.
- Proposition 3 (eq. 21, p. 17): from n i.i.d. healthy values with empirical CDF F̂ₙ, with probability ≥ 1-δ, the true CDF satisfies F(z) ≤ h(F̂ₙ(z)) for ALL z at once.
- Use: for a detector that flags when score ≤ t, FPR(t) ≤ h(F̂ₙ(t)) for every threshold t, with probability ≥ 1-δ. So the threshold can be chosen after looking: "so that they may choose a posteriori which value of t to adopt" (p. 17).
- Example (p. 18, Figure 6): 1000 calibration points, δ = 0.1: flagging scores below -0.5 gives an FPR below 0.025.
- DKWM is tightest in the middle of the distribution and loose in the tail, which is where bars sit (p. 18).

**4.2 Simultaneously valid prediction sets (p. 18).**
- The same p-values give prediction sets valid for all α at once, given the calibration data (eq. 23). Not relevant for us.

### 5. Numerical experiments (pp. 19-24)

**5.1 Setup (p. 19).**
- The design imitates J independent practitioners. Each has one data set (train + calibrate) and L test sets (possible futures).
- For each practitioner they compute the conditional FDR and conditional power, averaged over the L test sets (eq. 24, p. 19). Then they look at the distribution over practitioners: mean and 90th percentile.
- The mean over practitioners is the marginal FDR.

**5.2 Simulated data (pp. 19-21).**
- Data: 50-dimensional Gaussian mixture; outliers have a larger scale factor a > 1 ("signal strength"); a = 1 is no signal (p. 19).
- n_train = 1000, n_cal = 1000, J = 100, L = 100, detector = one-class SVM (p. 19).
- 5.2.2 Individual outliers (pp. 19-20): 1000 test points, 10% outliers, BH at α = 0.1, δ = 0.1, k = n_cal/2. Figure 7 (p. 20): the conditional methods keep the 90th-percentile FDR under 0.1; the marginal one does not. Marginal p-values control conditional FDR only when the calibration set is "very large" (p. 20, Figure A5).
- 5.2.3 Batches (pp. 20-21): 100 batches of 10; 90% of batches clean; in the others half the points are outliers with a = 1.75. Fisher inside each batch, then BH with Storey. Figure 8 (p. 21). Then a global-null test with growing batch size, 100 data sets and 1000 test sets: Figure 9 (p. 21).
- Other combination rules (Figure A11, p. 73): harmonic mean and Simes combination make no discoveries at all, because a conformal p-value can never be below 1/n (p. 21).

**5.3 Real data (pp. 22-24).**
- 7 data sets (Table 1, p. 22). Detector: isolation forest, sklearn defaults except contamination = 0.1. One-class SVM and LOF in the appendix (p. 22).
- Conditional p-values use the Monte Carlo method with δ = 0.1 (p. 22).
- Split: half of the inliers for training + calibration; n_cal = min{2000, n_train/2}; 100 test sets of size n_test = min{2000, n_train/3}, each with 90% inliers and 10% outliers. Outliers appear only in test sets (p. 22).
- Admitted limit: "there is some overlap between the samples in different test sets" (p. 22).
- Results: Figure 10, Table 2 (p. 23) for single points; Figure 11 (p. 23), Table 3 (p. 24) for batches.

### 6. Discussion (pp. 24-25)

- Strength: any black-box detector, finite-sample validity, "no modeling beyond the i.i.d. assumption" (p. 24).
- Limit 1: "conformal p-values can never be smaller than 1/(n + 1), where n is the number of clean data points available for calibration" (p. 24). So the method is weak when signals are strong but few.
- Limit 2: conditional p-values are less powerful on average; the stronger guarantee "should be weighted against the potential loss of some interesting findings" (p. 24). The authors leave the choice to the user.
- Future work (p. 25): other hold-out schemes (jackknife+, bootstrap) for more power; relaxing i.i.d. for structured outliers; link with two-sample testing; other uses of the bounds.
- The theory needs calibration points and test inliers to be exchangeable and mutually independent; outliers may depend on each other (p. 25).
- Software: Python package at github.com/msesia/conditional-conformal-pvalues (p. 25).

### Appendix A. Technical proofs (pp. 32-46)

- A.1 (pp. 32-33): proof of Lemma 1. The variance of a sum of transformed p-values is inflated by about (1+γ).
- A.2 (pp. 33-39): Theorem 6, a general version of Theorem 1 for any combination function G under three moment conditions. Remark 3 (p. 34): to control the conditional error with probability 1-δ, use ξ = 1 + √γ·z₁₋δ/z₁₋α. Remark 4 and Figure A1 (p. 34): simulation with n = 10⁵ confirms the theory. Remark 5 (pp. 34-35): the correction matches the Brown / Kost-McDermott correction asymptotically.
- A.3 (pp. 39-42): proof of PRDS. For scores with ties, the p-value is redefined with random tie-breaking (eq. 40, p. 40), and PRDS still holds (Proposition 4, p. 40).
- A.4 (pp. 42-45): Theorem 7, a new FDR bound for Storey-BH with PRDS p-values that have a lower bound; then proof of Theorem 3. (The proof text cites "Theorem 4" where it uses Theorem 7, p. 44. Looks like a typo.)
- A.5 (p. 46): proof of Theorem 4. It conditions on the training data, which makes calibration scores independent.
- A.6 (p. 46): proof of Proposition 3. It also shows the reverse: any uniform upper confidence band for a CDF gives a valid sequence bᵢ.

### Appendix B. Power analysis of Fisher's combination test (pp. 46-68)

- Long derivations of the effective level for the asymptotic (B.1), DKWM (B.2) and Simes (B.3) adjustments.
- Theorem 9 (p. 50): with m = γn, the asymptotic adjustment gives a type-I error that decays like 1/(log n)^e(γ). Remark 6 (p. 51): for γ = 1, α = 0.05, about 0.32·(log n)^(-1.23) times a slower factor.
- Theorem 10 (p. 51): if m = o(n / log log n), the error is α + o(1), so nothing is lost.
- Theorem 12 (p. 63): DKWM keeps level α only if m = o(n / log² n).
- Theorem 14 (p. 67): Simes gives an exponentially small level when m / log n grows.
- Meaning: when the number of tested points is small next to the calibration size, the adjustment is nearly free. When it is of the same size, a lot of power is lost.

### Appendix C. Numerical comparison of adjustment functions (pp. 68-70)

- Adds a fifth band from Dempster's exact linear-boundary result (eq. 88, p. 68).
- Simes is the best in most cases for small p-values; exception: n = 10000 and marginal p above 0.03, where DKWM is tighter (p. 68). Figures A2-A4 (pp. 69-70).

### Appendix D. Numerical outlier detection experiments (pp. 71-81)

- D.1 (pp. 71-73): Figures A5-A11. Effect of data set size, Storey's correction, δ = 0.25, the Simes parameter, signal strength, and the combination rule.
- D.2 (pp. 74-81): Tables A1-A4. All 7 data sets × 3 detectors × 3 nominal levels (0.05, 0.10, 0.20), with and without Storey, single points and batches.

## Tables and figures explained

I looked at every figure and table below as a page image. Values "read from the plot" are approximate.

**Figure 1 (p. 3).** A line of calibration (blue) and test (orange) scores. The p-value of a test point is the count of calibration points on its left plus one, over n+1. Two test points close together get the same p-value, which shows the dependence.

**Figure 2 (p. 9).** Density of the real false positive rate for target 0.01 and 0.1, with 100, 400 and 1600 calibration points. For target 0.1 the curve for 100 points spreads from about 0.03 to 0.2; for 1600 it is a narrow peak at 0.1. For target 0.01 with 100 points the density is highest at 0 and has a long tail past 0.02. Meaning: with a strict bar and few healthy points, the real false-alarm rate of one site is mostly luck.

**Figure 3 (p. 10).** 100 simulated empirical CDFs (n = 1000) with the bands on top. In the zoom (indices below 5% of n), Simes, asymptotic and Monte Carlo sit just above the cloud of paths. DKWM starts at about 0.04, far above. Meaning: the usual textbook band (DKWM) is useless in the tail, which is where a bar sits.

**Figure 4 (p. 12).** Adjusted versus marginal p-value, n = 1000, δ = 0.1. A marginal 0.2 becomes about 0.24 (asymptotic, Monte Carlo) or about 0.28 (Simes), read from the plot. Near zero, Simes and Monte Carlo are the same and start at about 0.0046.

**Figure 5 (p. 14).** Effective level versus n for nominal α = 0.05, with m = √n test points.
- (a) One test: at n = 100 all good methods give only about 0.01, a fifth of the nominal level. Asymptotic and Monte Carlo reach about 0.048 at n = 100,000. Simes stops at about 0.036. DKWM is 0 until about n = 700.
- (b) Needle in a haystack: every method is at 0 until roughly n = 4,000 to 5,000; DKWM is always 0.
- (c) Fisher: Simes goes to 0; the others rise slowly to about 0.025-0.03 at n = 100,000.
- Meaning: with a hundred healthy points the conditional guarantee costs most of the power. The cost becomes small only with thousands of points.

**Figure 6 (p. 18).** FPR as a function of the raw score threshold for an isolation forest, n = 1000, δ = 0.1: empirical curve, true curve, and three upper bounds. The upper bounds lie above the true curve; in the zoom they sit about 0.004 to 0.008 above the empirical one (read from the plot). This is the picture we could draw for each of our tools: bar on the x-axis, guaranteed false-alarm rate on the y-axis.

**Figure 7 (p. 20).** Box plots of conditional FDR and power over 100 data sets, by signal strength, nominal FDR 0.1. The 90th-percentile curve of the marginal method peaks at about 0.15 at signal 1.5 and stays near 0.12 after; single data sets reach above 0.2. The conditional methods stay at about 0.07-0.08. Power at signal 2 is about 0.8 (marginal) against about 0.7 (conditional), read from the plot. Meaning: about one team in ten gets 20-50% more false discoveries than promised with the classical rule; the fix costs about ten points of power at medium signal and nothing at strong signal.

**Figure 8 (p. 21).** Batch detection, excess FDR (empirical minus nominal) and power. The marginal 90th-percentile excess is about +0.08 to +0.14; conditional methods are at or below 0. Power: marginal near 1; asymptotic and Monte Carlo about 0.9 at nominal 0.05; Simes about 0.8 (read from the plot).

**Figure 9 (p. 21).** Global null, Fisher, nominal error 10%. Marginal: about 0.10 at batch size 100, about 0.155 at 1,000, about 0.32 at 10,000, about 0.39 at 100,000. All conditional methods are at about 0. Meaning: pooling many windows against one small healthy set makes false alarms grow with the batch size.

**Table 1 (p. 22).** Data sets. Features 6 to 40. Inliers: ALOI 283,301; Cover 286,048; Credit card 284,315; KDDCup99 47,913; Mammography 10,923; Digits 6,714; Shuttle 45,586. Outliers: 1,508; 2,747; 492; 200; 260; 156; 3,511.

**Figure 10 and Table 2 (p. 23).** Single-point detection on real data, isolation forest, BH with Storey, nominal FDR 0.2 in the table.
- Mean FDR, marginal: 0.025 to 0.202, so fine on average (Digits 0.202 is just over).
- 90th-percentile FDR, marginal: Cover 0.297, Mammography 0.286, Digits 0.266, KDDCup99 0.23, Credit card 0.228, Shuttle 0.228. So 10% of calibration sets give 14% to 49% more false discoveries than the target.
- 90th-percentile FDR, conditional: 0 to 0.202. Credit card is 0.202, printed in orange, i.e. slightly above 0.2.
- Power cost: Credit card 0.679 to 0.611, KDDCup99 0.754 to 0.684, Shuttle 0.981 to 0.98; but Mammography 0.176 to 0.059 and Digits 0.417 to 0.096. The small data sets (small calibration sets) pay the most.
- ALOI has power 0 with both methods. The detector cannot see these outliers; the guarantee is only about false alarms.

**Figure 11 (p. 23) and Table 3 (p. 24).** Batch detection, nominal FDR 0.1. Marginal 90th percentile: 0.116 to 0.2 (ALOI 0.2, double the target). Conditional: 0.03 to 0.12. Cover is 0.12, orange, above the target. Power cost is small where detection is easy (Credit card 0.981 to 0.973) and large on Mammography (0.599 to 0.334).

**Figure A1 (p. 34).** Type-I error of Fisher's test versus γ = m/n. Unadjusted: about 0.06 at γ = 0.125 rising to about 0.29 at γ = 8. Adjusted: flat at 0.05. Theory and simulation lines overlap.

**Figures A2-A4 (pp. 69-70).** The five bands compared for n = 1000 and n = 10000. Dempster's band is the worst for small p-values. For n = 10000 the asymptotic and Monte Carlo curves are almost the identity line. Figure A4 shows the Monte Carlo curve reaching 1 early (around marginal p ≈ 0.94) because of the straight-line extension above 1/2.

**Figure A5 (p. 71).** FDR and power versus total data set size (half is calibration). Below about 1,000 total points every method has power 0 in this setting. The marginal 90th-percentile FDR is about 0.14 at a few hundred points and comes down to about 0.10 only at 100,000. The power gap between marginal and conditional at 10,000+ points is about 0.01-0.03 (zoom panel). Meaning: the safe method needs thousands of healthy points before it costs little.

**Figure A6 (p. 71).** Same with Storey's correction. Marginal 90th-percentile FDR peaks at about 0.15.

**Figures A7, A8 (pp. 71-72).** Figure 7 repeated with Storey (A7) and with δ = 0.25 (A8). Looser δ gives slightly higher FDR curves for the conditional methods, still under 0.1.

**Figure A9 (p. 72).** Sensitivity to the Simes parameter n/k at signal 2. At n/k = 1 power is 0. Power is about 0.63-0.70 for n/k between 1.1 and 3 and peaks near n/k = 2. It drops to about 0.22 at n/k = 5. FDR stays under 0.05. Meaning: the choice k = n/2 sits on a flat part; it is not a fragile tuning.

**Figure A10 (p. 72).** Batch experiment for signal 1.5, 1.75, 2. Same pattern as Figure 8. Simes loses the most power at weak signal (about 0.2-0.45 against 0.5-0.85 for marginal at amplitude 1.5, read from the plot). The caption refers to itself ("as in Figure A10"); it should say Figure 8.

**Figure A11 (p. 73).** Four ways to combine p-values in a batch. Harmonic mean and Simes: power 0 for both calibrations. Stouffer: marginal power about 0.9, conditional about 0.45-0.65. Fisher is the best.

**Tables A1-A4 (pp. 74-81).** Full grid: 7 data sets, 3 detectors (isolation forest; "Neighbors" in A1-A2 and "LOF" in A3-A4, which I take to be the same local outlier factor detector; one-class SVM), nominal 0.05 / 0.10 / 0.20.
- The marginal 90th percentile is above nominal in most rows that have any discoveries (red and orange cells).
- The conditional column is mostly under nominal, but not always. Examples above nominal: Cover/Neighbors 0.054, 0.106, 0.207 and Credit card/IForest 0.051, 0.105, 0.202 (Table A1, p. 74); Cover/IForest 0.079, 0.12, 0.206, Cover/LOF 0.056, 0.109, 0.211, Credit card/LOF 0.085, 0.11, 0.208, KDDCup99/LOF 0.076 at nominal 0.05 (Table A3, p. 78); Cover/IForest 0.071, 0.111, Credit card/LOF 0.085, 0.107, KDDCup99/LOF 0.08 at nominal 0.05 (Table A4, p. 80).
- One-class SVM has all zeros on Cover and Credit card: no discoveries at all, so nothing is learned there.

## Key findings to cite (with page numbers)

- A bar set at the α-quantile of n healthy scores has a real false positive rate that follows Beta(ℓ, n+1-ℓ) with ℓ = floor((n+1)α) (Proposition 1, p. 8).
- The relative spread of that rate is about proportional to (nα)^(-1/2) (p. 8).
- With 100 calibration points and target 0.1, a real rate above 0.15 has non-negligible probability; with 1600 points, above 0.12 is very unlikely; at target 0.01 even 1600 points can give above 0.015 (p. 8).
- A conformal p-value can never be below 1/(n+1) (p. 24).
- Two null conformal p-values from the same calibration set have correlation 1/(n+2) (Lemma 1, p. 6).
- Fisher's combination test on marginal p-values has type-I error 20.5% instead of 5% when there are three times more test points than calibration points; 90th percentile over calibration sets 71.7% (p. 6).
- BH on marginal conformal p-values controls FDR at π₀α, on average over calibration sets (Corollary 1, p. 7).
- Calibration-conditional p-values: valid for all levels with probability ≥ 1-δ over the calibration set (eq. 4, p. 4; Theorem 4, p. 9).
- Smallest conditional p-value with Simes, k = n/2: about 2 log(1/δ)/n, i.e. 4.61/n at δ = 0.1 (p. 10).
- A uniform upper confidence bound for the false positive rate of any detector as a function of its threshold (Proposition 3, p. 17).
- Real data, nominal FDR 0.2: marginal 90th-percentile FDR up to 0.297 (Cover); conditional at most 0.202; power drop from 0.417 to 0.096 on Digits (Table 2, p. 23).

## Quotable sentences

> "they do not directly provide a null distribution for the classification scores ŝ evaluated on true inliers, or any particular threshold to limit the rate of false positives." (p. 2)

> "inferences based on marginal conformal p-values may be systematically invalid for a large fraction of practitioners working with “unlucky” calibration data sets." (p. 3)

> "marginal validity suggests the system will work on average for different researchers starting from different data sets; of course, that may not feel fully satisfactory for any one of them." (p. 4)

> "our high-probability bounds require the independence of the data points in addition to their exchangeability." (p. 5)

> "the coefficient of variation (relative spread) of the FPR is approximately proportional to (|Dcal|α)^(-1/2)." (p. 8; the exponent is typeset as a superscript in the PDF)

> "conformal p-values can never be smaller than 1/(n + 1), where n is the number of clean data points available for calibration." (p. 24)

> "they can also be useful for practitioners to tune a posteriori the significance threshold for machine-learning statistics above which to report their discoveries." (p. 24)

> "it does seem preferable if clean data are available but accurate models are not." (p. 24)

## Methodology weaknesses and things glossed over

- The i.i.d. assumption carries everything: calibration points and test inliers must come from the same distribution and be independent (pp. 5, 24, 25). The paper never tests what happens when the test data come from a shifted distribution (another machine, another load, another day). For us this is the main case.
- Clean calibration data are assumed (p. 24). No experiment has a few outliers hidden in the calibration set. In practice "healthy" runs are sometimes not fully healthy.
- The conditional method is said to control FDR "for at least 90% of practitioners" (pp. 20, 22, 24), but several appendix rows show its 90th percentile above nominal, up to 0.085 against 0.05 (Tables A1, A3, A4, pp. 74, 78, 80). The text does not discuss these rows. Possible reasons: the guarantee is on p-value validity for 90% of calibration sets and the 90th percentile is estimated from a limited number of splits; test sets overlap (p. 22); in the batch tables Fisher and Storey are stacked on top. The paper does not say which.
- The number of training/calibration splits for the real data is not stated; it only says "multiple" (p. 22). The simulation uses 100.
- Test sets in the real-data study overlap (p. 22), so they are not independent futures.
- Power is poor for small calibration sets, and this is only visible in figures: zero power below about 1,000 total points in Figure A5 (p. 71), effective level 0.01 instead of 0.05 at n = 100 in Figure 5 (p. 14). The main text says only "some power loss".
- All detectors use default settings (p. 22). Several detector/data pairs make no discoveries at all (ALOI; SVM on Cover and Credit card). Those rows tell nothing about the method.
- Outliers are always 10% of the test set (pp. 19, 22). Rare outliers (the usual case in operations) are not tried, although the discussion admits the method is weak for "strong but sparse" signals (p. 24).
- The Monte Carlo adjustment is itself a simulation. Its simulation error is not quantified; "a sufficiently large number" of samples is all that is said (p. 12).
- Continuous scores are assumed. With ties the p-value needs random tie-breaking (eq. 40, p. 40), which makes the output random. Count-like scores have many ties.
- Small text problems: "> 0.1" for DKWM does not match Figure 3 (p. 10); Figure A10's caption refers to itself (p. 72); reference [93] for KDDCup99 gives the credit-card Kaggle URL (p. 30); "the latter" under eq. 4 points to the wrong equation (p. 4).

## Open questions the paper leaves

- What happens under distribution shift between calibration and test (new environment)? Not covered. Our leave-one-environment-out runs can measure it directly.
- How to calibrate with few healthy units (tens, not thousands)? The paper shows the cost but offers no remedy besides other hold-out schemes as future work (p. 25).
- How to handle dependent calibration points (time windows from the same run)? The bounds need independence (p. 5). Not studied.
- How to handle many different scores computed on the same test unit and the same healthy runs (our ~100 tools)? The paper studies one score and many test points. The dependence in our case is different and its PRDS result does not transfer by default.
- What if the calibration set has some contamination? Not studied.
- Discrete scores with many ties: validity is kept by randomizing, but the power cost is not studied.

## How we can use it

- **Related-work sentence (draft):** A bar set at an empirical quantile of healthy data is a split conformal test. Its false positive rate is controlled only on average over calibration sets; for a single calibration set of n points the rate at level α follows a Beta(⌊(n+1)α⌋, n+1-⌊(n+1)α⌋) distribution, and no bar can claim a rate below 1/(n+1) (Bates et al., 2023).
- **Method to borrow:**
  - The conformal p-value (eq. 3, p. 3) as the fixed rule for calibrated bars.
  - Proposition 1 (p. 8) to report, for each bar, the range of the real false-alarm rate given our number of healthy runs.
  - Proposition 3 (p. 17) to draw an FPR-versus-bar curve with an upper confidence band for each tool.
  - The "many practitioners" evaluation (p. 19): resample the healthy set many times and report mean and 90th percentile of the false-alarm rate.
- **Compare with our results:** our per-tool false-alarm counts on healthy runs can be checked against the Beta range that Proposition 1 predicts for our n. If our observed rate is outside that range, the healthy runs of calibration and test are not from the same distribution.
- **Weakness or reviewer comment of ours it helps fix:** "the bars are hand-fitted" and "how do you know the false-alarm rate". PLAN.md ids: to verify, I did not open PLAN.md.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- No direct link in the paper itself; it is pure statistics, and none of its data sets are system traces. KDDCup99 (network intrusion) and Shuttle are the nearest.
- Real link to our work: each blueprint tool computes one number from a kernel trace and compares it with a bar. That is a one-class score with a threshold. The paper tells us what a quantile bar from healthy runs guarantees.
- The independence requirement (p. 5) matters for traces: windows cut from one run are not independent. The calibration unit should be the run, not the window.
- The 1/(n+1) floor (p. 24) matters for us because we have tens of healthy runs per environment, not thousands.

## For our threshold method

**How this paper sets a threshold.**
- Rule: collect n healthy scores that were not used to build the score. For a new value, p = (1 + number of healthy scores at least as extreme) / (n + 1). Flag if p ≤ α (eq. 3, p. 3). This is the same as a bar at an empirical quantile of the healthy scores. The paper flags small scores; our tools flag large values, so the count is mirrored.
- Data it needs: clean healthy data only. No faulty data are needed to set the bar (pp. 1-2). Faulty data are used only to measure power.
- Sample size it uses: 1000 calibration points in simulation (p. 19), up to 2000 on real data (p. 22). It shows 100 is weak (pp. 8, 14).
- Guarantee 1 (marginal): false-alarm rate ≤ α on average over calibration sets (eq. 2, p. 3). Assumptions: healthy calibration and healthy test points are exchangeable; score built on separate data.
- Guarantee 2 (one site): the real rate is Beta(ℓ, n+1-ℓ) distributed, ℓ = floor((n+1)α) (p. 8). Extra assumption: continuous scores.
- Guarantee 3 (conditional): after the adjustment of Theorem 4 (p. 9), the rate is ≤ t for every t, for at least a share 1-δ of calibration sets (eq. 4, p. 4). Extra assumption: calibration points independent (p. 5).
- Guarantee 4 (any bar on the raw value): FPR(t) ≤ h(F̂ₙ(t)) for all t at once, with probability ≥ 1-δ (eq. 21, p. 17).

**Which of (a)-(f) it supports or contradicts.**
- (a) classify constants: not addressed. One indirect point: α and δ are risk levels the user picks (p. 4). They are policy numbers, not calibrated and not mechanism constants. Our classification should have a place for them. Also, 1/(n+1) (p. 24) is a natural "minimum-evidence floor": below a certain number of healthy runs, a level cannot be claimed at all.
- (b) fixed rule from healthy data, e.g. a high quantile: supported, and made precise (eq. 3, p. 3). Warning attached: the rule is only right on average. For one site the real rate has the Beta spread (p. 8). We should report that spread, or use the conditional version.
- (c) tools output the measured value: supported by Section 4.1 (pp. 17-18). With raw values we can give a false-alarm bound for any bar, chosen even after the fact. The paper does not use AUROC or separation margins. It reports FDR and power at fixed levels. So it neither supports nor contradicts AUROC; it suggests adding "false-alarm rate at the bar with a confidence bound".
- (d) sensitivity, bar ×0.5 and ×2: not done in this form. Two useful things: because the bound of Proposition 3 holds for all thresholds at once (p. 17), we can read the guaranteed false-alarm rate at bar, bar×0.5 and bar×2 from one curve without any extra correction. And the paper's own sensitivity checks are a model: vary the tuning parameter (Figure A9, p. 72), the confidence δ (Figure A8, p. 72), the calibration size (Figure A5, p. 71), the signal strength (Figure 7, p. 20).
- (e) leave-one-environment-out: not supported, and in tension. Every guarantee needs calibration and test healthy data from the same distribution (pp. 5, 24). A bar calibrated on environments A and B has no guarantee on environment C. So LOEO is an empirical test of transfer, outside this theory. We must not cite this paper as a guarantee for transferred bars.
- (f) deterministic per-site calibration script: supported. The paper's story is one practitioner with one healthy data set (pp. 3-4), which is per-site calibration. The marginal p-value, the Simes adjustment (eq. 12, p. 10) and the asymptotic adjustment (eq. 15, p. 11) are closed formulas, so a script is deterministic. The Monte Carlo adjustment is not deterministic unless the seed is fixed (p. 12). Code exists (p. 25).

**Evaluation design we could copy.**
- "Many practitioners" design (p. 19): repeat the calibration on many resampled healthy sets; for each, measure the false-alarm rate and the detection rate on held-out runs; report mean AND 90th percentile. The 90th percentile is what shows an unlucky site.
- Report false-alarm rate and power side by side for each rule (Tables 2-3, pp. 23-24).
- A curve of false-alarm rate and power versus the number of healthy units (Figure A5, p. 71). For us: versus the number of healthy runs used by the calibration script. This answers "how many healthy runs does a new site need".
- A per-tool calibration plot like Figure 6 (p. 18): bar on the x-axis, empirical false-alarm rate and its upper bound on the y-axis.

**Criticism in it that applies to us.**
- Few healthy runs. With n healthy runs the smallest level a quantile bar can support is 1/(n+1) (p. 24). Our arithmetic, not the paper's: 19 healthy runs are the minimum for α = 0.05. Then ℓ = 1 and the real rate is Beta(1, 19): the mean is 0.05, but the chance that the real rate is above 0.10 is 0.9^19 ≈ 0.135.
- For the conditional guarantee the need is higher. Our arithmetic from the formula on p. 10: the smallest Simes-adjusted p-value is about 2 log(1/δ)/n, so reaching α = 0.05 at δ = 0.1 needs n of about 4.61/0.05 ≈ 92 healthy runs.
- Strict bars need more data: spread scales with (nα)^(-1/2) (p. 8). A bar meant for a 1% false-alarm rate cannot be supported by tens of runs.
- About 100 tools on one run is a multiple-testing problem. The paper shows that naive pooling of dependent p-values can give 20.5% errors instead of 5% (p. 6). Our tools share the same healthy runs, so their decisions are dependent too. The expected number of false alarms per healthy run grows with the number of tools unless we correct for it or report it.
- Windows from one run are dependent; the bounds need independent calibration points (p. 5). Calibrate on runs.
- Count-like measurements have ties; the theory then needs random tie-breaking (p. 40), which conflicts with a deterministic script. Simple way out for us: use the conservative version (count ties as "at least as extreme"), which the paper says is still super-uniform (p. 3).
- The guarantee is about false alarms only. A tool can have a perfect false-alarm rate and zero detection (ALOI rows, Table 2, p. 23). Power must be measured separately on fault runs.

**Sentences we could cite.**
- "conformal p-values can never be smaller than 1/(n + 1), where n is the number of clean data points available for calibration" (p. 24). Use: to justify a minimum number of healthy runs per site.
- "marginal validity suggests the system will work on average for different researchers starting from different data sets; of course, that may not feel fully satisfactory for any one of them" (p. 4). Use: to justify reporting the per-site spread, not only the average false-alarm rate.
- Proposition 1 as a fact (p. 8): the false positive rate at level α with n calibration points follows Beta(⌊(n+1)α⌋, n+1-⌊(n+1)α⌋).

## To verify

- Journal volume, issue and pages. From memory (not in the PDF, not checked): *The Annals of Statistics* 51(1), 149-178, 2023. The DOI 10.1214/22-AOS2244 is from our engine record.
- Whether the journal version keeps Section 4.1 and the appendix tables at the same place; page numbers will differ from this arXiv v3.
- DKWM example on p. 10: the text says the smallest p-value maps to "> 0.1" for n = 1000, δ = 0.1. Figure 3 (p. 10) and Figure A2 (p. 69) show about 0.04, and the formula gives sqrt(log(20)/2000) ≈ 0.039 (our arithmetic). Probably a typo in the text; check the journal version before quoting.
- The conditional method's 90th-percentile FDR above nominal in parts of Tables A1, A3, A4. Check if the journal version comments on it.
- "Neighbors" (Tables A1-A2) and "LOF" (Tables A3-A4): assumed to be the same detector; the text names only LOF (p. 22).
- Our two arithmetic lines (0.9^19 ≈ 0.135; n ≈ 92) are ours, derived from the paper's formulas on pp. 8 and 10. Re-check before they go in the paper.
- PLAN.md ids for "weakness of ours it helps fix" were not looked up.

## Terms

- Conformal p-value: the rank of a new score among healthy calibration scores, turned into a number between 1/(n+1) and 1; small means "unlike the healthy data".
- Split conformal (sample splitting): use one part of the healthy data to build the score and a separate part to calibrate it.
- Calibration set: the held-out healthy data whose scores are used to set the bar.
- Inlier / outlier: a point from the healthy distribution / a point that is not.
- One-class classifier: a detector trained only on healthy data that gives each new point a score.
- Marginal validity: the false-alarm rate is right on average over all possible calibration sets, not for each one.
- Calibration-conditional validity (CCV): the false-alarm rate is right for the calibration set you actually have, with probability at least 1-δ.
- Super-uniform p-value: a p-value that is below t at most a share t of the time for healthy data, so it is safe (conservative).
- Exchangeable: the joint distribution does not change when the order of the points is shuffled; weaker than i.i.d.
- False positive rate (FPR): the share of healthy points that get flagged.
- False discovery rate (FDR): the expected share of flagged points that are in fact healthy.
- Family-wise error rate (FWER): the probability of at least one false alarm among many tests.
- Power: the share of true outliers that get flagged.
- Benjamini-Hochberg (BH) procedure: a standard rule that picks which of many p-values to reject while keeping the FDR under a target.
- Storey's correction: a change to BH that estimates the share of healthy points to gain power.
- Fisher's combination test: a way to merge many p-values into one test of "nothing is wrong in this batch"; needs independent p-values.
- Global null: the hypothesis that no point in a batch is an outlier.
- PRDS (positive regression dependent on a subset): a form of positive dependence between p-values under which BH still works.
- Empirical CDF: the share of observed values at or below each point; the data-based estimate of the true distribution.
- DKWM inequality (Dvoretzky-Kiefer-Wolfowitz-Massart): a bound on how far the empirical CDF can be from the true one, the same width everywhere.
- Simes adjustment: the paper's exact correction of p-values, tight for the smallest ones.
- Order statistics: the sample values sorted from smallest to largest.
- Beta distribution: a distribution on 0 to 1; here it describes the real false-alarm rate of a quantile bar set from n points.
- Coefficient of variation: standard deviation divided by the mean; the relative spread.
- Tolerance region: a region built from data that contains at least a stated share of the population with a stated confidence.
- Effective level: the level a plain test would need to give the same decisions as the adjusted test; the gap to the nominal level is the power cost.
- Isolation forest / LOF / one-class SVM: three common outlier detectors used as the scoring function in the experiments.
