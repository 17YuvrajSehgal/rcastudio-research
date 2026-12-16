# Data splitting decisions in AIOps: leakage and concept drift (Lyu et al., 2021)

Engine id: P-286

## Citation

- **APA:** Lyu, Y., Li, H., Sayagh, M., Jiang, Z. M. (J.), & Hassan, A. E. (2021). An empirical study of the impact of data splitting decisions on the performance of AIOps solutions. *ACM Transactions on Software Engineering and Methodology*, 30(4), Article 54, 1-38. https://doi.org/10.1145/3447876
- **In-text:** (Lyu et al., 2021)
- **PDF:** `research-docs/papers/AnEmpiricalStudyOfTheImpactOfDataSplitti.pdf`
- **Version:** published (ACM TOSEM, July 2021). Pages are printed as 54:1 to 54:38. In these notes "p. N" means PDF page N, which is printed page 54:N.
- **Cite key:** lyu2021datasplitting

```bibtex
@article{lyu2021datasplitting,
  author  = {Lyu, Yingzhe and Li, Heng and Sayagh, Mohammed and Jiang, Zhen Ming (Jack) and Hassan, Ahmed E.},
  title   = {An Empirical Study of the Impact of Data Splitting Decisions on the Performance of {AIOps} Solutions},
  journal = {ACM Transactions on Software Engineering and Methodology},
  year    = {2021},
  volume  = {30},
  number  = {4},
  pages   = {54:1--54:38},
  doi     = {10.1145/3447876}
}
```

## Why it matters for our paper (2–4 lines)

It is the standard software-engineering reference for two claims we need in the method and threats sections. First: if you tune and test on data mixed across time, the reported score is too high (about 0.04 to 0.08 AUC in their cases). Second: operations data changes over time, so a fixed model gets worse and should be refreshed with recent data. Our "bars frozen, then tested on data collected later" design is the same idea as their "unseen testing dataset". Our per-site calibration script is the threshold version of their "periodically updated model". The paper says nothing about new environments or new hardware, so it does not cover our leave-one-environment-out step.

## At a glance

| Item | Detail |
| --- | --- |
| Type | empirical (replication of earlier AIOps models with the split changed) |
| Data source | Google cluster trace (public) and Backblaze disk stats (public) (p. 10) |
| Scope (country, system, domain) | One Google production cluster of about 12K machines; the Backblaze data center hard drives. Two tasks: job failure prediction and disk failure prediction (p. 10-12) |
| Period | Google: May 2011, 29 days (28 used). Backblaze: 2015, 12 months (p. 11-12) |
| Sample size (N, unit) | Google: 627K jobs kept out of 670K (p. 12). Backblaze: "over 7M samples" with 19 features, from over 18M daily records (p. 12) |
| Main method | Train 5 classifiers (RF, SVM, CART, RGF, NN) with random vs time-based train/validation splits; compare the validation score with the score on a later, unseen half. Drift: Z-test on error rate between consecutive periods. Updating: sliding-window retraining vs a fixed model (p. 12-14, 17-18, 24, 27-28) |
| Evaluation (metric, baseline) | AUC, F1 (cut at 0.5), MCC (p. 13). Baselines: "baseline splitting" in RQ1 (train on all past data for each test sample, p. 14); "baseline model" in RQ2 (train on the whole first half, test on the second half, p. 18); "stationary model" in RQ4 (p. 27) |
| Main finding (one line, with number) | Random 70/30 split gives AUC 0.98 (Google) and 0.99 (Backblaze); time-based 70/30 gives 0.94 and 0.91 (p. 16). Updating a model each period adds 0.01 to 0.04 average AUC on Google, depending on the model (p. 28) |

## Section-by-section notes

### Abstract (p. 1)

- AIOps models face three data-splitting problems: imbalanced data, data leakage, concept drift. The paper studies the last two.
- Two case studies: job failures (Google trace) and disk failures (Backblaze).
- Claim 1: leakage exists. A time-based train/validation split reduces it and fits AIOps better than a random split.
- Claim 2: concept drift exists. Updating models from time to time helps. How much it helps, and what it costs, depends on the data and the model.

### 1. Introduction (p. 2-4)

- Motivation: many AIOps papers still split data at random (refs [5, 24, 57, 66], p. 4). Random splitting can put future data in the training set.
- Definitions given here:
  - Data leakage: information from the validation data that should not be available gets into the training data, so the evaluation looks better than reality (p. 2).
  - Concept drift: the distribution of the data and the relation between the variables change over time, so a model trained on old data performs poorly on new data (p. 2).
- Four research questions (p. 3): RQ1 does leakage exist; RQ2 which split reduces it; RQ3 does drift exist; RQ4 how to update models.
- They state they do not invent new techniques. They check whether known ones work for AIOps (p. 4).
- Three contributions (p. 4): first study of split decisions in AIOps; evidence that leakage and drift "can easily appear"; the two recommendations (time-based split, periodic update with care about frequency).

### 2. Background and related work (p. 4-9)

- 2.1 (p. 5-6). Imbalance is handled by resampling (over-sampling, under-sampling, SMOTE, ROSE) or cost-sensitive models. Leakage: earlier work by Kaufman et al. [39, 40] and Rosset et al. [72] says to split by time when leakage is a risk (p. 5). Drift: detection by statistical tests (Nishida and Yamauchi [64]); handling by retraining, online learning, time-based ensembles (SEA, KUE) (p. 5-6). They pick retraining because it works with any model (p. 6).
- 2.2 (p. 6-9). Table 1 lists 11 supervised AIOps studies and how each handled the three problems. Table 2 lists unsupervised ones, all on private data.
  - Random-split studies: El-Sayed et al. [24] 70/30, Botezatu et al. [5] 80/20, Mahdisoltani et al. [57] 75/25 (p. 7-8). These are the three the paper replicates.
  - Time-based split and retraining are used mostly by the industry papers on private data (Lin et al. [51], Li et al. [49], Xu et al. [89]) (p. 7).
  - Most studies train one static model and ignore drift (p. 8).
- 2.3 (p. 9). Related software-analytics work, mostly defect prediction. Points worth keeping: k-fold cross-validation can bias evaluation [79, 82]; rebalancing changes threshold-dependent metrics (precision, recall, F1) but not AUC, so AUC is better for comparing models [80].

### 3. Case study setup (p. 9-13)

- 3.1.1 Google (p. 10-11). 29 days, about 12K machines, 670K jobs, 26M tasks. Data is anonymized (hashed fields, relative timestamps). Task: predict whether a job ends in FAIL, using what is known at submission plus monitoring data from the first five minutes. 6 temporal metrics and 9 config metrics (Table 3, p. 11).
- 3.1.2 Backblaze (p. 11-12). Daily SMART snapshots of every drive. Task: use one week of data to predict a sector error in the next week. 19 temporal features, no config features (to match [57]).
- 3.2.1 Preprocessing (p. 12).
  - Google: jobs with unknown final state are removed. Jobs that start on day 29 are removed, because jobs that complete take longer than jobs that fail, so the last day shows too many failures. This is a cut-off effect at the end of collection. 627K jobs remain.
  - Backblaze: only 2015 is used. Later years have different SMART attributes, earlier years lack some.
- 3.2.2 Models (p. 12-13). RF, SVM, CART, RGF, NN, configured as in the replicated papers (RF 50 trees, NN 100 hidden nodes). Other settings picked by hand. Under-sampling of the training set to a 1:10 ratio. Positive rate: 1.5% of Google jobs and 0.07% of Backblaze samples (p. 13).
- 3.2.3 Metrics (p. 13). AUC, F1 at threshold 0.5, MCC. AUC is preferred as it does not depend on a threshold.

### 4. RQ1: Can existing AIOps solutions suffer from data leakage? (p. 13-17)

- Approach (p. 14). Three evaluation schemes (Figure 3):
  - Baseline splitting: pick N test samples at random; for each one, train on all samples that finished before it, predict that one sample. N = 15,000 (Google), 150,000 (Backblaze). The idea: no honest scheme should beat this.
  - Random splitting, ratios 50/50 to 90/10.
  - Time-based splitting, same ratios.
- Only RF and CART, 10 repeats, because the baseline needs up to 150,000 trainings per model (p. 15).
- Results (p. 15-16).
  - Random splitting scores higher than the baseline. Google RF: all five ratios, all three metrics. Google CART: only 70/30, 80/20, 90/10. Backblaze: AUC always higher; F1 and MCC higher only at the larger training ratios.
  - Statistical tests (Wilcoxon, p < 0.05): significant for Google RF on all metrics; for Google CART only at 80/20 and 90/10; for Backblaze AUC at all ratios; F1 and MCC not significant at some ratios.
  - Random vs time-based at 70/30: AUC 0.98 vs 0.94 (Google) and 0.99 vs 0.91 (Backblaze) (p. 16).
  - Time-based scores are lower than the baseline (p. 16).
- Discussion (p. 16). The cause they give: the failure rate itself changes over time (Figure 5). Google daily rate moves between 0.5% and 3%. Backblaze monthly rate falls from 0.19% to 0.02%, about 90% lower. A random split lets training see the failure rate of the future.
- Summary box (p. 17): random splitting "may cause" leakage.
- What this means: the leak here is not a leaked feature. It is knowledge of how the data looks later in time. The logic is indirect: "random beats an upper bound, so something leaked."

### 5. RQ2: Which split reduces the leakage? (p. 17-23)

- Approach (p. 17-18, Figure 6).
  - Cut the data in the middle of the time span. The second half is the "unseen testing dataset" and is never touched during training or validation.
  - Split the first half into training and validation, either at random or by time, ratios 50/50 to 90/10.
  - Compare the validation score with the score on the unseen half. If there is no leakage, the two should be equal (p. 17).
  - "Optimism" = validation score minus unseen-test score (p. 18).
  - 100 repeats. Effect size by Cliff's delta (negligible < 0.147, small < 0.33, medium < 0.474, large >= 0.474). Ranking of optimism by Scott-Knott clustering (p. 18).
  - "Baseline model" here = trained on the whole first half, tested on the second half (p. 18).
- Results.
  - Google, NN, 70/30: AUC optimism 0.045 with random split, 0.004 with time-based split (p. 18). So the random split overstates AUC about ten times more.
  - Random splitting: the validation-vs-test difference has a large effect size for every model, ratio and metric (p. 18).
  - Time-based splitting: four models (Google) and three models (Backblaze) show a negligible-to-medium effect on at least one metric and ratio (p. 19). Read carefully: this also means many time-based cells are still "large".
  - Scott-Knott (Figure 9): the least-biased groups (first 10) are all time-based; the most biased (last five) are all random (p. 19).
  - Backblaze RF 70/30: random-split validation AUC is 0.08 away from the baseline model; time-based is 0.02 away (p. 20-21).
  - CART with random splitting has the largest optimism in both data sets (p. 21).
  - Split ratio matters little, except 90/10, which often gives the biggest optimism, also for some time-based cases (CART/T90, RGF/T90) (p. 21).
- Discussion (p. 21-23).
  - Confusion matrices (Figures 10, 11): with a random split the model predicts more positives. Both true positives and false positives go up. The authors' reading: the model has seen failure patterns from the whole period (p. 23).
  - Why AUC is high but F1 and MCC are low: classes are very unbalanced. On Backblaze 90% of failures are caught and only 0.27% of healthy samples are flagged, yet false alarms (0.27% of all samples) outnumber true detections (0.09%) three to one (p. 22).
  - Hyperparameters changed by random search: same conclusions. Backblaze RF 70/30: random split 0.986 validation vs 0.923 unseen (optimism 0.063); time-based 0.934 vs 0.927 (optimism 0.007); baseline model 0.923 (p. 23).
- Summary box (p. 23): results reported from random splits could be higher than on unseen data; bias is larger with CART or with 90/10; time-based splitting is "more appropriate".

### 6. RQ3: Is there concept drift? (p. 24-26)

- Approach (p. 24). Periods: one day (Google), one month (Backblaze). For each period: train on it, measure the error rate on it by 10-fold cross-validation, measure the error rate on the next period, compare with a two-proportion Z-test. p < 0.05 means drift. Size of drift = relative change in error rate.
- Period sizes follow earlier industry practice: one-month windows [51, 49]; daily updates with a 90-day sliding window [89] (p. 24).
- Results (p. 25).
  - Google: RF, NN and CART each flag 19 of 27 period changes (70%). The sentence then gives 18 and 17 for "CART and SVM". CART is named twice. One of them is probably RGF (see "To verify").
  - Backblaze: CART flags all 11; RF, NN, RGF, SVM flag 5, 4, 6, 4 of 11.
  - Size: relative error-rate change up to 2.2, 1.8, 1.2, 3.0, 2.6 on Google (RF, NN, CART, RGF, SVM) against 0.7, 0.7, 1.8, 0.5, 0.3 on Backblaze. Google drifts more.
  - The number of drifts found depends on the model. Their explanation: CART overfits each period more (p. 25).
- Discussion (p. 26). Correlations between variables change over time (Figure 13). Google: they jump around. Backblaze: they move slowly.
- Summary box (p. 26): drift exists; people should "proactively detect and address" it.

### 7. RQ4: How to maintain and update deployed models? (p. 27-32)

- Approach (p. 27-28, Figure 14).
  - Stationary model: trained once on the first half (14 days / 6 months).
  - Periodically updated model: trained on a sliding window of the same length, moved forward one period at a time, tested on the next period.
  - They do not retrain on all history: it scales badly, and [51] reports it may not be better than a recent window (p. 27).
  - Update frequency: divide the data into N equal chunks, N from 4 to 24, window always half the data. N = 2 is the stationary model (p. 28, Figure 16 caption p. 30).
- Results.
  - Updated models beat stationary ones, and the gap grows as the test period moves away from the training period (p. 28).
  - Google: after the 17th period all models differ significantly with at least a medium effect, with listed exceptions. 11, 10, 10, 10, 7 of 13 test periods differ on all three metrics for RF, CART, NN, RGF, SVM (p. 28).
  - Backblaze: weaker. Only five test periods can differ at all; 1 or 2 of the 5 show no clear difference for at least one metric (p. 28).
  - Size of gain: CART gains 0.04 average AUC on Google from updating; SVM only 0.01 (p. 28).
  - More frequent updates: Backblaze CART AUC goes 0.84 (stationary) to 0.85 (N = 4) to 0.88 (N = 24) (p. 29). SVM on Backblaze shows no gain (p. 29).
  - Cost: NN from N = 4 to N = 24 costs 6.0 times (Google) and 5.6 times (Backblaze) more for +1.99% and +0.78% AUC. RF on Backblaze costs only 1.8 times more (p. 30).
  - Training cost grows with frequency, testing cost stays the same. With under-sampling, training can be as cheap as testing (ratio training/testing 0.59, 0.48, 0.49 for RF, RGF, SVM on Backblaze; 32.90 for NN, 3.15 for CART) (p. 31).
- Discussion (p. 31-32).
  - Prequential AUC (AUC over a sliding window of recent samples; 10K samples Google, 100K Backblaze) for RF agrees: the updated model is better for most of the stream (Figure 18).
  - With tuned hyperparameters the same trend holds. CART on Google: both start at 0.90; the stationary model ends at 0.83, the updated one at 0.90 (p. 31).
  - No evidence that highly tuned models are more sensitive to drift (p. 32).
- Summary box (p. 32): update periodically; more often is usually better but costs more; both depend on model and data.

### 8. Threats to validity (p. 32-33)

- External: two data sets, five classic models, two tasks. "While we do not generalize our results" (p. 32). No online or deep models.
- Internal: 100 repeats and several ratios; natural periods (day, month) chosen for convenience.
- A key clarification (p. 33): leakage inflates the evaluation. It does not change how the model really performs when trained on history and applied to new data.
- Construct: F1 and MCC use the 0.5 cut, so conclusions on them may change with the threshold; AUC is used to guard against that (p. 33).

### 9. Conclusions and future work (p. 33-34)

- Repeats the two recommendations.
- Future work: other model types (online, deep), automatic detection and mitigation of leakage and drift, cheaper ways to maintain models.

### Appendices

None. References are on p. 34-38.

## Tables and figures explained

All figures below were looked at as rendered page images, except Figure 2.

- **Table 1 (p. 7).** 11 supervised AIOps studies. Columns: models, data type, how they handled imbalance, drift, leakage, and whether data is public. Meaning: the public-data papers mostly use random splits and static models; the private industry papers use time splits and retraining. So the weaker practice is concentrated in the reproducible academic work.
- **Table 2 (p. 8).** Unsupervised AIOps studies, all private. Not evaluated, because no ground truth is available (p. 10).
- **Table 3 (p. 11).** Feature groups per data set. Google 6 temporal + 9 config; Backblaze 19 temporal + 0 config.
- **Table 4 (p. 13).** Formulas for AUC, F1, MCC.
- **Figure 1 (p. 3).** Pipeline drawing: splitting (leakage), resampling (imbalance), deployment and maintenance (drift). No data.
- **Figure 2 (p. 10).** Data schemas. Not rendered; it carries no result.
- **Figure 3 (p. 14).** Drawing of the three schemes. Random: validation blocks scattered through time. Time-based: validation is the last block. Baseline: all past data, then one sample.
- **Figure 4 (p. 15).** Box plots of AUC, F1, MCC for RF and CART, random and time-based at five ratios, with the baseline as a blue line. By eye: random boxes sit on or a little above the line; time-based boxes sit below it. For Google RF the AUC differences are tiny (all close to 1.0). The clearest gap is Backblaze CART AUC (random near 0.95 or more, time-based near 0.85). Meaning: the leakage evidence is strong for some model and data pairs and thin for others. The caption says the blue line is the "median AUC" of the baseline, but a line is also drawn in the F1 and MCC panels.
- **Figure 5 (p. 16).** Failure rate over time. Google: jumpy, about 0.5% to 3% with two spikes near days 10 and 19. Backblaze: steady fall from about 0.19% to under 0.03%. Meaning: the base rate itself is not stable, so any fixed alarm level tuned on the pooled year fits neither the start nor the end.
- **Figure 6 (p. 18).** Flow of the RQ2 experiment: first half is split, second half is held out, repeat 100 times.
- **Figure 7 (p. 19), Google.** Validation (blue) vs unseen test (green) per model, metric and split; letters N/S/M/L give the effect size. Random splits (R50-R90): blue is clearly above green everywhere, all "L". Time-based (T50-T90): blue and green are close; for NN and CART at T50/T60 the validation AUC is even below the test AUC. Most time-based cells are still marked "L". Meaning: "L" here does not mean a big gap. With 100 low-variance repeats, a gap of 0.004 AUC can still get a medium or large label. Read the size of the gap, not the letter.
- **Figure 8 (p. 20), Backblaze.** Same layout. Random: validation AUC near 1.0 for RF, CART, RGF against test near 0.92 (RF, RGF) or 0.85 (CART). Time-based: close at T50-T70, but the validation AUC climbs above the test AUC at T80/T90 for RF, CART and RGF. Meaning: a time split alone does not remove optimism when the validation slice is small or the data keeps drifting (the failure rate falls all year).
- **Figure 9 (p. 21).** Scott-Knott ranking of AUC optimism. 19 groups for Google, 15 for Backblaze. Time-based boxes (teal) are at about 0, some slightly negative. Random boxes (red) fill the right side; the worst (CART random) are near 0.08 to 0.10 on Google by eye. On Backblaze at least one time-based box sits in a group together with random ones. Meaning: the ordering is clear, the separation is not perfect.
- **Figures 10, 11 (p. 22).** Confusion matrices, RF 70/30, as shares of all samples. Google random: TP 0.98%, FP 0.84%, FN 0.35%, TN 97.83%. Google time-based: TP 0.64%, FP 0.7%, FN 0.52%, TN 98.14%. Backblaze random: TP 0.09%, FP 0.27%, FN 0.01%, TN 99.63%. Backblaze time-based: TP 0.05%, FP 0.16%, FN 0.01%, TN 99.77%. Meaning: under the honest split the Google model finds about 55% of failures (0.64 of 1.16) instead of about 74% (0.98 of 1.33). These two percentages are my own arithmetic from the figure. Even in the best case, false alarms are as many as or more than true detections.
- **Figure 12 (p. 25).** Relative change of error rate between consecutive periods, per model; triangles = drift, dots = no drift. Google: most points are triangles, with single peaks up to about 3. Backblaze: mixed, CART all triangles. All plotted values are at or above 0.
- **Figure 13 (p. 26).** Spearman correlations of selected variable pairs over time. Google lines wobble with a spike near period 18. Backblaze lines drift slowly; one pair moves from about 0.45 to about 0.75.
- **Figure 14 (p. 27).** Drawing: stationary = fixed training block; updated = sliding block right before the test period.
- **Figure 15 (p. 29).** Per-period AUC, F1, MCC, stationary vs updated. Google: updated line is above from about period 17 on, by a small margin; both lines move up and down together much more than they differ from each other. Backblaze: lines nearly overlap; for SVM the stationary F1 is slightly above the updated one in the later periods. Meaning: which period you test on changes the score more than whether you updated.
- **Figure 16 (p. 30).** AUC vs number of periods N. Slow rise that flattens after about N = 6 to 10 for most models. Google CART is noisy (about 0.78 to 0.82). Backblaze SVM is flat or slightly down. Meaning: most of the gain comes from updating at all, not from updating very often.
- **Figure 17 (p. 30).** Time cost relative to the static model. Linear in N. Google: about 8 to 12 times at N = 24. Backblaze: about 2 times for RF, RGF, SVM, about 4 for CART, about 10 for NN.
- **Figure 18 (p. 32).** Prequential AUC for RF. Google moves between about 0.85 and 1.0. Backblaze moves between about 0.7 and 1.0; near 2.1M samples the stationary model drops to about 0.7 while the updated one stays near 0.83. Meaning: there are bad stretches where the fixed model fails much more than on average. An average over the whole test set hides them.

## Key findings to cite (with page numbers)

- Random 70/30 split: average AUC 0.98 (Google) and 0.99 (Backblaze). Time-based 70/30: 0.94 and 0.91 (p. 16).
- Google NN 70/30: AUC optimism 0.045 (random) vs 0.004 (time-based) (p. 18).
- Backblaze RF 70/30 with tuned hyperparameters: 0.986 validation vs 0.923 unseen under random split (optimism 0.063); 0.934 vs 0.927 under time-based split (optimism 0.007) (p. 23).
- With random splitting, the validation-vs-unseen difference has a large effect size for all models, ratios and metrics (p. 18).
- A 90/10 ratio often gives the largest optimism, also for some time-based splits (p. 21).
- The Backblaze failure rate fell from 0.19% to 0.02% within one year; the Google daily failure rate moved between 0.5% and 3% (p. 16).
- Drift between consecutive periods: 19 of 27 on Google (RF, NN); 4 to 6 of 11 on Backblaze for four models and 11 of 11 for CART (p. 25).
- Updating each period: +0.04 average AUC (CART) and +0.01 (SVM) on Google (p. 28). The gap grows with the distance between training and test periods (p. 28).
- Tuned CART on Google: stationary model goes from 0.90 to 0.83 AUC over the test periods, the updated model stays at 0.90 (p. 31).
- Update frequency 4 to 24 for NN: +1.99% and +0.78% AUC for 6.0 and 5.6 times the cost (p. 30).
- Leakage biases the evaluation, not the real performance of the deployed model (p. 33).

## Quotable sentences

> "Using a time-based splitting of training and validation datasets can significantly reduce such data leakage, making it more appropriate than using a random splitting in the AIOps context." (p. 1)

> "Periodically updating AIOps models can help mitigate the impact of such concept drift, while the performance benefit and the modeling cost of increasing the update frequency depend largely on the application data and the used models." (p. 1)

> "in a real scenario, one can only have the knowledge of the distribution of the failure rate before the testing time." (p. 16)

> "Ideally, if no data leakage exists, then the evaluated performance of a model on the validation dataset should be identical to its performance on the unseen testing data." (p. 17)

> "Randomly splitting operation data for the training and validation of a model may cause data leakage problems in AIOps solutions that impact a model's realistic evaluation." (p. 17)

> "while the data leakage issues impact the evaluation of AIOps models (i.e., over-estimate the model performance), they do not impact the actual performance of a model that is trained on collected historical data and applied on unseen field data." (p. 33)

## Methodology weaknesses and things glossed over

- **Only one kind of leakage is studied.** It is time leakage through the split. Feature leakage and group leakage are not tested. On Backblaze each sample is a one-week window of a disk and windows of the same disk on neighbouring days overlap heavily; a random split puts near-copies of the same disk on both sides. The paper does not separate this "same entity on both sides" effect from the "future data" effect. So we cannot tell how much of the 0.08 AUC comes from time and how much from repeated disks. (This is my reading; the paper does not discuss it.)
- **The RQ1 argument is indirect.** "Random beats the baseline, so there is leakage." The baseline is tested on N randomly chosen samples, including early ones with little past data, so it is not a clean upper bound. For Google CART at 50/50 and 60/40, and for F1/MCC on Backblaze, random does not clearly beat it (p. 15-16). Only RF and CART, 10 repeats.
- **Time-based splitting is not shown to be unbiased, only less biased.** Many time-based cells still have a "large" effect size (Figures 7, 8), and on Backblaze the T80/T90 validation AUC is above the unseen AUC for three models. The text reports the favourable side ("four and three models show a negligible to medium effect", p. 19).
- **Effect-size letters mislead.** Cliff's delta on 100 repeats with very low spread calls a 0.004 AUC gap "medium". The paper gives few absolute gaps in the text; one has to read them off the plots.
- **Where does the randomness come from in the 100 time-based repeats?** A time split is fixed. The spread can only come from under-sampling and model seeds. Not stated.
- **Drift test mixes two things.** Training-period error is measured by random 10-fold cross-validation inside the period (itself an optimistic, random split); next-period error is a true forward test. Part of the "drift" may be this difference in procedure. With very large n, the Z-test also flags tiny differences. Figure 12 shows only values at or above zero; the text does not say whether an absolute value was taken.
- **Drift count depends on the model** (CART 11 of 11, SVM 4 of 11 on Backblaze, p. 25). So the test measures model instability as much as data change.
- **Window length never varied.** The sliding window is always half the data. "Recent window vs all history" is not tested, only cited from [51] (p. 27). So the paper cannot say how much data an update needs.
- **Update gains are small and uneven.** 0.01 to 0.04 AUC on Google, close to nothing on Backblaze for some models (Figure 15). This is smaller than the leakage effect (0.04 to 0.08 AUC). The summary box words it more strongly than the plots.
- **No drift-triggered updating.** Updates are by calendar only. The paper recommends detecting drift (p. 26) but never uses detection to decide when to update.
- **Retraining needs fresh labels.** In practice a failure label arrives late (a disk fails a week later). The cost of getting labels is not discussed.
- **Time only, one system each.** One cluster for 29 days, one data center for one year. Nothing about moving a model to another cluster, another hardware type, or another workload. Seasonal effects cannot be seen in 29 days.
- **Small inconsistencies.** Google positive rate is 1.5% on p. 13 and 1.30% on p. 22. The text on p. 22-23 says the Google random-split false positive share is 0.94%; Figure 10 shows 0.84%. The same text calls these cell shares "rates". CART is named twice in the drift counts on p. 25. Reference [88] points to the 2019 Google trace although the data used is the May 2011 trace. Reference [89] is listed as ATC'15.
- **F1 and MCC at a fixed 0.5 cut** on under-sampled training data (1:10) but natural-rate test data. The cut is never calibrated. The paper admits the threshold threat (p. 33).

## Open questions the paper leaves

- How much of the optimism comes from repeated entities (same disk, same user, same campaign) rather than from time? — We can answer it for our data: compare a random run-level split, a split by campaign, and a split by date.
- Does a time-based split stay honest when the system or hardware changes, not only the date? — Our leave-one-environment-out and unseen-machine-shape set test exactly this.
- How much recent data is enough for an update? — Our calibration script can be run with 5, 10, 20 healthy runs to show where the bars stop moving.
- Should updates be triggered by a detected change instead of by the calendar? — Our "re-run when the workload changes" rule is a trigger-based version; we could show one case.
- Do fixed rule-based thresholds drift the same way as learned models? — Not covered. Our constants classification can say which bars are expected to drift (workload-dependent) and which are not (physical or kernel constants).
- Do the results hold for unsupervised or healthy-data-only methods? — The paper excluded them (p. 10). Our calibrated bars are of this type.

## How we can use it

- **Related-work sentence (draft):** Lyu et al. (2021) replicated three AIOps failure predictors and showed that a random train/validation split overstates AUC (0.98 and 0.99 against 0.94 and 0.91 with a time-ordered split), and that a model kept fixed loses accuracy as the test period moves away from the training period. We therefore freeze all thresholds before collecting the held-out set, and we provide a calibration script that refreshes the site-dependent thresholds from recent healthy runs.
- **Method to borrow:**
  - The three-way layout of p. 17: tuning data, validation data, and a later unseen set that nothing touches.
  - The "optimism" number (validation score minus unseen score, p. 18) reported per blueprint or per family.
  - Reporting results per period, not only pooled (Figures 15, 18).
  - Comparing a fixed model with a refreshed one on the same later data (Figure 14) to show what recalibration buys.
- **Compare with our results:** our optimism per family against their 0.004 to 0.007 (time split) and 0.045 to 0.063 (random split) AUC. If ours is in the first range, we can say so with this paper as the yardstick.
- **Weakness or reviewer comment of ours it helps fix:** the "bars are overfitted to the data they were built on" objection. PLAN.md ids not checked (to verify).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Weak link on data type: the Google "trace" is a cluster scheduler log of jobs and tasks, not a kernel trace. Backblaze is SMART counters. No tracing, no RCA, no agents.
- Real link on method: any detector built from observability data collected over months has the same time-order problem. Our blueprint bars were tuned over several campaigns, so run-level random evaluation would be the practice this paper criticizes.
- Real link on drift: workload and base rates change (Figure 5). Bars that depend on the workload (rates, counts per second, latency levels) are the ones that will go stale. This supports splitting our constants into fixed and site-calibrated ones.
- The p. 12 cut-off effect (jobs starting on the last day look like failures) is the same kind of trap as trace windows that end before a slow request finishes.

## To verify

- p. 25: which model has 18 drifting periods on Google (text says "CART" twice; probably RGF). Cannot be settled from the PDF.
- p. 22-23 vs Figure 10: 0.94% or 0.84% false positive share for the Google random split. The figure shows 0.84%.
- Google positive rate: 1.5% (p. 13) or 1.30% (p. 22). Possibly before and after filtering; not stated.
- Whether Figure 12 plots absolute values of the relative error change.
- PLAN.md ids for the "How we can use it" entry.
- Reference [89] (Xu et al.) year and reference [88] (which Google trace) if we cite them through this paper; check the originals.

## For our threshold method

**What kinds of leakage it finds, and how large.**

- One kind only: time leakage from the split. Training data that lies later in time than the validation data tells the model how failure rates and patterns look in the future (p. 14, 16).
- Size, in AUC: 0.98 vs 0.94 (Google) and 0.99 vs 0.91 (Backblaze) for random vs time-based 70/30 (p. 16). Against a truly unseen later half: optimism 0.045 vs 0.004 (Google NN, p. 18) and 0.063 vs 0.007 (Backblaze RF, p. 23). So a random split overstates AUC by roughly 0.04 to 0.08; an ordered split by under 0.01 in the reported examples.
- It grows with small validation sets (90/10, p. 21) and with models that fit the data closely (CART, p. 21).
- Not covered: leaked features, the same entity on both sides, tuning on the test set. The last one is our main risk (bars adjusted after looking at runs). The paper's logic still applies: anything used to set a bar must not be used to score it.

**What split it recommends, and why.**

- Split by time: all training data earlier than all validation data (p. 14, Figure 3). Reason: in real use only the past is known (p. 16), and this split gives validation scores closest to the scores on later unseen data (p. 18-21).
- The unit is the sample's timestamp (job, disk-week). For drift and updating the unit is a natural period: day for a 29-day data set, month for a 12-month one (p. 24).
- On top of that, a later block that is never touched until the end (the second half, p. 17). This is the part that matters most for us.
- It does not recommend any split by system, host or environment.

**What it says about drift and updating.**

- Drift is common: 19 of 27 day-to-day changes on Google, 4 to 11 of 11 month-to-month changes on Backblaze, depending on the model (p. 25).
- A fixed model gets worse with distance in time (p. 28). Tuned CART on Google falls from 0.90 to 0.83 AUC in two weeks (p. 31).
- Update with the most recent data in a sliding window, not all history (p. 27). Window size was not studied.
- How often: daily (Google) or monthly (Backblaze) in the main experiment; 4 to 24 updates over the data set in the frequency experiment (p. 28). No single answer: "the frequency of model update should be cautiously considered in the context of the dataset and the used models" (p. 34).
- Gain: 0.01 to 0.04 average AUC on Google (p. 28); about 0.03 for CART on Backblaze from N = 4 to 24 (p. 29); nothing for SVM on Backblaze (p. 29). Most of the gain comes from updating at all (Figure 16).
- Cost: grows in line with the number of updates; 1.8 to 6 times going from 4 to 24 updates (p. 30).

**Which of (a)-(f) it supports or contradicts.**

| Step | Verdict | Where |
| --- | --- | --- |
| (a) classify constants | No direct statement. Indirect support: only some relations in the data move over time (Figure 13, p. 26), so it makes sense to mark which bars depend on the site and which do not. | p. 26 |
| (b) calibrated bars by a fixed rule from healthy data | Not covered (the paper is supervised and needs failure labels). One constraint follows: calibration data must be older than the data used for scoring. | p. 16 |
| (c) margins and AUROC | Supports AUROC as the threshold-free metric. Warns that high AUC can hide many false alarms when faults are rare, so also give false-alarm counts. | p. 13, 22, 33 |
| (d) sensitivity analysis | Mild support. They repeat everything with other hyperparameters and five split ratios as a robustness check. | p. 23, 31 |
| (e) held-out set collected after the freeze | Strong support. This is their "unseen testing dataset" design, and it is the yardstick that exposes optimism. | p. 17-18 |
| (e) leave-one-environment-out, unseen machine shape | Neither supported nor contradicted. The paper only varies time. We go beyond it here. | p. 32-33 |
| (f) per-site calibration, re-run on workload change | Supports refreshing from recent data. Differs in the trigger: they update by calendar, we update on workload change. They do say drift should be detected (p. 26). | p. 26-28 |

Nothing in the paper contradicts (a)-(f). One caution for (f): update gains were small and not uniform, so we should measure the gain of recalibration and not assume it.

**How to split and report so the criticism does not apply.**

- Never split runs at random inside a campaign, and never calibrate and score on runs of the same campaign or the same day. Use the campaign (collection date) as the unit. All calibration runs must be older than all scoring runs.
- Give the freeze date and the git commit of the bars. State that the held-out set was collected after that date and that no bar was changed afterwards.
- Report three numbers side by side: score on the development data, score on later runs from known environments, score on the after-freeze set on the unseen machine shape. The differences are the "optimism" (p. 18). Say them as plain gaps, not only as effect-size letters.
- Keep the held-out set large enough. Small validation sets gave the largest optimism (p. 21).
- Report per campaign or per collection month, not only pooled, so a slow slide is visible (Figures 15, 18).
- For the calibration script, show fixed bars against re-calibrated bars on the same later data (the Figure 14 design), and say how many healthy runs the script needs.
- In threats to validity: time order and environment are mixed in our data (campaigns added applications and fault families over the months, all on one machine shape). Leave-one-environment-out handles the environment part; the after-freeze set handles the time part and the machine part together, so we cannot separate these two.
- Use the p. 33 clarification: leakage would make our reported numbers too good; it would not make the bars themselves worse. So the fix is in how we evaluate, not in the bars.

**One or two sentences to cite.**

- "Using a time-based splitting of training and validation datasets can significantly reduce such data leakage, making it more appropriate than using a random splitting in the AIOps context." (p. 1)
- "Periodically updating AIOps models can help mitigate the impact of such concept drift, while the performance benefit and the modeling cost of increasing the update frequency depend largely on the application data and the used models." (p. 1)
- Numbers to attach: AUC 0.98/0.99 (random) vs 0.94/0.91 (time-based) (p. 16); optimism 0.063 vs 0.007 (p. 23).

## Terms

- AIOps: using machine learning on operations data (logs, metrics, traces, alerts) to help run large software systems.
- Data leakage: information that would not be available in real use gets into the training data, so the test score looks better than it will be in practice.
- Random splitting: assigning samples to training and validation by chance, ignoring when they were recorded.
- Time-based splitting: putting all earlier samples in training and all later samples in validation.
- Baseline splitting (this paper, RQ1): for each test sample, train a model on all data that came before it; used as a reference that no honest split should beat.
- Unseen testing dataset: a later block of data that is kept away from both training and validation and is used once at the end.
- Optimism: the validation score minus the score on unseen later data; a positive value means the evaluation was too favourable.
- Concept drift: the data and the relation between inputs and outcome change over time, so an old model fits new data less well.
- Stationary model: a model trained once and never updated.
- Periodically updated model: a model retrained at fixed intervals on the most recent data.
- Sliding window: a fixed-length block of the most recent data that moves forward as time passes.
- AUC (AUROC): area under the curve of true positive rate against false positive rate over all thresholds; 0.5 is chance, 1.0 is perfect; it does not depend on one chosen threshold.
- F1 score: the harmonic mean of precision and recall at one chosen threshold.
- MCC (Matthews correlation coefficient): one score from all four cells of the confusion matrix; it stays meaningful when classes are very unequal in size.
- Prequential AUC: AUC computed over a moving window of the most recent predictions, to follow performance over time.
- Under-sampling: dropping part of the majority class in the training data so the classes are closer in size.
- Cliff's delta: an effect size that says how often values of one group are larger than values of another, without assuming a normal distribution.
- Scott-Knott clustering: a statistical method that sorts many groups into ranked clusters whose means do not differ significantly inside a cluster.
- Two-proportion Z-test: a test of whether two rates (here error rates in two periods) differ by more than chance.
- SMART attributes: health counters that hard drives report about themselves, such as reallocated sectors.
- CART / RF / RGF / SVM / NN: decision tree / random forest / regularized greedy forest / support vector machine / neural network, the five classifier types used.
