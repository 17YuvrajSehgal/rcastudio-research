# Deriving metric thresholds from benchmark data (Alves, Ypma, Visser, 2010)

Engine id: P-288. Pages read: 1-10 of 10. All figures (1-13) and tables (I-IV) were looked at as page images.
Page numbers below are PDF page numbers (1-10). The proceedings page numbers are not printed in this copy.

## Citation

- **APA:** Alves, T. L., Ypma, C., & Visser, J. (2010). Deriving metric thresholds from benchmark data. In *26th IEEE International Conference on Software Maintenance (ICSM 2010)*, Timișoara, Romania. IEEE. {pages and DOI: to verify, not printed in the PDF}
- **In-text:** (Alves et al., 2010)
- **PDF:** `research-docs/papers/DerivingMetricThresholdsFromBenchmarkDat.pdf`
- **Version:** published (IEEE Xplore copy, ISBN 978-1-4244-8628-1 on p. 1). The copy has no proceedings page numbers, so the page numbers in these notes are 1-10 of the PDF.
- **Cite key:** alves2010thresholds

```bibtex
@inproceedings{alves2010thresholds,
  author    = {Alves, Tiago L. and Ypma, Christiaan and Visser, Joost},
  title     = {Deriving Metric Thresholds from Benchmark Data},
  booktitle = {26th IEEE International Conference on Software Maintenance (ICSM)},
  year      = {2010},
  address   = {Timi\c{s}oara, Romania},
  publisher = {IEEE},
  isbn      = {978-1-4244-8628-1},
  pages     = {},
  doi       = {}
}
```
`pages` and `doi` are left empty on purpose. See "To verify".

## Why it matters for our paper (2-4 lines)

This is the standard software-engineering reference for "do not hand-pick a threshold, derive it by a fixed rule from a reference set of many systems". We use it in the method section (step b: bars set as quantiles of pooled reference data) and in related work. It gives us a ready weighting rule so that one large environment does not decide the bar. It also shows us what a reviewer will not accept: its own check of the thresholds is done on the same data that produced them.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method paper with an empirical application |
| Data source | Source code of 100 systems measured with the SIG Software Analysis Toolkit 3.2.0 (p. 5) |
| Scope (country, system, domain) | Java and C# systems, proprietary (SIG customers) and open source, 19 functionality types (p. 4, Tables II and III) |
| Period | Not stated |
| Sample size (N, unit) | 100 systems, about 12 million LOC, sizes from over 3K to near 800K LOC (p. 4) |
| Main method | Weight each code unit by its share of its own system's LOC, pool all systems with equal system weight, read thresholds off the pooled weighted quantile curve at 70%, 80%, 90% (pp. 3-4) |
| Evaluation (metric, baseline) | Apply the thresholds back to the same 100 systems and check that the share of code per risk class has a median near 70/10/10/10% (p. 7). No baseline. No external outcome such as defects |
| Main finding (one line, with number) | McCabe thresholds 6, 8, 14 at the 70/80/90% quantiles (p. 4, Table IV p. 10). The method also works for four other metrics (p. 9) |

## Section-by-section notes

### Abstract (p. 1)

- Metrics are easy to measure but hard to act on, because good thresholds are missing.
- Existing thresholds come mostly from expert opinion and few observations.
- Earlier systematic methods made "unjustified assumptions about the statistical properties of source code metrics" (p. 1).
- The proposed method pools data of many systems and picks thresholds that (i) show the differences between systems and (ii) point at a reasonable share of the code volume.
- It claims to respect the metric's distribution and scale and to resist outliers in metric values and in system size.
- Applied to 100 object-oriented systems for the metrics of the SIG maintainability model.

### I. Introduction (p. 1)

- Metrics "have generally failed to adequately support subsequent decision-making" (p. 1). The missing piece is a threshold.
- Example: McCabe's threshold of 10 came from experience in one context and was "not intended as universally applicable" (p. 1).
- Three requirements for the method (p. 1):
  1. data-driven: from measurements of a representative set of systems, not expert opinion;
  2. robust: respects scale and distribution, resists outliers in values and in system size;
  3. pragmatic: repeatable, transparent, easy to carry out.
- These three requirements are a good frame for our own method section.

### II. Related work (pp. 2-3)

- **A. Thresholds from experience (p. 2).** McCabe 10, NPATH 200, Maintainability Index 65 and 85. The argument against them: "Since these values rely on experience, it is difficult to reproduce or generalize these results. Also, the lack of scientific support can lead to dispute about the values." (p. 2)
- **B. Thresholds from metric analysis (p. 2).**
  - Erni et al.: T = mean + standard deviation (or minus). On normal data this flags 16% of observations. But the data is not normal, so "there is no guarantee that 16% of observations will be identified" (p. 2). With high values and high spread it flags less than 16%, with low spread it flags more. Also applied to one system only.
  - French: T = mean + k × standard deviation, with Chebyshev's inequality (valid for any distribution, at most 1/k² of observations lie outside). French halves the bound, which only holds for symmetric two-tailed distributions. For one tail the Cantelli bound 1/(1+k²) should be used. The method is also sensitive to large values and outliers (p. 2). Applied to eight systems.
  - Meaning for us: any bar of the form "mean + k sigma" on a skewed kernel measurement has no fixed false-alarm rate. A quantile has one by construction.
- **C. Thresholds using error models (p. 2).**
  - Shatnawi et al. use ROC curves to pick thresholds that predict bugs, on three Eclipse releases. Two problems named: the thresholds are not monotonic, and "for different releases of Eclipse, different thresholds were derived" (p. 2).
  - Benlarbi et al. and El Emam et al. found no evidence for a threshold effect in fault prediction (p. 2). The authors say this holds only for those models and metrics.
  - The authors' claim for their own method: "it guarantees monotonic thresholds and the addition of more systems causes only negligible deviations" (p. 2). No experiment in the paper backs the second half (see weaknesses).
- **D. Cluster techniques (pp. 2-3).** K-means for outliers (Yoon et al.) needs an input parameter, manual outlier identification, re-runs, and "if new systems are added to the sample the thresholds might change significantly" (p. 3). The authors say their method has no input parameter that affects accuracy, is automatic, and is "stable (the addition of more systems results only in small variation)" (p. 3).
- **E. Characterizing metric distributions (p. 3).** Histograms (Chidamber and Kemerer), box plots of four OS kernels with subjective ranks (Spinellis), Gini coefficients (Vasa et al.), and power-law findings (Concas, Louridas, Wheeldon). Conclusion: "All the data analysis studies clearly demonstrate that metrics do not follow normal distributions, invalidating the use of any statistical technique assuming a normal distribution." (p. 3). But those studies do not say how to turn the distributions into baseline values, and they cannot point back to the code that causes a deviation.

### III. Motivating example (p. 3)

- Four peer-to-peer systems are compared: JMule, LimeWire, FrostWire, Vuze.
- McCabe thresholds are given here as "6, 8 and 15" for 70%, 80%, 90% of benchmark code (p. 3). The rest of the paper says 14 (p. 4, p. 7, Table IV p. 10). This is an inconsistency in the paper.
- A "quality profile" is the share of a system's LOC in four risk classes: low (≤6), moderate (]6,8]), high (]8,15]), very high (>15).
- Result: Vuze has 48% of code in moderate or higher risk and 25% in very high. LimeWire is the least complex with 22% (p. 3).
- What it means: the threshold is not used as a pass/fail on one function. It is used to build a per-system profile, and systems are compared by profile.

### IV. Benchmark-based threshold derivation (pp. 3-4)

The six steps (Fig. 2, p. 4):

1. **Metrics extraction.** For each system and each entity (for example a method) record the metric value and a weight. The weight is the entity's LOC. Example: one Vuze method has McCabe 17 and 119 LOC (p. 3).
2. **Weight ratio calculation.** Divide the entity weight by the total weight of its own system. Each system's ratios sum to 100%. Example: 119 / 329,765 = 0.036% of Vuze (p. 4).
3. **Entity aggregation.** Per system, sum the weight ratios per metric value. This is a weighted histogram per system. Example: McCabe 17 is 1.458% of Vuze's LOC (p. 4).
4. **System aggregation.** Divide by the number of systems and sum over systems. The result is one weighted histogram that still sums to 100%. Example: McCabe 17 is 0.658% of all code (p. 4).
5. **Weight ratio aggregation.** Sort metric values ascending and take the largest metric value that covers 1%, 2%, ..., 100% of the weight. This is the weighted quantile function. Example: at 60% of code the McCabe value is 2 (p. 4).
6. **Thresholds derivation.** Choose the percentage of code to represent. 90% gives McCabe 14. SIG uses 70%, 80%, 90%, giving 6, 8, 14 (p. 4). These split code into low (0-70%), moderate (70-80%), high (80-90%), very high (>90%) risk, read as fix in the long, medium, short term.

Plain reading: a threshold of 14 at 90% means "in an average benchmark system, 10% of the code volume sits in methods more complex than 14". It is a statement about where a system stands compared with the benchmark. It is not a statement that complexity above 14 causes harm.

### V. Benchmarking data (pp. 4-5)

- 100 systems: 60 Java proprietary (8,435K LOC), 22 Java open source (2,756K), 17 C# proprietary (794K), 1 C# open source (10K). Total 11,996K LOC (Table II, p. 4).
- 19 functionality types from the ISBSG taxonomy. Largest groups: operating systems or software utility 14, financial transaction processing 12, workflow support 10 (Table III, p. 4).
- The set is called "fairly representative" (p. 4). No test of representativeness is given.
- Metrics: at method level LOC, McCabe, number of parameters. At file level fan-in and number of methods (p. 4).
- One tool for everything: SIG Software Analysis Toolkit 3.2.0 (p. 5).
- **Outlier systems were removed before the 100 were fixed.** Systems with distributions "radically different" from the others were suspected. They were removed only after "experts with knowledge about the systems" agreed (p. 5). Rule of thumb: apply the box-plot rule to the 50% quantile across systems, and flag a system above the upper quartile plus 1.5 IQR (p. 5). The paper does not say how many systems were removed.

### VI. Analysis of the methodology steps (pp. 5-7)

- **A. Background (p. 5).** Histograms depend on bin choice, cannot be compared across systems of different size, and hide the rare bins. The quantile function (inverse CDF) fixes all three. With percent of observations on the x-axis "the scale becomes independent of size of the system" (p. 5). For Vuze, 96% of methods have McCabe ≤10 (Fig. 3b, p. 5).
- **B. Weighting by size (pp. 5-6).** Unweighted, 66% of Vuze methods have McCabe 1, 77% have ≤2, 84% have ≤3 (Fig. 4a). Weighted by LOC, these changes come at 18%, 28%, 36% (Fig. 4b). So weighting moves the interesting variation out of the extreme tail and into the body of the curve. Across the 100 systems the weighted curves also spread apart much more (Fig. 5). Conclusion: weighting by LOC "make[s] the differences between systems more evident" (p. 6).
- **C. Using relative size (p. 6).** The weight is the method's share of its own system. "Performing weight normalization ensures that every system is represented equally in the benchmark, limiting the influence of bigger systems over small systems in the overall result." (p. 6). The pooled curve sits inside the bundle of per-system curves (Fig. 6).
- **D. Choosing percentile thresholds (pp. 6-7).**
  - Fig. 7a shows the pooled curve with the mean absolute difference above and below it. Variability between systems grows quickly in the last quantiles.
  - The rule for picking a quantile: "Choosing a quantile for which there is very low variability (e.g. 20%) will result in a threshold which will not allow to distinguish quality between systems. Choosing a quantile for which there is too much variability (e.g. 99%) might fail to identify code in many systems." (p. 7)
  - So 70/80/90% is a middle choice: far enough into the tail to separate systems, not so far that most systems have nothing above it.
  - Check: compute the quality profile of each of the 100 systems with thresholds 6, 8, 14. The medians are near 70%, 10%, 10%, 10% (Fig. 7b, p. 7). The authors read this as "the derived thresholds are representative of the chosen percentiles" (p. 7).
  - My reading: this is close to true by construction. The thresholds are the pooled 70/80/90% points, so the average system must land near 70/10/10/10. It is a sanity check of the arithmetic, not a validation.

### VII. Variants and threats (pp. 7-9)

- **A. Weight by size (p. 7).** McCabe and LOC are correlated: Spearman 0.779, p < 0.01, on the 100 systems. The authors say this "poses no problem" because LOC is used only as a size weight, not as a second quality attribute. Other LOC definitions are left to future work.
- **B. Use of relative weight (pp. 7-8).**
  - The reason given for equal system weight: "since all the systems have similar distributions, the overall result should represent all systems equally" (p. 7). Note the condition: similar distributions.
  - Fig. 8a: Vuze (about 330K LOC) and JMule (about 40K LOC). Plain pooling gives a curve almost on top of Vuze. Relative weighting gives a curve in the middle (p. 8).
  - Alternatives tested (Fig. 8b): take the mean or the median of the per-system quantile curves at each quantile. The shapes are similar "although thresholds for the 70%, 80% and 90% quantiles would be different" (p. 8). The paper does not give the different values.
  - Against the mean: a Shapiro-Wilk test at every quantile showed the across-system distribution is not normal, and the mean is pulled up by extreme systems (p. 8).
  - Against the median: it uses only the middle system and ignores the rest, and "for the last quantiles, the median relies on few data points ... the distribution in the last quantiles will be sensitive to the addition of new data points" (p. 8).
  - Both hide the true maximum. The largest McCabe in the benchmark is 911, but the mean and median curves end much lower (p. 8).
- **C. Outliers (p. 8).** One removed outlier system is added back (Fig. 9a). Its curve is far from the other 100. The pooled curve with and without it is almost the same (Fig. 9b). The authors conclude the method "has resilience against outliers" (p. 8). This is one system out of 101, so it shifts the pooled weights by about 1%.
- **D. Impact of the tools/scoping (pp. 8-9).** Different tools compute different variants of the same metric, so "the same tool should be used both to derive thresholds and to analyze systems using the derived thresholds" (p. 8). Scoping matters too: test code lowers the thresholds and generated code raises them. "Hence, it is extremely important to know which data is used for calibration." (p. 9). Both were removed here.

### VIII. Thresholds for SIG's quality model metrics (p. 9)

- The same procedure was run for unit size, unit interfacing, module inward coupling and module interface size (Figs. 10-13, Table IV).
- For all of them the high values and the between-system variability sit in the last quantiles.
- For four of five metrics 70/80/90% was used. For unit interfacing (number of parameters) "since the variability is relative small until the 80% quantile we decided to use 80%, 90% and 95% quantiles" (p. 9).
- So the quantile is not fixed in advance. It is chosen per metric after looking at the curve. This is a tuning step that the method does not make into a rule.

### IX. Conclusion (pp. 9-10)

- **Contributions (p. 9).** Restates the three requirements. They are met "by aggregating measurements from different systems using relative size weighting".
- **Discussion (pp. 9-10).** Repeats the results. Claims resilience to large systems and outliers.
- **Industrial applications (p. 10).** SIG uses the thresholds for analysis, benchmarking and certification. "Thresholds based on expert opinion have been replaced by thresholds derived with our methodology which have been used with success." (p. 10). No data is given for "with success". One external link: Luijten and Visser found that systems with higher technical quality solve issues faster, using thresholds from this method.
- **Future work (p. 10).** Validate against external quality. Choose the quantiles by a curve-fitting method (splines with free knots) instead of by eye. Apply to other metric suites and artifact types.

## Tables and figures explained

All were viewed as page images.

- **Table I and Fig. 1 (p. 3).** Quality profiles of four P2P systems. Low / moderate / high / very high: JMule 70.52 / 6.04 / 11.82 / 11.62%. LimeWire 78.21 / 6.73 / 9.98 / 5.08%. FrostWire 75.10 / 7.30 / 11.03 / 6.57%. Vuze 51.95 / 7.41 / 15.32 / 25.33%. Meaning: against a benchmark where 10% of code is "very high", Vuze has 2.5 times that share and LimeWire has half. The thresholds turn one metric into a comparison with the reference population.
- **Fig. 2 (p. 4).** Flow chart of the six steps with the data shape after each step. Useful as a model for our own method figure.
- **Table II (p. 4).** Systems by technology and license. 82 of 100 are Java, 77 of 100 are proprietary. The benchmark is mostly one company's customer base.
- **Table III (p. 4).** Systems by functionality type, 19 rows, from 1 to 14 systems per type. Shows variety of domain, but several types have only 1 to 3 systems.
- **Fig. 3 (p. 5).** Vuze McCabe as a histogram (one huge first bin of over 30,000 methods) and as a quantile plot (flat until about 0.96, then a steep rise). Meaning: a histogram hides the tail, which is the only part that matters for a threshold.
- **Fig. 4 (p. 5).** Vuze quantile plot unweighted (changes at 66%, 77%, 84%) and LOC-weighted (18%, 28%, 36%). Meaning: counted per method, almost all methods are trivial and a quantile below about 66% carries no information. Counted per line of code, the curve rises gradually and many more quantiles are usable.
- **Fig. 5 (p. 6).** All 100 systems, unweighted (a, b) and weighted (c, d), full and cropped to quantile ≥0.70 and McCabe ≤100. Unweighted curves form one tight black band. Weighted curves fan out, some reach McCabe 100 before the 95% point. Meaning: weighting is what makes systems tell apart.
- **Fig. 6 (p. 6).** Pooled curve (black) on top of the 100 per-system curves (gray). The black line runs through the dense middle of the bundle. Individual systems differ a lot from it at high quantiles.
- **Fig. 7a (p. 6).** Pooled curve with mean absolute difference above and below. The band is narrow at 0.70 and wide near 0.95-1.0. This is the evidence for "variability is in the tail".
- **Fig. 7b (p. 6).** Box plots of the share of code per risk class over the 100 systems. Low: median a little above 70%, whiskers roughly 50% to 95%. Moderate: tight box near 8-10%. High: box near 10%. Very high: median below 10%, box up to about 15%, one system near 37%. (Values read from the plot, approximate.) Meaning: medians match the design, but single systems are far away. A system can have half or four times the "expected" share.
- **Fig. 8a (p. 8).** Vuze and JMule curves, plain pooling (dashed) and relative weight (solid). The dashed line follows Vuze. The solid line lies between the two. This is the clearest picture in the paper of why plain pooling is wrong.
- **Fig. 8b (p. 8).** Relative weight vs mean of quantiles vs median of quantiles. The three curves overlap up to about 0.90 and separate after that. The mean and median curves end at a much lower maximum. Meaning: the choice of aggregation rule changes the threshold most where thresholds are usually taken.
- **Fig. 9a (p. 8).** The removed outlier system. Its weighted McCabe curve starts rising at about the 20% quantile and reaches roughly 350, with steps. It looks like generated or table-driven code. Fig. 9b: pooled curve with and without it. The dashed line is slightly above the solid line between about 0.85 and 0.97 and equal elsewhere.
- **Figs. 10-13 (p. 9).** Pooled curve and risk-class box plots for unit size, unit interfacing, module inward coupling, module interface size. Same pattern as McCabe. Unit interfacing is a step function (few distinct values: 0, 1, 2, 3, 4...), so a quantile can only land on a few possible thresholds. Its low-risk box sits near 80-85%.
- **Table IV (p. 10).** Thresholds at 70 / 80 / 90%: unit complexity 6 / 8 / 14. Unit size 30 / 44 / 74. Module inward coupling 10 / 22 / 56. Module interface size 29 / 42 / 73. Unit interfacing at 80 / 90 / 95%: 2 / 3 / 4. Meaning: for unit interfacing, a difference of one parameter moves a method across a whole risk class. Quantile thresholds on a coarse integer scale are blunt.

## Key findings to cite (with page numbers)

- Thresholds are derived by pooling measurements of 100 systems with equal weight per system and reading the 70%, 80%, 90% points of the weighted quantile curve (pp. 3-4).
- McCabe thresholds 6, 8, 14 (p. 4, Table IV p. 10). Section III prints 15 instead of 14 (p. 3).
- Benchmark: 100 Java and C# systems, about 12 million LOC, 3K to near 800K LOC each, 19 functionality types (p. 4).
- Without relative weighting, a 330K LOC system dominates a 40K LOC system in the pooled curve (p. 8, Fig. 8a).
- The mean and median of per-system quantiles give different thresholds from the weighted pooling at 70/80/90% (p. 8).
- Metric data is not normal: Shapiro-Wilk rejects normality at all quantiles (p. 8). Prior work shows power laws (p. 3).
- McCabe and LOC: Spearman 0.779, p < 0.01 (p. 7).
- Adding one outlier system barely moves the pooled curve (p. 8, Fig. 9b).
- The quantiles were changed to 80/90/95% for one metric because its variability starts later (p. 9).
- The same tool and the same scoping must be used to derive and to apply thresholds (pp. 8-9).

## Quotable sentences

> "Thresholds have been proposed for a few metrics only, mostly based on expert opinion and a small number of observations." (p. 1)

> "The method should not be driven by expert opinion but by measurement data from a representative set of systems (data-driven)" (p. 1)

> "Since these values rely on experience, it is difficult to reproduce or generalize these results. Also, the lack of scientific support can lead to dispute about the values." (p. 2)

> "The problem with this methodology is that the assumption of metrics that are normally distributed is not justified, invalidating the use of this methodology." (p. 2)

> "Performing weight normalization ensures that every system is represented equally in the benchmark, limiting the influence of bigger systems over small systems in the overall result." (p. 6)

> "Choosing a quantile for which there is very low variability (e.g. 20%) will result in a threshold which will not allow to distinguish quality between systems. Choosing a quantile for which there is too much variability (e.g. 99%) might fail to identify code in many systems." (p. 7)

> "To overcome this problem, the same tool should be used both to derive thresholds and to analyze systems using the derived thresholds." (p. 8)

> "Hence, it is extremely important to know which data is used for calibration." (p. 9)

## Methodology weaknesses and things glossed over

- **The validation is circular.** The thresholds are checked on the same 100 systems that produced them (p. 7). There is no held-out system, no cross-validation, no second benchmark. The 70/10/10/10 result follows from the construction.
- **No link to any outcome.** Nothing shows that code above the thresholds is harder to maintain or has more defects. The paper says so itself in future work (p. 10). The thresholds mean "unusual compared with the benchmark", nothing more.
- **Stability is claimed, not measured.** "The addition of more systems causes only negligible deviations" (p. 2) and "stable" (p. 3). The only evidence is one outlier system added to 100 (Fig. 9b). There is no experiment with a smaller benchmark, a different benchmark, bootstrap resampling, or leave-one-domain-out. No confidence interval on any threshold.
- **No minimum benchmark size is given.** The paper uses 100 systems and calls the set "fairly representative" (p. 4). It never says how few would be enough or what variety is required.
- **The quantiles are a judgement call.** 70/80/90% is what SIG already used (p. 4). The variability argument (p. 7) justifies "somewhere in the tail", not these three numbers. For one metric the authors switched to 80/90/95% after looking at the data (p. 9). So expert opinion moved from the threshold to the quantile.
- **Outlier removal uses experts.** Systems were dropped when experts confirmed the suspicion (p. 5). The number dropped is not reported. This weakens the "not driven by expert opinion" claim and makes the benchmark not fully reproducible.
- **Equal system weight assumes similar systems.** The reason given is "since all the systems have similar distributions" (p. 7). Fig. 5d and Fig. 6 show the systems differ widely in the tail. If the population is a mix of different kinds, the pooled quantile describes no real system.
- **The benchmark is a convenience sample.** 77 of 100 systems are from SIG customers, 82 are Java (Table II, p. 4). The data is proprietary, so the thresholds cannot be reproduced by others.
- **Internal inconsistency.** McCabe 90% threshold is 15 on p. 3 and 14 on pp. 4, 7, 10.
- **The LOC correlation is waved away.** McCabe correlates 0.779 with LOC (p. 7). Weighting McCabe by LOC therefore counts long methods twice. The paper says this "poses no problem" without testing an alternative weight.
- **Alternative aggregations are not quantified.** Mean and median of quantiles give "different" thresholds (p. 8), but the values are not shown. We cannot tell how much the rule matters.
- **Coarse scales.** For unit interfacing the thresholds are 2, 3, 4 (Table IV). On integer metrics with few values, a quantile cannot hit the target share and ties are not discussed.
- **"MAD" is defined loosely.** "Mean of the absolute differences between each value and a central point" (p. 7), split into above and below. The exact computation is not given.

## Open questions the paper leaves

- How do the thresholds move when the benchmark is resampled or reduced? Could we answer it: yes, for our bars, by bootstrap over runs and by leave-one-environment-out.
- Do benchmark-relative thresholds predict anything real? Could we answer it: yes. We have labeled fault runs, so we can report separation margin and AUROC, which this paper cannot.
- How should the quantile be chosen by rule? The paper only suggests curve-fitting as future work (p. 10). We have a natural rule that they lack: the quantile of healthy data equals one minus the accepted false-alarm rate.
- What if systems fall into clearly different groups? Not treated. For us this is the container vs bare-metal question.
- How many reference systems are enough? Not treated. We can measure it with a learning curve: bar value vs number of environments or runs used.

## How we can use it

- **Related-work sentence (draft):** "Thresholds chosen by expert judgement are hard to reproduce and to generalize (Alves et al., 2010). Alves et al. instead derive thresholds as fixed quantiles of measurements pooled over 100 systems, with every system given equal weight so that large systems do not dominate. We follow the same principle for kernel-trace measurements, but we set each bar from healthy reference runs only and we test it on environments that were not used to set it, which their study does not do."
- **Method to borrow:** the two-level weighting (pp. 3-4, 6), the quantile-curve plot with one gray line per system and the pooled line in black (Fig. 6), the box plot of per-system outcomes under the final threshold (Fig. 7b), and the three requirements data-driven, robust, pragmatic (p. 1).
- **Compare with our results:** they report no accuracy, no held-out test and no stability numbers. Our margins, AUROC, sensitivity sweep and leave-one-environment-out results go further than this paper on each point.
- **Weakness or reviewer comment of ours it helps fix:** the "bars are hand-fitted" criticism. PLAN.md ids were not looked up for this note (to verify).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- The paper is about source-code metrics, not runtime data. The link is the statistics, not the domain.
- Kernel-trace measurements (wait times, run-queue delays, syscall durations, counts per window) are also heavy-tailed and often integer-valued with many ties. The arguments against mean + k sigma (p. 2) and for quantile curves (p. 5) carry over directly.
- A long run or a busy environment produces many more events, the same way a large system has more LOC. The "large system dominates" problem (Fig. 8a) is our "long run dominates" problem.
- The scoping warning (p. 9) maps to our trace profile: the same event set, the same tool version and the same window length must be used when a bar is derived and when it is applied.
- No link to agentic RCA.

## For our threshold method

**1. The steps of its derivation method (pp. 3-4, Fig. 2).**
- Measure every entity in every system: metric value plus a size weight (LOC).
- Turn the weight into a share of the entity's own system, so each system sums to 100%.
- Build a weighted histogram per system.
- Average the histograms over systems with equal weight per system (divide by the number of systems, then sum).
- Turn the pooled histogram into a weighted quantile function at 1% steps.
- Read the thresholds at chosen quantiles: 70%, 80%, 90% (80/90/95% for one metric, p. 9).
- Why those quantiles: between-system variability is too low at low quantiles to tell systems apart, and too high at 99% so that many systems would have nothing above the bar (p. 7). The three levels also give long, medium and short-term priorities (p. 4).

**2. Requirements on the reference data and stability.**
- Stated requirement: a "representative set of systems" (p. 1), with variety in organization, domain and license (p. 4). 100 systems are used. No minimum number is given.
- The same tool and the same scoping for derivation and use (pp. 8-9). Test and generated code were excluded.
- Outlier systems are removed first, by the 1.5 IQR rule on the per-system median plus expert confirmation (p. 5).
- Stability when the set changes: only asserted (p. 2, p. 3). The single test is adding one outlier to 100 systems (Fig. 9b, p. 8). **We cannot cite this paper as evidence that quantile thresholds are stable. We must measure it ourselves.**

**3. How it argues against expert opinion and against normality.**
- Expert thresholds cannot be reproduced or generalized and invite dispute (p. 2). McCabe's own 10 was meant for one context (p. 1).
- Mean + sigma promises 16% flagged only on normal data. On real data the flagged share is not controlled (p. 2).
- The Chebyshev variant was applied with a wrong (two-tailed symmetric) form. The one-tailed Cantelli bound should be used, and the mean and sigma are themselves outlier-sensitive (p. 2).
- Prior studies show power laws, and Shapiro-Wilk rejects normality on their own data (p. 3, p. 8).

**4. Whether and how it validates.**
- In-sample only: apply the thresholds to the same 100 systems, look at box plots of the risk-class shares (p. 7, p. 9).
- No held-out data, no outcome, no error rates. One indirect pointer to an external study (p. 10).

**5. Which of (a)-(f) it supports or contradicts.**

| Our step | What the paper gives | Page |
| --- | --- | --- |
| (a) classify constants | Nothing. All its thresholds are one kind (calibrated). Its tool/scoping remarks are the closest thing to "this depends on the measuring setup". | pp. 8-9 |
| (b) fixed rule from reference data, for example a quantile | Strong support. This is the paper's whole point. One difference: its reference set is all systems, good and bad, so the quantile ranks a system in a population. Ours is healthy data only, so the quantile fixes the false-alarm rate on healthy runs. We should say this difference openly. | pp. 1, 3-4 |
| (c) report values, margins, AUROC | Partial. It reports full distributions and between-system spread, which supports "show the measured values". It has no margins and no AUROC. It criticizes ROC-derived thresholds for changing from release to release (p. 2). That is a warning against *setting* bars by ROC on fault data, not against *reporting* AUROC. | pp. 2, 6-7 |
| (d) sensitivity analysis | Weak support. It checks one outlier and three aggregation rules, without numbers. It never varies the quantile. A reviewer who knows this paper will expect more from us. | p. 8 |
| (e) leave-one-environment-out | Not done. No contradiction. This is the main gap of the paper and the main place we add something. | p. 7 |
| (f) deterministic per-site calibration script | Supports "repeatable, transparent and straightforward" and "same tool for deriving and applying". But the paper wants **one global threshold** from a pooled benchmark so that systems can be compared. Per-site calibration is the opposite choice. We need to say why: a site-specific healthy baseline is what we compare against, not a population of sites. | pp. 1, 8 |

**6. What we can copy for a measurement pooled across runs and environments.**
- **Should each environment weigh the same? The paper's answer is yes** (p. 6, pp. 7-8). Use two levels of weights:
  - inside a run, weight each observation by its size share of the run (for us: its share of the run's observed time or of the run's windows), so a run sums to 1;
  - give each run the weight 1 / (number of runs in its environment), and each environment the weight 1 / (number of environments).
  - Then take the weighted quantile of the pooled data. A run with 10 times more events, or an environment with 10 times more runs, gets no extra say.
- **Do not use the mean of per-environment quantiles** (pulled by one extreme environment, p. 8) and be careful with the median of per-environment quantiles (uses only the middle environment and is unstable in the tail with few points, p. 8).
- **Check the precondition first.** Equal weighting is justified "since all the systems have similar distributions" (p. 7). Draw our own Fig. 6: one quantile curve per environment, pooled curve on top. If the environments form separate bundles (for example container vs bare metal), one pooled bar is wrong and the bar must be per group or per site.
- **Pick the quantile where the between-environment spread is moderate** (p. 7). Report the spread at the chosen quantile (our own Fig. 7a). A bar at the 99th percentile or above sits where the spread is largest and the data points are fewest.
- **Draw our own Fig. 7b.** For each environment, the share of healthy windows above the bar. If the medians match the target but single environments are far off, the bar does not transfer, and that is exactly what leave-one-environment-out should show.
- **Freeze tool and scope.** Same kernel profile, same tool version, same window length and same filtering at calibration and at use (pp. 8-9). Record them next to each bar.
- **Outlier runs.** Use the same simple screen (1.5 IQR on the per-run median, p. 5), but make the removal rule fully mechanical. Do not copy the expert confirmation step.

**7. Criticism that applies to us.**
- We have far fewer environments than 100 systems. With 3 to 5 environments, equal weighting gives a single odd environment 20-33% of the weight, where one odd system here had 1%. The paper's outlier-resilience result (Fig. 9b) does not carry over to a small reference set.
- Choosing the quantile is still a human choice. If we pick it after looking at fault data, we have hand-fitting again under a new name. The quantile must be fixed before the evaluation and the same for all bars of one class, or derived from a stated false-alarm budget.
- In-sample checking proves nothing. If we only show that the bar splits our own runs well, we repeat this paper's weakest point.
- "Representative" must be argued, not stated. We should list what varies across our reference runs (application, kernel version, machine shape, load level) and what does not.
- Many of our measurements are counts with few distinct values. As with unit interfacing (Table IV), a quantile then gives a blunt bar and ties decide the outcome. We need a stated tie rule (for example "strictly greater than").
- A healthy-quantile bar says only "unusual for healthy runs". It does not say "this fault". The paper has the same limit: unusual is not the same as harmful (p. 10 future work).

**8. Sentences to cite.**
- For the principle: "The method should not be driven by expert opinion but by measurement data from a representative set of systems (data-driven)" (p. 1).
- For the weighting: "Performing weight normalization ensures that every system is represented equally in the benchmark, limiting the influence of bigger systems over small systems in the overall result." (p. 6)
- For keeping calibration and use identical: "the same tool should be used both to derive thresholds and to analyze systems using the derived thresholds" (p. 8).

## To verify

- DOI and proceedings page numbers. They are not printed in this PDF, so the citation fields are left empty.
- Whether the published version has the same "15" vs "14" inconsistency (p. 3 vs p. 4), or whether it is specific to this copy.
- The exact reference of Luijten and Visser (SQM 2010), if we want to cite the one external validation.
- PLAN.md ids for the reviewer comments this paper helps with. Not looked up for this note.
- Box-plot values for Fig. 7b and Figs. 10-13 were read from the images and are approximate.

## Terms

- McCabe complexity (cyclomatic complexity): a count of the independent paths through a function, used as a measure of how complex the function is.
- Benchmark (in this paper): a fixed collection of many software systems whose measurements serve as the reference population.
- Quantile function: the inverse of the cumulative distribution, giving the metric value below which a chosen share of the data lies.
- Weighted quantile: a quantile where each observation counts in proportion to a weight (here its lines of code) instead of counting once.
- Relative weight (weight ratio): an entity's weight divided by the total weight of its own system, so that every system sums to 100%.
- Quality profile: the share of a system's code that falls in each risk class defined by the thresholds.
- Risk category: one of the four classes (low, moderate, high, very high) cut out by three thresholds.
- Interquartile range (IQR): the distance between the 25th and 75th percentile, a spread measure that ignores extremes.
- 1.5 IQR rule: the box-plot convention that a point more than 1.5 IQR beyond the quartiles is a possible outlier.
- Mean absolute difference (the paper's "MAD"): the average absolute distance of values from a central value, used here to show how far systems lie from the pooled curve.
- Shapiro-Wilk test: a statistical test of whether a sample could come from a normal distribution.
- Chebyshev's inequality: a bound that holds for any distribution, saying at most 1/k² of the data lies more than k standard deviations from the mean.
- Cantelli's inequality: the one-sided version of Chebyshev's bound, 1/(1+k²).
- Power-law distribution: a heavy-tailed distribution where very large values are rare but far more common than under a normal distribution.
- Scoping: the choice of which files (for example test or generated code) are included in the measurement.
- ROC curve: a plot of true-positive rate against false-positive rate over all possible thresholds, used to pick or judge a threshold against labeled outcomes.
- Monotonic thresholds: thresholds that keep their order across risk levels, so a higher risk level never gets a lower threshold.
