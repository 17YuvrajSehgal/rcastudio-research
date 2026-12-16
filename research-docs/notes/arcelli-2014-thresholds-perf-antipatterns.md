# Thresholds in model-based detection of performance antipatterns (Arcelli, Cortellessa, Trubiani)

Engine id: P-287

Page numbers below are the paper's printed numbers ("x / 30"). The PDF has one cover page, so PDF page = printed page + 1.

## Citation

- **APA:** Arcelli, D., Cortellessa, V., & Trubiani, C. (2013). Experimenting the influence of numerical thresholds on model-based detection and refactoring of performance antipatterns. *Electronic Communications of the EASST*, 59 (Special issue of the First Workshop on Patterns Promotion and Anti-patterns Prevention, PPAP 2013), 1-30. {DOI: not printed in the PDF, to verify}
- **In-text:** (Arcelli et al., 2013)
- **PDF:** `research-docs/papers/Arcelli_2014_ThresholdsPerfAntipatterns.pdf`
- **Version:** Published workshop special issue (ECEASST, ISSN 1863-2122, cover page). The cover and every footer say "Volume 59 (2013)". Our file name and notes name say 2014; the PDF itself never says 2014. Year to verify.
- **Cite key:** arcelli2013thresholds

```bibtex
@article{arcelli2013thresholds,
  author  = {Arcelli, Davide and Cortellessa, Vittorio and Trubiani, Catia},
  title   = {Experimenting the Influence of Numerical Thresholds on Model-based Detection and Refactoring of Performance Antipatterns},
  journal = {Electronic Communications of the EASST},
  year    = {2013},
  volume  = {59},
  number  = {},
  pages   = {1--30},
  doi     = {}
}
```

Fields left empty or unsure: `doi` (not in the PDF), `year` (2013 in the PDF, 2014 in our file name), `number` (none printed).

## Why it matters for our paper (2–4 lines)

This is a small, early paper that says out loud what our threshold method assumes: rule-based performance detectors cannot avoid numeric bars, and the detection result changes when the bars move a little. It is useful in **related work** and in the **method motivation** (why we classify constants and run a sensitivity analysis). It is also a good **negative example**: its threshold rule is a heuristic from the same system it tests, its "recall" has no real ground truth, and it uses one toy model. We can cite it as the problem statement and show that our design (healthy-data quantiles, measured values, margins, leave-one-environment-out) fixes what it leaves open.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method illustration with a small sensitivity experiment (workshop paper) |
| Data source | One hand-built UML + MARTE software model ("E-Commerce System", ECS), solved as a queueing network with Java Modeling Tools (p. 9, p. 13). No real system, no measured traces |
| Scope (country, system, domain) | Design-time performance models; e-commerce example; 3 of 12 antipatterns studied (Blob, Concurrent Processing Systems, Traffic Jam) (p. 5) |
| Period | Not applicable (model, not field data). Simulation shown from 150 s to 1800 s (Fig. 7, p. 17) |
| Sample size (N, unit) | 1 software model. 4 possible Blob occurrences, 5 possible CPS occurrences, 1 Traffic Jam occurrence (p. 19, p. 22, p. 16). 5 Blob variations, 6 CPS variations, 13 combined variations (Tables 14, 16, 18) |
| Main method | Fix thresholds by hand, detect, refactor, re-solve the model. Then move 2 to 4 thresholds by small steps and recount detections |
| Evaluation (metric, baseline) | Own versions of "recall" and "precision" (p. 18-19). Baseline = the first fixed threshold values (Tables 11-13). No ROC, no margins, no statistics |
| Main finding (one line, with number) | The threshold setting with the best precision (5/5) has only 5/9 recall; the setting with 9/9 recall has 5/9 precision (Tables 18-19, p. 24-26) |

## Section-by-section notes

### Abstract (p. 1)

- Performance antipatterns are known bad design practices that cause poor performance. They have known fixes (refactorings).
- Their definitions contain numeric thresholds. Some thresholds are on **performance indices** (example: device utilization). Some are on **design features** (example: number of interface operations).
- The paper studies (i) how the set of detected antipatterns changes when thresholds change, and (ii) how thresholds affect how hard the refactoring is.
- It uses one example and measures the effect with precision and recall.

### 1. Introduction (p. 1-3)

- Setting: model-based Software Performance Engineering. You build a performance model early, solve it, and change the design before code exists (p. 1).
- The stated problem: analysis gives numbers (mean response time and so on), but designers need design changes. Reading the numbers "is today exclusively based on the analysts' experience and therefore it suffers of lack of automation" (p. 2).
- Figure 1 (p. 2) shows the process: (1) software model to performance model, (2) solve the model to get performance indices, (3) interpret results. Step 3 has three boxes: **Thresholds Binding**, then antipattern detection, then refactoring. The loop goes back to step 1 with the refactored model.
- "Thresholds binding" is the focus. It takes parametrized antipattern rules, picks numeric values, and gives executable rules (p. 3).
- Goal: analyse the influence of thresholds on detection and refactoring, measured with precision and recall (p. 3).
- The whole loop can run many times, because many antipatterns can be found and each has several possible fixes (p. 3).

### 2. Related work (p. 3-4)

- Code smell and antipattern detection ranges from manual inspection to "metric-based heuristics ... using rules and thresholds on various metrics" (DECOR, [MGDM10]) or Bayesian Belief Networks ([KVGS11]) (p. 3-4).
- Their own work is at design level, earlier in the life cycle (p. 4).
- Other model-based approaches: evolutionary search over the design space ([MKBR10]), which is slow because the space is huge; rule-based diagnosis on Layered Queueing Networks ([Xu12]), limited to bottlenecks and long paths (p. 4).
- Search-based refactoring work is listed; the shared limit is a huge search space (p. 4).
- What is missing: no related work on **how to set thresholds from data** (no reference to benchmark-based thresholds, quantiles, ROC). The section is about detection approaches, not threshold derivation.

### 3. Thresholds in performance antipattern specification/representation (p. 4-9)

- Antipatterns were first defined in natural language [SW03]. The authors turned them into first-order logic rules [CDT12] and added refactoring roles [ACT12] (p. 4).
- They admit the formal rules are **their interpretation** of the text. Other interpretations are possible. Fixing this is future work (p. 4).
- Core claim: "Because we cannot avoid thresholds in antipatterns definition, detection and refactoring activities are heavily affected by the multiplicity and the estimation accuracy of thresholds an antipattern requires." (p. 5)
- Table 1 (p. 5): 12 antipatterns, with a count of design thresholds and performance thresholds for each. Two types: **single-value** (detectable from one mean/max/min value) and **multiple-values** (need the trend over time, so need simulation or monitoring).
- Why binding matters: binding a threshold to a number "is a crucial point of any formalization, because it affects the number of false positives and true negatives that may occur" (p. 5). They give 0.8 as an example of "high utilization".
- Three sources for threshold values: "(i) the system requirements; (ii) the domain experts knowledge; (iii) the evaluation of the system under analysis" (p. 5).
- **Blob** (p. 6): a component that needs a lot from others, sends too many messages, and overloads its device or the network. Rule (Eq. 1): (many client or supplier connections) AND (many messages) AND (high hardware or network utilization). Four thresholds: ThmaxConnects, ThmaxMsgs (design), ThmaxHwUtil, ThmaxNetUtil (performance) (Table 3, p. 7).
- **The threshold rule (heuristic) for Blob** (p. 6): each threshold = "the average ... plus the corresponding variance", taken over all components (connections, messages), all hardware devices (utilization), or all network links, of the system being analysed.
- **CPS, Concurrent Processing Systems** (p. 7): tasks are badly balanced, some nodes are overloaded and others nearly idle. Rule (Eq. 2): node Px has a long queue AND (Px CPU high and Py CPU low, or the same for disks). Five thresholds, all on performance indices (Table 5, p. 8).
- **Heuristic for CPS** (p. 7-8): upper bounds = average + variance; lower bounds = average - variance.
- **TJ, Traffic Jam** (p. 8): one problem makes a backlog, response time changes a lot, and the effect stays after the problem is gone. Rule (Eq. 3): the mean step-to-step change of response time is below ThOpRtVar before time k, the jump at k is above ThOpRtVar, and the mean change after k is below ThOpRtVar again. One threshold.
- Some thresholds are harder: Traffic Jam and The Ramp need "the maximum feasible slope" of response time across time slots. "Such values are not easy to bind." They suggest "adaptive heuristics" that "exploit historical data (obtained by previous performance analysis)" to tune the slope (p. 8-9). No such heuristic is given or tested.

### 4. Detection and refactoring of antipatterns: fixed thresholds (p. 9-17)

**4.1 The ECS model (p. 9-13)**

- ECS is a web system for books and movies. Services: Login, MakePurchase, BrowseCatalog (Fig. 2, p. 9).
- Workload: closed, 150 users, 15 s think time for MakePurchase; open, 5,000 requests/second for BrowseCatalog (p. 9).
- Three views: static (components, Fig. 3 p. 10), dynamic (sequence diagrams, Fig. 4 p. 11 and Fig. 5 p. 12), deployment (Fig. 6 p. 12). All nodes have one CPU and one disk with the same characteristics (p. 10).
- Requirements: mean response time of MakePurchase at most 1.83 s; BrowseCatalog at most 5 s (p. 13).
- Service demands are in Tables 8 and 9 (p. 13).
- Solving: queueing network, Mean Value Analysis for single-value antipatterns, simulation for multiple-values ones, both in JMT (p. 13).
- Table 10 (p. 14): starting results. MakePurchase 17.16 s total, minus 15 s think time = 2.16 s. This breaks the 1.83 s requirement. BrowseCatalog is given as 14.37 - 5 = 9.37 s against a 5 s requirement.
- Node utilizations: MoviesControlNode 91.77%, BooksControlNode 87.4%, DatabaseNode 78.66%, MoviesDispatcherNode 54.19%, WebServerNode 13.11%, BooksDispatcherNode 6.99% (Table 10, p. 14). Queue lengths: MoviesControlNode 8.16, BooksControlNode 5.88.

**B. Detection and refactoring with fixed thresholds (p. 14-17)**

- Four refactoring actions: `redeploy` (move a component to another node), `split` (spread a component's connections over new components), `mirror` (make copies and share the load), `replace` (swap in a component with a smaller resource demand, scale factor in ]0,1[) (p. 14).
- Refactorings can be blocked by other requirements (legacy components, security) (p. 14).
- **Blob**, thresholds ThmaxConnects = 5 and ThmaxHwUtil = 90% (Table 11, p. 15). One Blob found: MoviesController. BooksController has enough connections, but its node is at 87.4%, below 90%, so it is not flagged (p. 15). Redeploying MoviesController gives 1.98 s. Still above 1.83 s (p. 15).
- **CPS**, thresholds ThmaxQL = 8, ThmaxCpuUtil = 90%, ThminCpuUtil = 50% (Table 12, p. 15). Two CPS found: (MoviesControlNode, BooksDispatcherNode) and (MoviesControlNode, WebServerNode). Redeploying the critical component gives 1.66 s and 1.67 s. Both meet 1.83 s (p. 15-16).
- **TJ**, threshold ThOpRtVar = 0.25 (Table 13, p. 16). One TJ found on BrowseCatalog. Response time is averaged over 50 s intervals; the first 150 s are dropped "because the initial simulation values may be misleading" (p. 16). Example jump: 9.14 s at 900 to 9.46 s at 950, a gap of 0.32 s, above 0.25 (p. 16).
- TJ fix: `replace` the critical component on every node with factor 0.25. After that the largest step is 0.12 s (interval [450,500]) and mean response time is 2.34 s. Requirement of 5 s is met (p. 16-17).

### 5. Detection and refactoring of antipatterns: sensitivity analysis vs. thresholds (p. 18-25)

**5.1 Precision and recall (p. 18-19)**

- Normal definitions first: precision = TP/(TP+FP), recall = TP/(TP+FN) (p. 18).
- Their point: in performance work, removing an antipattern does not always help, because the fix can cause a new problem elsewhere. This only shows after re-solving the model (p. 18).
- So they redefine both metrics:
  - **Recall** = detected antipatterns / "existing" antipatterns, where "existing" = "the number of all performance antipatterns that can be detected while varying the antipattern thresholds within predefined ranges" (p. 18). Formula given: (TP+FP)/(TP+FP+TN+FN) (p. 19).
  - **Precision** = detected antipatterns whose removal actually improves performance / detected antipatterns = TP/(TP+FP) (p. 18-19).
- TP = detected and the fix helps. FP = detected and the fix does not help. TN = not detected and the fix would not help. FN = not detected and the fix would help (p. 18-19).
- What this means: their "recall" is **not** the usual recall. It is the share of all candidates (true or false) that the current bars flag. It can only go up when bars get looser. Their "precision" measures usefulness of a fix, with "helps" defined as meeting the 1.83 s requirement.

**5.2 Applied to ECS (p. 19-25)**

- Traffic Jam is left out: ECS has only one TJ occurrence, "thus precision and recall would be trivial" (p. 19).
- **Blob** (p. 19-21): ThmaxConnects moved in [4, 6] from 5; ThmaxHwUtil moved in [85%, 95%] from 90%. Four Blob candidates appear in total. Results in Tables 14 and 15 (see next section).
- Raising either threshold by one step gives zero detections: "These thresholds represent upper bounds and it is useless to explore further variations in this direction" (p. 19).
- For each Blob they try `redeploy` and `split`. A detection counts as a true positive if **at least one** refactoring reaches 1.83 s or lower (p. 20-21).
- A split is guaranteed to remove the Blob (connection count goes below the bar). A redeploy is not guaranteed: utilization must be re-checked by solving the new model (p. 21).
- **CPS** (p. 22-23): ThmaxQL in [5, 9] from 8; ThmaxCpuUtil in [85%, 95%] from 90%; ThminCpuUtil in [5%, 55%] from 50%. Five CPS candidates in total. Results in Tables 16 and 17.
- **Aggregated** (p. 24-25): ThmaxCpuUtil and ThmaxHwUtil are merged into one threshold because they have the same meaning and range. 13 variations, 9 candidates. Results in Tables 18 and 19.
- Repeated observation: "the best precision is achieved by the variation with the lowest recall" (p. 23; same for Blob on p. 21 and aggregated on p. 25).

### 6. Discussion (p. 25-26)

- **Design thresholds vs. performance thresholds.** If a refactoring targets a design threshold (for example number of connections), "we can ensure that its application leads to the removal of the antipattern occurrence". If it targets a performance threshold, "we cannot ensure" this, and "A further performance analysis step for the refactored model is needed" (p. 25-26). Example: redeploy made MakePurchase worse (4.47 s); split made it better (1.66 s) (p. 26).
- Antipatterns with only performance thresholds are harder to refactor (p. 26).
- The value of a design threshold also changes the refactoring itself. ThmaxConnects decides how many pieces `split` creates (p. 26).
- **Recall vs. precision.** Highest precision came with the lowest recall in all three experiments. Looser bars add detections that do not help (p. 26).
- **Limits on refactoring.** Legacy components or budget can block the helpful fix (p. 26).
- There is **no threats-to-validity section**.

### 7. Conclusion (p. 26-27)

- They "defined the recall and precision of detection rules and refactoring actions respectively" and applied them to one e-commerce case (p. 26).
- Future work: more antipatterns; more complex examples; use "domain-specific and system-specific characteristics ... because they may have an impact on threshold values" (p. 26-27).
- Future work: "confidence values that may be associated to antipattern occurrences to quantify the probability that numerical threshold values support the actual antipattern presence" (p. 27).
- Future work: "some fuzziness can be introduced for the evaluation of the threshold values" to make rules more flexible (p. 27).

### Acknowledgements and bibliography (p. 27-30)

- Funding: EOARD award FA8655-11-1-3055 and ERC starting grant VISION (ERC-240555) (p. 27).
- 34 references. The threshold heuristics come from [CDT12] (Cortellessa, Di Marco, Trubiani, Software and Systems Modeling, 2012, DOI 10.1007/s10270-012-0246-z, p. 27). That paper is the real source of the "mean plus variance" rule. Worth checking if we cite the rule.
- No appendices.

## Tables and figures explained

All of these were looked at as rendered page images, except where noted.

- **Figure 1 (p. 2).** Process diagram. The grey box "Thresholds Binding" sits before detection. It takes parametrized rules plus the software model and performance indices and gives executable rules. Meaning for us: the authors treat threshold setting as its own explicit step, which is what our per-site calibration script is.
- **Table 1 (p. 5).** Number of thresholds per antipattern. Blob 2 design + 2 performance; CPS 0 + 5; Traffic Jam 0 + 1; The Ramp 0 + 2; More is Less 0 + 0. Meaning: almost every rule has at least one bar, and a rule can have up to 5. The more bars, the more ways the result can move.
- **Tables 2-7 (p. 6-9).** Function and threshold definitions for the three antipatterns. Table 5 lists "ThmaxDiskUtil" twice; the second should be ThminDiskUtil (typo, p. 8).
- **Figures 2-6 (p. 9-12).** UML diagrams of ECS (use case, components, two sequence diagrams, deployment). They carry no results. Seen as images.
- **Tables 8-9 (p. 13).** Service demands in seconds per node. Input data only. Read from the text copy.
- **Table 10 (p. 14).** Starting utilization and queue length. The important reading: the two "hot" nodes sit very close to the chosen bars. MoviesControlNode is at 91.77% with a bar of 90% and queue 8.16 with a bar of 8. BooksControlNode is at 87.4% and queue 5.88. So one node is just above and the other just below. This is why a 5-point move flips results. (The closeness is my reading of Table 10 against Tables 11-12; the authors do not point it out.)
- **Figure 7a (p. 17).** Step plot of BrowseCatalog mean response time per 50 s bin, 150 s to 1800 s, y-axis 8 to 10 s. The line moves between about 8.4 s and 9.7 s, with visible jumps at 200, 350, 600 and 950. Meaning: with a 0.25 s bar, four jumps count as Traffic Jam. The series is one simulation run and it wanders over a range of about 1.3 s, so the "stable before and after" part of the rule is not obvious to the eye.
- **Figure 7b (p. 17).** Same plot after the `replace` fix, y-axis 1.8 to 3 s. The line stays between about 2.25 s and 2.6 s. Largest step 0.12 s, mean 2.34 s (p. 17). Meaning: response time fell by about a factor of 4 and no step passes 0.25 s. But the fix is simply "cut every critical component's demand to 25%", so the gain is not surprising.
- **Table 14 (p. 19). Blob thresholds vs. detection.**
  - #1 connects 5 to 6: none, recall 0/4.
  - #2 util 90% to 95%: none, 0/4.
  - #3 connects 5 to 4: {MoviesController, MoviesCatalog}, 2/4.
  - #4 util 90% to 85%: {MoviesController, BooksController}, 2/4.
  - #5 both: all four, 4/4.
  - Meaning: one step of 1 connection or 5 utilization points moves the result from 0 to 2 to 4 detections. The baseline (5, 90%) finds 1 (p. 15) and is not a row in the table.
- **Table 15 (p. 20). Blob refactoring vs. precision.** MakePurchase response time after each fix (requirement 1.83 s; start 2.16 s):
  - MoviesController: redeploy 1.98, split 1.83. MoviesCatalog: redeploy 4.47, split 1.66. BooksController: redeploy 1.84, split 1.91. BooksCatalog: redeploy 1.86, split 1.85.
  - Precision: #3 = 2/2, #4 = 1/2, #5 = 2/4.
  - Meaning: every fix except one (4.47 s) improves on the 2.16 s start. "Not beneficial" only means "did not reach 1.83 s". The pass/fail gaps are tiny: 1.83 passes, 1.84 and 1.85 fail. So the precision numbers rest on a 0.01 to 0.02 s difference in a model output. MoviesController's split passes with exactly 1.83.
- **Table 16 (p. 22). CPS thresholds vs. detection.**
  - #1 QL 8 to 9: none, 0/5. #2 max util 90% to 95%: none, 0/5. #3 min util 50% to 5%: none, 0/5.
  - #4 min util 50% to 55%: 3 CPS, 3/5.
  - #5 QL 8 to 5 and max util 90% to 85%: 4 CPS, 4/5.
  - #6 all three: 5 CPS, 5/5.
  - Meaning: same picture. Baseline (8, 90%, 50%) finds 2 (p. 15). Any tighter step finds 0.
- **Table 17 (p. 23). CPS refactoring vs. precision.** (MCN,BDN): mirror 1.66, redeploy 1.61. (MCN,WSN): 1.67, 1.64. (MCN,MDN): mirror 1.82, redeploy 2.96. (BCN,BDN): 1.86, 1.84. (BCN,WSN): 1.87, 1.85. Precision: #4 = 3/3, #5 = 2/4, #6 = 3/5. Meaning: the three pairs with MoviesControlNode help; the two with BooksControlNode miss by 0.01 to 0.04 s.
- **Table 18 (p. 24). Aggregated detection, 13 variations.** Recall goes 0/9 (rows 1-4), 2/9, 2/9, 3/9, 4/9, 5/9, 6/9, 7/9, 8/9, 9/9. Meaning: recall rises step by step as more bars are loosened. It is a count of what was flagged, nothing more.
- **Table 19 (p. 25). Aggregated precision.** #5 2/2, #6 1/2, #7 3/3, #8 2/4, #9 5/5, #10 3/6, #11 4/7, #12 4/8, #13 5/9. Meaning: variation #9 (connects 4, min util 55%, other bars unchanged) flags exactly the five useful ones. Loosening ThmaxHwUtil to 85% or ThmaxQL to 5 adds only detections that miss the requirement. So in this model the BooksControlNode findings are the false alarms and the MoviesControlNode ones are the real ones.

## Key findings to cite (with page numbers)

- Thresholds cannot be avoided in antipattern rules, and detection and refactoring are "heavily affected" by how many there are and how well they are estimated (p. 5).
- 11 of the 12 listed antipatterns need at least one threshold; CPS needs 5 (Table 1, p. 5).
- Threshold values can come from requirements, expert knowledge, or evaluation of the system itself (p. 5).
- Their heuristic sets a bar at the mean plus the variance (upper bars) or mean minus variance (lower bars) of the quantity over the system's own elements (p. 6-8).
- Moving ThmaxConnects from 5 to 4, or ThmaxHwUtil from 90% to 85%, changes Blob detections from 1 to 2; both together give 4; moving either one step up gives 0 (p. 15, Table 14 p. 19).
- Across all three experiments the best precision came with the lowest non-zero recall: Blob 2/2 at recall 2/4; CPS 3/3 at 3/5; aggregated 5/5 at 5/9. Full recall (9/9) gave precision 5/9 (Tables 14-19, p. 19-25; stated p. 26).
- A fix that targets a design threshold is guaranteed to remove the antipattern; a fix that targets a performance threshold is not, and the model must be re-analysed (p. 25-26).
- A fix can make things worse: redeploying MoviesCatalog raised MakePurchase from 2.16 s to 4.47 s (p. 14, p. 20).
- Trend thresholds (slope of response time) "are not easy to bind"; historical data is suggested but not used (p. 8-9).

## Quotable sentences

> "A specific characteristic of performance antipatterns is that they contain numerical parameters that may represent thresholds referring to either performance indices (e.g., a device utilization) or design features (e.g., number of interface operations of a software component)." (p. 1)

> "Because we cannot avoid thresholds in antipatterns definition, detection and refactoring activities are heavily affected by the multiplicity and the estimation accuracy of thresholds an antipattern requires." (p. 5)

> "The binding of thresholds to concrete numerical values (e.g., 0.8 may denote high utilization for a hardware resource) is a crucial point of any formalization, because it affects the number of false positives and true negatives that may occur." (p. 5)

> "Different sources of information can be used to support the binding of thresholds, such as: (i) the system requirements; (ii) the domain experts knowledge; (iii) the evaluation of the system under analysis." (p. 5)

> "The binding of some thresholds is intrinsically more difficult than others." (p. 8)

> "In our experimentation, we found that the highest precision is achieved with thresholds values leading to the lowest recall" (p. 26)

> "We also intend to introduce confidence values that may be associated to antipattern occurrences to quantify the probability that numerical threshold values support the actual antipattern presence." (p. 27)

(Quotes are copied from the text copy; the PDF uses ligatures such as "fi", written here as plain letters.)

## Methodology weaknesses and things glossed over

- **One toy model.** One hand-built system, 9 candidate occurrences. No real system, no measurements. Nothing here can be generalised, and the authors only say "more complex examples shall be considered" (p. 26).
- **"Recall" has no ground truth.** The set of "existing" antipatterns is defined as everything the detector flags somewhere in the tested range (p. 18). So recall is circular: widen the range and the denominator changes. The formula (TP+FP)/(TP+FP+TN+FN) is a detection rate, not recall (p. 19).
- **"Precision" depends on another hand-picked bar.** A detection is "true" if a fix reaches 1.83 s. Where 1.83 comes from is not explained ("We assume that performance requirements have been defined", p. 13). Results turn on gaps of 0.01-0.02 s (1.83 passes; 1.84, 1.85 fail; Tables 15, 17). With a requirement of 1.85 s most precision values would change. No sensitivity to this bar is shown.
- **The heuristic is described but not shown in use.** Section 3 gives "mean plus variance" (p. 6-8). Section 4 then just states values (5, 90%, 8, 90%, 50%, 0.25) in Tables 11-13 with no calculation. The paper does not show that these values come from the heuristic. To verify against [CDT12].
- **Mean plus variance is not unit-safe.** Variance has squared units. For utilization as a fraction the variance is tiny; as a percentage it is large. The rule gives different bars for the same data in different units. The authors do not discuss this. (My observation.)
- **Bars come from the system being judged.** The mean and variance are taken over all components of the same system, including the faulty ones (p. 6). There is no healthy reference. A system where everything is overloaded would get a high bar and look clean.
- **Not all thresholds are bound.** Tables 11 and 12 say "some thresholds". ThmaxMsgs, ThmaxNetUtil and the two disk thresholds get no value, so parts of Eq. 1 and Eq. 2 are never tested (p. 15).
- **Tiny, hand-chosen variation ranges and combinations.** Steps are plus/minus 1 connection and plus/minus 5 points (one bar goes to 5%). Why these ranges is not explained. Only some combinations are shown ("the most significative ways", p. 20, 23). Not a full grid, and the baseline row is missing from every table.
- **Baseline detections sit on the bar.** Node values 91.77% and 87.4% bracket the 90% bar; queue 8.16 sits just above 8 (Table 10). This makes the example very sensitive by construction. The authors do not report the distance between measured values and bars. (My reading of Table 10.)
- **Table 18 looks inconsistent with Section 4.** At baseline values the paper detects 1 Blob and 2 CPS (p. 15). But Table 18 row 7 (Blob bars unchanged) lists no Blobs, and rows 5, 6, 8 (CPS bars unchanged or looser) list no CPS (p. 24). It seems each row lists only the antipattern whose own bar was moved. If so, recall values in rows 5-8 are undercounted. To verify; my check, not stated in the paper.
- **Table 19 row 12 seems shifted.** It shows values under (MCN,MDN) and (BCN,BDN) and a dash under (BCN,WSN), while Table 18 row 12 detects (BCN,BDN) and (BCN,WSN) but not (MCN,MDN) (p. 24-25). The precision 4/8 still fits.
- **Text slips.** p. 21 says "Variation #4 detects all the four Blob occurrences" (it is #5). p. 26 says "in Tables 16 and 17 ... variation #9 ... variation #13" (these are in Tables 18 and 19). p. 23 describes variation #6 without the ThmaxQL change that Table 16 shows.
- **BrowseCatalog numbers are odd.** The service has an open workload of 5,000 requests/s, yet Table 10 gives it QL 150, the requirement is stated "under a workload of 150 customers", and 5 s is subtracted from 14.37 s with no reason given (p. 13-14).
- **Traffic Jam is not in the sensitivity study** (p. 19). The one time-series rule, the closest to trace analysis, gets no threshold variation. Its hidden parameters (50 s bin, 150 s warm-up, p. 16) are not varied either.
- **One simulation run, no confidence intervals, no seeds reported** for Fig. 7.
- **No threats-to-validity section.**
- **Precision counts "at least one fix works"** (p. 21). It mixes the quality of detection with the quality of the chosen fixes.

## Open questions the paper leaves

- How should a performance threshold be set from data, with a stated error rate? — Yes, this is what our fixed-rule calibration from healthy runs answers.
- How far is each measured value from its bar, and does detection survive a move of the bar? — Yes: our tools print the measured value, so we report margins and x0.5 / x2 results.
- Do thresholds set on one system work on another ("domain-specific and system-specific characteristics ... may have an impact on threshold values", p. 26-27)? — Yes: leave-one-environment-out.
- Can a detection carry a confidence value instead of yes/no (p. 27)? — Partly: margin and AUROC are our version of this.
- How to bind trend thresholds (slope, variability over time), which "are not easy to bind" (p. 8)? — Partly: many of our bars are on time-series features from kernel traces; healthy-run quantiles are one answer.
- What is a true positive when there is no independent ground truth? — Yes: our runs have injected faults with recorded ground truth.
- Do bars set on the system itself (mean plus variance) hide system-wide problems? — We can show this with a run where all services are degraded.

## How we can use it

- **Related-work sentence (draft):** Rule-based performance diagnosis has long relied on numeric thresholds whose values are set from requirements, expert knowledge, or the system under analysis (Arcelli et al., 2013). On a single e-commerce model, Arcelli et al. (2013) showed that moving a utilization bar by five points or a connection bar by one changed the detected set from zero to all candidates, and that the setting with full detection had the lowest precision. They did not give a rule for setting the bars from reference data, and their evaluation had no independent ground truth.
- **Method to borrow:** (1) The split of thresholds into classes by what they measure (design feature vs. performance index), with the result that the classes behave differently (p. 25-26). (2) The table layout "variation # | From | To | detected set | score" (Tables 14, 16, 18) for our x0.5 / x2 sensitivity table. (3) "Thresholds binding" as a named, separate pipeline step (Fig. 1, p. 2).
- **Compare with our results:** No comparable numbers (design-time model, one system). We can only compare designs: they vary bars by small hand-chosen steps on 9 candidates; we vary by fixed factors on about 100 tools over labelled runs.
- **Weakness or reviewer comment of ours it helps fix:** The expected reviewer question "why these threshold values, and are they hand-fitted?". This paper is evidence that the question is fair and that prior work left it open. {PLAN.md ids: to fill in by the main agent.}

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- The paper works on design models, not traces. There is no kernel tracing, no logs, no agents.
- Real links:
  - Our blueprint tools are the same kind of object as its rules: a conjunction of "measured value compared with a bar" clauses. Its CPS rule (queue length high AND one node busy AND another idle) is close in shape to our scheduling and saturation blueprints.
  - Its Traffic Jam rule is a time-series rule with a bar on step-to-step change, plus hidden constants (50 s bin, 150 s warm-up, p. 16). Our tools have the same kind of hidden constants (window sizes), which our constant classification must list.
  - Its point that multiple-values antipatterns need "simulation or monitoring" (p. 5) is where runtime traces come in.
  - Its future-work wish for a confidence value per detection (p. 27) matches tools that return the measured value and margin to the agent, not only a verdict.

## To verify

- DOI and exact publication year (PDF says Volume 59 (2013); our file name says 2014).
- Whether the "mean plus variance" heuristic in [CDT12] really says variance and not standard deviation.
- Whether the fixed values in Tables 11-13 were computed by the heuristic (the paper does not show it).
- The Table 18 rows 5-8 and Table 19 row 12 inconsistencies noted above (my own cross-check).
- PLAN.md ids for the "How we can use it" section.

## For our threshold method

**Which of (a)-(f) it supports or contradicts**

- **(a) Classify constants: supports, with a different split.** The paper splits thresholds into **design** and **performance** thresholds (Table 1, p. 5) and shows they behave differently: a design threshold gives a guaranteed outcome, a performance threshold does not (p. 25-26). This backs the idea that constants are not all the same kind. Their split is by what is measured; ours is by how the value is justified. Their design thresholds (a count of connections) are nearest to our minimum-evidence floors; their performance thresholds (utilization, queue length, response-time change) are our calibrated bars. They have nothing like our mechanism constants. Also note the hidden constants they do not count as thresholds: 50 s bin and 150 s warm-up (p. 16). Our classification should catch those.
- **(b) Fixed rule from healthy data: partly supports, partly a warning.** Supports: the bar should come from a rule, not from taste; they give one (mean plus/minus variance, p. 6-8) and name "evaluation of the system under analysis" as a valid source (p. 5). They also suggest "historical data" for the hard trend thresholds (p. 9). Warning: their rule uses the **same system that is being judged**, with no healthy reference, and uses variance, which changes with units. Our healthy-data high quantile avoids both problems. We should say this difference clearly.
- **(c) Tools output the measured value; report margins and AUROC: supports by showing the gap.** The paper reports only the yes/no set per threshold setting. Reading Table 10 shows the values sit within about 2-3 points of the bars (91.77% and 87.4% around 90%; 8.16 around 8; p. 14), which explains everything in Tables 14-18, but the paper never reports this distance. Its future work asks for "confidence values" per occurrence (p. 27). Margins and AUROC are that.
- **(d) Sensitivity analysis: supports directly.** This is the paper's main content (Section 5, p. 18-25). It shows detection is not stable under small moves. Difference: their steps are small and hand-chosen (plus/minus 1, plus/minus 5 points), in one direction mostly, on selected combinations. Our x0.5 and x2 on every calibrated bar is wider and fixed in advance. Their result also warns us: a bar that sits next to the data will flip under x0.5 / x2, so we must report how many verdicts flip, not only the final scores.
- **(e) Leave-one-environment-out: no evidence, only a call for it.** One system only. The conclusion says system-specific and domain-specific characteristics "may have an impact on threshold values" (p. 26-27). That is a reason for (e), not a test of it.
- **(f) Deterministic per-site calibration script: supports in concept.** Figure 1 makes "Thresholds Binding" an explicit step that turns parametrized rules into executable ones using the system's own indices (p. 2-3). That is a per-site calibration step. The paper does not automate it or make it reproducible.
- **Contradicts:** nothing directly. One tension: the paper accepts per-system bars computed from the analysed system as normal practice (p. 5-6). A reviewer who knows this line of work may ask why we need healthy data at all. Our answer is the "system judged by itself" weakness above.

**Exactly how it sets or evaluates thresholds**

- **The rule:** upper bar = mean + variance of the quantity over all elements of the system; lower bar = mean - variance (p. 6-8). Examples: ThmaxConnects from connections per component; ThmaxHwUtil from utilization per hardware device; ThmaxQL from queue length per device.
- **Data needed:** the model of the one system under analysis and its solved performance indices. No healthy runs, no labelled faults, no other systems.
- **Sample size:** the number of components or devices in the model. In ECS that is about 9 components and 7 nodes (Figs. 3 and 6, p. 10, 12; Table 10, p. 14). Never stated as a requirement.
- **Guarantees:** none. No false-alarm rate, no distribution assumption, no confidence interval. The only guarantee in the paper is about refactoring: a split always brings the connection count under the bar (p. 21, 25).
- **Assumptions left unstated:** that the mean and variance over a handful of elements are meaningful; that most elements are healthy; that units do not matter.
- **How it evaluates:** vary 2-4 bars inside "predefined ranges", list the detected set, compute their recall (flagged / all ever flagged in the range) and their precision (flagged whose fix reaches the requirement / flagged) (p. 18-19).
- **In the experiment itself** the baseline values are simply stated (Tables 11-13, p. 15-16), so in practice the bars look hand-set.

**Evaluation design we could copy**

- The variation table: one row per variation, with From and To for each bar, the detected set, and the score (Tables 14, 16, 18). Good format for our x0.5 / x2 table per blueprint.
- Varying bars one at a time first, then together (Table 14 rows 3, 4, 5). This shows which bar actually drives the verdict.
- Aggregating bars that mean the same thing across rules and varying them together (ThmaxCpuUtil merged with ThmaxHwUtil, p. 24). We have bars shared by several blueprints; a shared-bar sensitivity run is worth adding.
- Judging a detection by whether acting on it helps (their precision). For us: whether the blueprint's stated cause matches the injected fault. We already have this from ground truth, so we do not need their circular recall.
- Do not copy: recall defined against the union of detections; a pass line with 0.01 s margins.

**Criticism in it that applies to us**

- "We cannot avoid thresholds" and results are "heavily affected" by how many there are and how well they are estimated (p. 5). We have about 100 tools with several bars each. The multiplicity point applies in full.
- Looser bars raise detections but add ones that are not useful; the best precision came at the lowest recall (p. 26). If our quantile is set to catch every fault run, expect more false alarms on other environments. We should report both sides per bar.
- Performance-index bars give no guarantee and must be re-checked after any change (p. 25-26). Our calibrated bars are of this kind, so a bar set on one site needs re-calibration on another. This supports (f) and limits any claim that fixed bars transfer.
- Trend and slope bars "are not easy to bind" (p. 8). Many kernel-trace features are rates and changes over windows. These will be our weakest bars and should be flagged as such.
- The formal rule is one interpretation of an informal description (p. 4). Same for our blueprints: the decision tool is our reading of the mechanism. A bar can be well calibrated for a rule that is itself wrong.
- Their weakness that also threatens us: a ground truth built from the detector's own output. We must keep our fault labels fully separate from tool output when computing AUROC.

**Sentences we could cite**

- "Because we cannot avoid thresholds in antipatterns definition, detection and refactoring activities are heavily affected by the multiplicity and the estimation accuracy of thresholds an antipattern requires." (p. 5)
- "The binding of thresholds to concrete numerical values ... is a crucial point of any formalization, because it affects the number of false positives and true negatives that may occur." (p. 5)

## Terms

- Performance antipattern: a known bad design practice that causes poor performance and has a known fix.
- Threshold binding: the step where the symbolic thresholds in a detection rule get concrete numbers.
- Design threshold: a bar on a structural property of the software, such as the number of connections of a component.
- Performance threshold: a bar on a measured or predicted performance value, such as utilization or queue length.
- Single-value antipattern: an antipattern that can be detected from one summary value (mean, max or min) of a performance index.
- Multiple-values antipattern: an antipattern that needs the trend of a performance index over time to be detected.
- Blob: a component that does or knows too much, talks to many others, and overloads its node or the network.
- Concurrent Processing Systems (CPS): an antipattern where work is badly balanced, so some nodes are overloaded while others are almost idle.
- Traffic Jam: an antipattern where one problem creates a backlog and response time stays unstable long after the problem is gone.
- Refactoring action: a change to the design that keeps the function the same but aims to improve quality (here: redeploy, split, mirror, replace).
- Queueing network: a performance model that describes a system as service stations with waiting lines.
- Mean Value Analysis: an exact method to compute average response time, utilization and queue length of a closed queueing network.
- MARTE: a UML profile for adding timing and performance annotations to models.
- Closed / open workload: closed means a fixed number of users who wait between requests; open means requests arrive at a given rate from outside.
- Think time: the time a user waits between getting a reply and sending the next request.
- Utilization: the fraction of time a device is busy.
- Precision (as used here): the share of detected antipatterns whose removal brought the response time within the requirement.
- Recall (as used here): the share of all antipatterns found anywhere in the tested threshold ranges that the current thresholds detect; this is not the standard recall.
