# Statistics

!!! info "Curriculum status"
    STA-01–06 are source-reviewed pilot teaching specifications with independently checked artificial numerical examples. Release-ready settings, worksheets, notebooks and answer keys still require empirical and instructor validation.

[Return to the module catalogue](index.md)


**Family source cluster:** \[O1 Statistics/Model Fitting; R4; R5; O6\]

## STA-01 — Distributions, variability and experimental units { #sta-01 }

| **Teaching intent** | Display variation at the level of trials, recordings and independent experimental units; define the estimand before pooling. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; DAT-01, DAT-02. |
| **Logistics** | 45 min; 1–3 learners per computer; Python/Jupyter; no board needed; constructed fixture below or reviewed recording-derived features. |
| **Mode / stages** | Jupyter statistics; stages 8–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis. |

**Learning outcomes.** Identify the unit of intervention, observational unit and intended population; distinguish technical repetition from replication; calculate distributions and sample SD at different levels; compare trial-weighted and unit-weighted estimands; report valid zeros, missing values and exclusions.

### Teaching sequence (45 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Draw the hierarchy: board → session/recording → trial → samples. Identify the assignment unit and the target of generalisation. |
| 10–20 min | Inspect trial-level features and QC. Plot all eligible observations, grouped by unit, with unit means. |
| 20–35 min | Calculate trial-weighted and unit-weighted means, sample SD and descriptive sums of squares; explain unequal repeat counts. |
| 35–45 min | Compare alternative estimands, report the number of independent units and retain a reproducible feature table. |

Begin with [DAT-01](data-analysis.md#dat-01), [DAT-02](data-analysis.md#dat-02), and the reviewed [Step measurements and response curves](../../data-analysis/step-measurements.md). The GUI Step Summary shows individual eligible points, their mean and sample SD (not SEM or confidence intervals). Its total included and defined counts can differ. The summary groups compatible input levels and protocols but does not establish independence, randomisation or matching of all experimental conditions.

Define a scalar response before aggregating: e.g. count-based firing rate on a verified complete 500 ms CC step at a matched command, threshold, model-time definition and operating point. Use DAT-04/05 for rates/features. A valid silent trial has rate zero, while a trial with insufficient support has an undefined rate. Do not use the silent-sweeps filter to estimate unconditional response. For latency, report the response fraction separately from conditional latency; missing responses are not zero latency. Retain the original recording/sidecar, condition, board ID, session ID, trial ID, observation duration, detector and inclusion reason. Do not infer independence from filenames or CSV rows. Several sessions on one board may share hardware/model properties; repeated sweeps and adjacent time samples are not independent board-level replicates. No biological population is sampled by this exercise.

### Shared constructed statistics fixture (STA-01–03)

The following rates (Hz) are invented scalar outcomes compatible with counts over 500 ms (each rate is an even integer), not acquired Spikeling data. Assume four independently selected units for the arithmetic demonstration, one session per unit, both conditions measured on each unit with matched settings except the planned intervention. Repeats within a unit are technical observations; the numbers of eligible repeats differ. Real independence, allocation and timing must be established by the actual design, not by these labels. All listed trials are eligible; missing attempts are not encoded as zeros. In real analyses maintain the attempted-trial ledger separately.

| Unit | Reference trial rates (Hz) | Comparison trial rates (Hz) |
| --- | --- | --- |
| A | 8, 10, 12 | 14, 16 |
| B | 20, 22 | 24, 26 |
| C | 30, 32 | 30, 34 |
| D | 40, 42, 44, 46 | 40, 42 |

Define the unit-weighted mean as the mean of the per-unit means (target: equally weighted units). The pooled trial mean weights units by their eligible trial counts (target: a trial drawn uniformly from this observed collection). If trial durations differ, distinguish equal-trial weighting from exposure weighting; do not silently substitute either for an equal-unit estimand. A descriptive decomposition of reference-trial variation is $SS_{total}=SS_{within}+SS_{between}$, with $SS_{within}=\sum_i\sum_j(y_{ij}-\bar y_i)^2$ and $SS_{between}=\sum_i n_i(\bar y_i-\bar y_{pooled})^2$. This identity uses trial-count weights; it is not a fitted random-effects variance decomposition or an inference about biological variability.

```python
from statistics import mean, stdev
from math import isclose

reference = {"A": [8, 10, 12], "B": [20, 22],
             "C": [30, 32], "D": [40, 42, 44, 46]}
comparison = {"A": [14, 16], "B": [24, 26],
              "C": [30, 34], "D": [40, 42]}
unit_ids = sorted(reference)
assert set(reference) == set(comparison)
ref_means = {u: mean(reference[u]) for u in unit_ids}
cmp_means = {u: mean(comparison[u]) for u in unit_ids}
pooled = [v for u in unit_ids for v in reference[u]]
pooled_mean = mean(pooled)
unit_mean = mean(ref_means.values())
within = sum((v - ref_means[u])**2 for u in unit_ids
             for v in reference[u])
between = sum(len(reference[u]) * (ref_means[u] - pooled_mean)**2
              for u in unit_ids)
total = sum((v - pooled_mean)**2 for v in pooled)
assert isclose(total, within + between)
assert isclose(pooled_mean, 306/11)
assert isclose(unit_mean, 26.25)
print(len(pooled), len(unit_ids), pooled_mean, unit_mean)
print(stdev(pooled), stdev(ref_means.values()), within, between, total)
```

Expected reference results: 11 trials, four units; pooled mean 27.818 Hz, unit-weighted mean 26.25 Hz; sample SD 14.211 Hz over trials and 14.080 Hz over unit means. Within-unit sum of squares is 32 Hz² and between-unit sum of squares 1987.636 Hz² (total 2019.636 Hz²). These descriptive quantities are not independent variance estimates; unit means retain measurement uncertainty. For real data, sample SD is undefined with fewer than two defined values; state both counts and avoid using SD as an uncertainty interval for the mean. Plot trial dots by unit and overlay unit means with labels; do not draw an unlabelled bar chart alone. With one board, describe within-board variability and do not estimate between-board sampling uncertainty.

**Inputs → outputs.** Preserve a tidy table of trial features, unit/session IDs, conditions and exclusions; supply the plot, two estimands, descriptive statistics and a statement of the population and assignment unit. The constructed fixture is runnable without a board or third-party packages; actual exported data require review before using the same operations.

**Sources / connections / priority.** Sources: \[O1 Statistics/Model Fitting; R4; R5; O6\]. Natural follow-ons: STA-02, STA-03. Development priority: Core module. Boundary: repeated observations on one board do not automatically replicate the board, much less a biological population.

## STA-02 — Confidence intervals and bootstrap uncertainty { #sta-02 }

| **Teaching intent** | Estimate uncertainty at the independent-unit level; preserve dependence and pairing during resampling. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; STA-01. |
| **Logistics** | 60 min; 1–3 learners per computer; Python/Jupyter; STA-01 constructed fixture or eligible matched recording summaries; no board. |
| **Mode / stages** | Jupyter statistics; stages 8–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis. |

**Learning outcomes.** Distinguish variability from sampling uncertainty; choose the resampling unit and estimand; calculate a percentile bootstrap interval and compare with a point estimate; explain the assumptions, small-unit limitations and the effect of invalid observations.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Review experimental units, SD versus uncertainty and the target quantity. |
| 10–25 min | Compute paired unit summaries from STA-01 and enumerate the resamples below. |
| 25–40 min | Plot the bootstrap distribution and percentile endpoints; compare with the observed point estimate. |
| 40–50 min | Discuss alternative resampling designs (independent units, paired units, clustered sessions) and what goes wrong when trials are treated as independent. |
| 50–60 min | Report a labelled estimate, interval, unit count, assumptions and unresolved uncertainty. |

For this teaching fixture the target is the equally weighted mean comparison-minus-reference difference across independent units. Construct a difference for each unit only when both condition summaries are eligible and comparable. Keep the two conditions together when resampling a unit. If the intervention is assigned at board level, bootstrap boards, not sessions or sweeps independently. For a single-board repeated-trial question the target is conditional on that board and its protocol; resampling trials would require defensible independence/exchangeability (or a suitable block design for dependence), and cannot estimate between-board uncertainty. A hierarchical bootstrap is an extension only when the sampling design supports the levels and the estimand is stated. Never add duplicate observations to inflate the number of sampled units.

### Executable exact enumeration of a small empirical bootstrap

Run STA-01 first. For four paired unit differences, enumerate all $4^4=256$ ordered samples of four units with replacement. This gives the entire empirical bootstrap distribution for this statistic, with equal probability on each ordered sample. It is not an exact confidence interval with guaranteed coverage. Use the 2.5th and 97.5th percentiles with linear interpolation on the sorted draws (index $(B-1)p$). With larger samples use a seeded Monte Carlo approximation (e.g. 10,000 draws), report the seed, number of draws, quantile rule and sensitivity to simulation precision.

```python
from itertools import product
from statistics import mean
from math import isclose

paired = [cmp_means[u] - ref_means[u] for u in unit_ids]
assert paired == [5, 4, 1, -2]
assert len(paired) >= 2
boot = sorted(mean(draw) for draw in product(paired, repeat=len(paired)))

def quantile_sorted(values, p):
    if not values or not 0 <= p <= 1:
        raise ValueError("nonempty sorted values and p in [0, 1] required")
    h = (len(values)-1)*p
    j = int(h)
    return values[j] + (h-j)*(values[min(j+1, len(values)-1)]-values[j])

interval = (quantile_sorted(boot, .025), quantile_sorted(boot, .975))
assert len(boot) == 256
assert isclose(mean(boot), mean(paired))
assert interval == (-0.5, 4.5)
print(mean(paired), interval)
```

The point estimate is +2 Hz and the empirical 95% percentile bootstrap interval is [−0.5, +4.5] Hz. Plot the distribution of bootstrap means and the observed estimate; label the interval method, four units and artificial data. The interval includes zero, but is not a formal decision about equivalence or evidence of no effect. Four independent units are too few to establish trustworthy nominal coverage or a precise population estimate; enumeration removes Monte Carlo error, not the limitations of resampling a tiny sample. Constant observed outcomes may produce a degenerate bootstrap distribution even when broader uncertainty remains. Do not interpret a frequentist interval as a 95% posterior probability of the fixed parameter lying in this particular interval.

For an optional real analysis, use a rate summary, threshold estimate (only if an operational threshold is observed rather than censored by the tested range), or conditional latency. Predeclare how incomplete pairs, silent trials, failed threshold estimates and missing outcomes are handled; keep denominators and selection reasons. When only two paired units or a single unit are available, report individual effects and limited descriptive results, not a persuasive inference from a resampled distribution. Calibration, timebase errors, parameter mismatch, detector choices, nonrepresentative units and systematic bias are not automatically included in this interval. See EPH-04 and [CSV format](../../data-analysis/csv-format.md) for recording uncertainty and provenance.

**Inputs → outputs.** Unit summaries, paired differences, resampling-unit declaration, code, interval method and estimate plot. Distinguish the calculated fixture from empirical board comparisons.

**Sources / connections / priority.** Sources: \[O1 Statistics/Model Fitting; R4; R5; O6\]. Natural follow-ons: STA-03, CMP-09. Development priority: Core module. Boundary: sampling uncertainty depends on the design and does not include every measurement or model error.

## STA-03 — Paired comparisons and effect sizes { #sta-03 }

| **Teaching intent** | Estimate the within-unit condition effect while preserving design-defined pairing and reporting variability, uncertainty and direction. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; STA-01, STA-02. |
| **Logistics** | 60 min; 1–3 learners per computer; Python/Jupyter; STA-01 constructed fixture or reviewed paired recordings; no board required. |
| **Mode / stages** | Jupyter statistics; stages 8–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis. |

**Learning outcomes.** Specify the reference and comparison in the experimental design; join conditions using explicit unit IDs; calculate paired differences in original units and their descriptive dispersion; compare paired and unmatched estimates; report uncertainty and distinguish practical importance from a statistical test result.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Describe the intervention, pairing key, order/carryover risks and planned outcome. |
| 10–25 min | Review eligible matched features, build per-unit summaries and plot paired values with connecting lines. |
| 25–40 min | Calculate signed effects, sample SD and the unit-level bootstrap interval from STA-02. |
| 40–50 min | Compare against the incorrectly pooled trial-weighted contrast; optionally investigate a sign-flip test with stated assumptions. |
| 50–60 min | Write an effect-focused conclusion with denominators, limitations, and a predeclared meaningful effect scale. |

Example design: measure the same defined CC firing-rate outcome under a reference and comparison condition, with matched command, preset, duration, detector, other inputs and clock. The assignment/intervention may be noise, synaptic input or a virtual drug condition; check recovery, drift and order effects. A reference then comparison on every board may confound treatment with time. Counterbalance or randomise order where appropriate and retain independent replicate IDs. Pair by verified board/session/block design, not by sorted response rank, file order or nominally equal trial numbers. With several matched sessions per board, choose a predeclared aggregation that respects the higher-level assignment unit. The GUI [comparative experimental analysis](../../data-analysis/comparative-analysis.md) provides condition comparisons, but it does not guarantee independent unit-level inference. Use the review/point exports and source metadata to construct the analysis table.

For this fixture, use the reference and comparison per-unit means from STA-01. Each difference is $d_i=\bar y_{i,comparison}-\bar y_{i,reference}$; the main effect is $\bar d$ in Hz. A unit lacking either eligible condition is an incomplete pair, not a zero-effect pair; report the number and cause and recognise potential missingness bias. Do not create pairs between individual sweeps merely because both conditions have similar sample sizes. The raw effect and interval are primary. Optional standardisation $d_z=\bar d/s_d$ uses the SD of paired differences (undefined when SD is zero or unavailable); it is not the independent-group Cohen's d.

```python
from statistics import mean, stdev
from itertools import product
from math import isclose

assert set(ref_means) == set(cmp_means)
differences = [cmp_means[u] - ref_means[u] for u in unit_ids]
effect = mean(differences)
sd = stdev(differences)
pooled_comparison = [v for u in unit_ids for v in comparison[u]]
pooled_contrast = mean(pooled_comparison) - mean(pooled)
assert isclose(effect, 2.0) and isclose(sd**2, 10.0)
assert isclose(pooled_contrast, 28.25 - 306/11)
print(effect, sd, effect/sd, pooled_contrast)
# Optional illustrative sharp-null sign-flip calculation:
null = [mean([s*d for s, d in zip(signs, differences)])
        for signs in product((-1, 1), repeat=len(differences))]
p_two_sided = sum(abs(v) >= abs(effect) for v in null) / len(null)
assert isclose(p_two_sided, .375)
print(p_two_sided)
```

| Unit | Reference mean (Hz) | Comparison mean (Hz) | Difference (Hz) |
| --- | ---: | ---: | ---: |
| A | 10 | 15 | +5 |
| B | 21 | 25 | +4 |
| C | 31 | 32 | +1 |
| D | 43 | 41 | −2 |

Mean paired effect +2 Hz; sample SD of differences 3.162 Hz; optional $d_z=0.632$; empirical bootstrap interval [−0.5, +4.5] Hz from STA-02. Pooling trials separately yields +0.432 Hz, a different weighting/estimand because repeat counts differ, not an estimate of the equally weighted paired effect. Inspect the negative effect for D rather than discard it. Plot all paired units, differences relative to zero, and the interval. Report the four units and 11 reference/8 comparison eligible trials, not 19 independent paired replicates.

The optional exact sign-flip calculation yields 6 of 16 sign assignments with absolute mean at least as large as observed (two-sided p=0.375). It represents a sharp-null randomisation test only for a design that permits independent within-unit exchange of the two condition labels with equal probability and an appropriate sharp null; alternatively a model-based sign-flip test requires symmetry/exchangeability assumptions. This artificial example demonstrates the arithmetic, not evidence that real condition labels are exchangeable or that a nonrandom order is valid. With four units, inference is coarse. Do not select a test because it gives a favourable p-value. Report the effect in model-system units, relevant magnitude, uncertainty and the limitations of extrapolating beyond these units. A nonsignificant result is not proof of no effect or equivalence.

**Inputs → outputs.** Matched unit-level table, paired plot, signed raw effect, optional standardised effect, interval, test assumptions if used, and a concise conclusion documenting exclusions and ordering. The fixture is independently calculated rather than a validated board dataset.

**Sources / connections / priority.** Sources: \[O1 Statistics/Model Fitting; R4; R5; O6\]. Natural follow-ons: STA-05, MET-03. Development priority: High-priority extension. Boundary: design determines pairing and inference; statistical evidence is not biological importance.

### Proposed pilot checks for STA-01–03

All checks below remain pending for actual recordings and teaching use. The artificial arithmetic example is separately checked.

| ID | Check | Evidence to retain |
| --- | --- | --- |
| STA-P1-01 | Assignment unit, sampling hierarchy and estimand explicitly declared | Design/provenance record and unit IDs |
| STA-P1-02 | Compatible eligible measurements; silence distinguished from missingness; attempted counts retained | Original files, QC log and trial table |
| STA-P1-03 | Trial-weighted and unit-weighted summaries and SD definitions verified | Individual values, summaries and plot |
| STA-P1-04 | Bootstrap respects paired units and documents percentile rule and limitations | Code, resampling distribution and interval |
| STA-P1-05 | Match by design-defined IDs; missing pairs and unequal repeat counts reported | Paired table and inclusion log |
| STA-P1-06 | Effect signs, raw units, interval and any test assumptions reviewed | Effect plot, calculation and interpretation |
| STA-P1-07 | Instructor verifies acquisition-derived exercise and reproducible student outputs independently of the artificial fixture | Source files, versions, teaching pilot record |

## STA-04 — Independent groups and non-parametric comparisons { #sta-04 }

| **Teaching intent** | Compare independent experimental units using a signed effect, uncertainty and design-appropriate inference. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate; STA-01, STA-02. |
| **Logistics** | 60 min; 1–3 learners per computer; Python/Jupyter; constructed fixture or reviewed recording summaries; no board needed. |
| **Mode / stages** | Jupyter statistics; stages 8–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis. |

**Learning outcomes.** Distinguish paired and independent designs; compare group distributions and unit-level means; calculate an independent-group effect and uncertainty; interpret a Welch comparison and a randomisation test under their respective assumptions; recognise small-sample limitations and pseudoreplication.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Define the experimental unit, allocation scheme, endpoint, target population and direction of the effect. |
| 10–25 min | Plot unit-level points and group summaries; inspect spread, outliers, missing units and group imbalance. |
| 25–40 min | Compute the raw mean difference, Welch standard error and exact permutation reference below. |
| 40–50 min | Compare the assumptions and the questions answered by mean-based and rank-based methods. |
| 50–60 min | Report the effect, interval, test assumptions, unit counts and limits of generalisation. |

Use [STA-01](#sta-01) to prepare one eligible scalar summary per independent assignment unit (e.g. mean of complete 500 ms CC trial rates, at a fixed command and detector). Refer to [Step measurements](../../data-analysis/step-measurements.md) for the distinction between included points and defined measurements. Keep raw trials, QC and exclusions; use group labels assigned by the study design. If both conditions are applied to the same board, use STA-03 or a repeated-measures design instead. If sessions are nested within boards and intervention is assigned to boards, sessions cannot substitute for board replicates. Do not select or exclude units according to observed group differences. The GUI's mean and sample SD are descriptive, not an independent-group test.

### Independent artificial group comparison

Eight hypothetical independently assigned units have the following eligible board-level rate summaries (Hz), unrelated to the paired fixture in STA-01. Group R: 10, 20, 30, 40; group C: 20, 30, 40, 50. Assume four units assigned to each group by complete randomisation, with no interference between units, for the exact randomisation illustration only. The comparison-minus-reference mean difference is the primary estimand; all 70 assignments of four of eight labelled units are equally likely under this design. Duplicate numerical values still represent distinct units.

```python
from statistics import mean, variance
from math import sqrt, comb, isclose
from itertools import combinations

r, c = [10, 20, 30, 40], [20, 30, 40, 50]
delta = mean(c) - mean(r)
v_r, v_c = variance(r)/len(r), variance(c)/len(c)
se = sqrt(v_r + v_c)
df = (v_r + v_c)**2 / (v_r**2/(len(r)-1) + v_c**2/(len(c)-1))
# In this fixture only, Welch df = 6; two-sided 95% t critical value.
assert isclose(df, 6)
tcrit = 2.446911851
ci = (delta - tcrit*se, delta + tcrit*se)
assert isclose(delta, 10)
assert isclose(se, 9.128709291752768)
z = r + c
null = [mean(z[i] for i in idx) -
        mean(z[i] for i in range(len(z)) if i not in idx)
        for idx in combinations(range(len(z)), len(c))]
extreme = sum(abs(v) >= abs(delta) - 1e-12 for v in null)
assert len(null) == comb(8, 4) and extreme == 32
print(delta, se, df, ci, extreme/len(null))
```

Expected: +10 Hz, Welch SE 9.129 Hz, df 6, approximate 95% Welch interval [−12.34, +32.34] Hz, exact two-sided randomisation p = 32/70 = 0.4571. The t critical value is specific to this fixture; for other data use an appropriate t distribution and the actual Welch degrees of freedom (e.g. `scipy.stats.t.ppf` in the analysis environment). Do not compute a Welch interval when its variance/df calculation is undefined. Welch inference assumes independent observations within/across groups and an adequate sampling approximation (normal populations for the small-sample t approximation); it does not assume equal population variances. Four units per group give weak grounds for assessing distributional assumptions. The permutation calculation tests a sharp null of no unit-level treatment effect for the specified random allocation, not arbitrary observational group differences or equality of population means alone. Without randomisation, label exchangeability requires separate justification; unequal spread can invalidate an unstudentised permutation test of equal means. Do not choose tests according to the smallest p-value.

As an optional rank-based extension, compare the probability-of-superiority statistic $P(C>R)+0.5P(C=R)$ estimated from all cross-group pairs (including ties); the pairs themselves are not independent replicates. A Mann–Whitney test concerns distributions/ranks under its assumptions, not automatically a test of medians. Report differences in spread and shape, retain all points, and use an appropriate tie-aware procedure. An interval from a unit-resampling bootstrap must resample separately within each group, not randomly exchange labels. The interval and randomisation p-value answer distinct questions; neither a wide interval nor a large p-value establishes equivalence.

**Inputs → outputs.** Unit-level table with group IDs, eligible/attempted counts, raw point plot, signed mean effect, interval and an explicit inference/design note. The artificial example is not evidence about real hardware or biological populations.

**Sources / connections / priority.** Sources: \[O1 Statistics/Model Fitting; R4; R5; O6\]. Natural follow-ons: STA-06. Development priority: Advanced specialised module. Boundary: small numbers of independent units limit inference; repeated sweeps do not increase board-level replication.

## STA-05 — Regression and repeated-measures designs { #sta-05 }

| **Teaching intent** | Separate within-unit input–response relationships from differences between units and inspect model adequacy. |
| --- | --- |
| **Audience / prerequisites** | Master’s; STA-02, NPH-04 or SEN-02. |
| **Logistics** | 60 min; 1–3 learners per computer; Python/Jupyter; constructed fixture or reviewed trial summaries; no board needed. |
| **Mode / stages** | Jupyter statistics; stages 8–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 8 — External computational comparison. |

**Learning outcomes.** Specify outcome, predictor units, model and repeated-unit IDs; calculate pooled and within-unit slopes; interpret a unit-intercept model and heterogeneity; inspect residuals and confounding; choose an uncertainty procedure consistent with the assignment/sampling design.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Define the predictor and outcome, unit IDs and the desired within- or between-unit association. |
| 10–25 min | Plot each unit's observations and the pooled relationship; predict possible confounding. |
| 25–40 min | Compute pooled, individual and unit-centred slopes; inspect residuals by board and input. |
| 40–50 min | Compare unit fixed intercepts, unit-specific slopes and multilevel extensions; discuss uncertainty. |
| 50–60 min | Write a restricted interpretation, including predictor range, order effects and model limitations. |

Start with [NPH-04](neurophysiology.md#nph-04) or [SEN-02](sensory-neuroscience.md#sen-02) and the [Step Summary reference](../../data-analysis/step-measurements.md). Preserve verified input axis, holding level, preset, source, condition, unit, trial order, duration and missingness. A stimulus percentage or uncalibrated optical proxy is not a measured current or irradiance. Match detector and exposure; do not silently pool distinct durations or incompatible protocols. Choose a local range where a linear approximation is defensible; an F–I response need not be linear or monotonic over all inputs. Predictors with no within-unit variation cannot identify a within-unit slope for that unit. An excluded trial is not a zero response.

### Artificial repeated-measures example

Four hypothetical units are observed at three different model-current settings each; the numerical firing-rate summaries are invented, not generated by the Spikeling solver. Unit intercepts differ and the input ranges overlap only partially. A has positive slope 2 Hz/a.u., B 3, C 4, D 5, with intercepts 30, 20, 10 and 0 Hz respectively. This deliberately confounded example illustrates the distinction between within- and between-unit effects.

The pooled regression fits $y=\beta_0+\beta_1 x+\epsilon$ while the common within-unit regression fits $y_{ij}=\alpha_i+\beta_w x_{ij}+\epsilon_{ij}$. In the latter, subtract each unit's mean from both predictor and response; compute $\hat\beta_w=\sum_{ij}(x_{ij}-\bar x_i)(y_{ij}-\bar y_i)/\sum_{ij}(x_{ij}-\bar x_i)^2$. This gives the common slope with a separate intercept for each unit. Its weighting is proportional to within-unit predictor sum of squares; it need not equal the unweighted mean of unit slopes when designs differ.

```python
from statistics import mean
from math import isclose

spec = [("A", [1, 2, 3], 30, 2), ("B", [2, 3, 4], 20, 3),
        ("C", [3, 4, 5], 10, 4), ("D", [4, 5, 6], 0, 5)]
rows = [(u, x, a+b*x) for u, xs, a, b in spec for x in xs]

def slope(pairs):
    xbar = mean(x for x, y in pairs)
    ybar = mean(y for x, y in pairs)
    sxx = sum((x-xbar)**2 for x, y in pairs)
    return None if sxx == 0 else sum((x-xbar)*(y-ybar) for x, y in pairs)/sxx

pooled = slope([(x, y) for u, x, y in rows])
by_unit = {u: [(x, y) for v, x, y in rows if v == u] for u, *_ in spec}
centred = []
for u, pairs in by_unit.items():
    xb, yb = mean(x for x, y in pairs), mean(y for x, y in pairs)
    centred.extend((x-xb, y-yb) for x, y in pairs)
within = slope(centred)
slopes = {u: slope(pairs) for u, pairs in by_unit.items()}
assert isclose(pooled, -17/23)
assert isclose(within, 3.5) and slopes == dict(A=2, B=3, C=4, D=5)
intercepts = {u: mean(y for x, y in pairs) - within*mean(x for x, y in pairs)
              for u, pairs in by_unit.items()}
residuals = [(u, x, y-(intercepts[u]+within*x)) for u, x, y in rows]
assert isclose(sum(e*e for u, x, e in residuals), 10)
print(pooled, within, slopes, residuals)
```

Expected pooled slope −0.7391 Hz/a.u.; common within-unit slope +3.5 Hz/a.u.; slopes +2, +3, +4, +5 Hz/a.u.; residual sum of squares 10 Hz² for the common-slope unit-intercept model. Plot observations with unit-specific labels and lines, then inspect residuals versus predictor and unit. A negative pooled slope is not a negative within-unit current response. The residual structure shows slope heterogeneity, even though the fixture is noiseless. Do not interpret pooled regression significance as evidence of a within-unit relationship. The four units, not twelve rows, determine independent-unit replication for a board-level target.

For an optional extension, estimate a distribution of unit slopes or fit a random-intercept/random-slope model with adequate units and a justified covariance structure. Use cluster-level resampling or a suitable repeated-measures uncertainty model, respecting the design; do not apply ordinary independent-row standard errors to correlated repeats. Four units are too few to establish robust multilevel variance estimates. Unit effects can account for fixed unit differences but not time-varying confounds, carry-over, measurement error or selection. Examine trial order, drift, nonlinear residual patterns and differing variance. If counts rather than rates are modelled, consider a count model with exposure offset and check overdispersion; this is a separate extension. The exercise makes no claim that the GUI fits these models.

**Inputs → outputs.** Trial-level data with predictor, unit and order IDs, pooled and unit-level plots, coefficient table, residual plot, estimand and limitations; no extrapolation beyond the tested input range without justification.

**Sources / connections / priority.** Sources: \[O1 Statistics/Model Fitting; R4; R5; O6\]. Natural follow-ons: STA-06, CMP-04. Development priority: Advanced specialised module. Boundary: model form, dependence and extrapolation limit interpretation.

## STA-06 — Multiplicity, power and statistical versus scientific significance { #sta-06 }

| **Teaching intent** | Plan families of hypotheses and independent-unit sample sizes; distinguish error control, power and meaningful effects. |
| --- | --- |
| **Audience / prerequisites** | Master’s/doctoral methods; STA-02, MET-03. |
| **Logistics** | 60 min; 1–3 learners per computer; Python/Jupyter; artificial p-values and power model or reviewed module outcomes; no board needed. |
| **Mode / stages** | Jupyter methodology; stages 8–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 8 — External computational comparison. |

**Learning outcomes.** Define the primary outcome, hypothesis family, alpha and meaningful effect before analysis; distinguish FWER from FDR; implement Holm and Benjamini–Hochberg adjustments; compute power under a stated model; discuss uncertainty, multiplicity, exploratory work and scientific relevance.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Define a primary endpoint and scientific effect threshold with units, hypothesis family and design. |
| 10–25 min | Calculate independent-null false-positive risk and adjust a constructed p-value vector. |
| 25–40 min | Compare FWER and FDR decisions; discuss dependence and prespecified families. |
| 40–50 min | Calculate power for several independent-unit counts under a simplified model. |
| 50–60 min | Draft a transparent analysis plan and effect/uncertainty-based conclusion. |

Use the reviewed feature definitions from [DAT-05](data-analysis.md#dat-05) and STA-01–05. A family might contain several planned responses (e.g. rate, latency and adaptation) at matched input conditions. Specify which endpoints and contrasts belong to each family and how missing or undefined endpoints are handled. Do not treat all waveform samples as independent tests or define a family after inspecting results. If $m$ independent true-null tests each have rejection probability $\alpha$, the probability of at least one false positive is $1-(1-\alpha)^m$. This expression assumes independence; real model outputs and repeated conditions can be dependent. FWER is the probability of any false rejection; FDR is the expected fraction of false discoveries among rejections, defined as zero when none are rejected. Holm controls FWER under arbitrary dependence with valid marginal p-values. Benjamini–Hochberg (BH) controls FDR under independence or suitable positive dependence; do not assume those conditions hold for every set of neural features. Correction does not remedy invalid original tests.

### Executable multiplicity and power exercise

The p-values are invented and not outputs from an experimental statistical test. The power calculation assumes independent Gaussian paired differences with a known population SD, a two-sided z test at alpha 0.05, and a true mean effect of 0.5 SD. This is a simplified planning illustration, not a recommended board count or a t-test power analysis.

```python
from statistics import NormalDist
from math import sqrt, isclose

p = [0.001, 0.012, 0.020, 0.040, 0.200]
m = len(p)
order = sorted(range(m), key=lambda i: p[i])
holm, bh = [0.0]*m, [0.0]*m
running = 0.0
for rank, i in enumerate(order, 1):
    running = max(running, (m-rank+1)*p[i])
    holm[i] = min(1.0, running)
running = 1.0
for rank in range(m, 0, -1):
    i = order[rank-1]
    running = min(running, m*p[i]/rank)
    bh[i] = min(1.0, running)
assert all(isclose(a,b) for a,b in zip(holm,[.005,.048,.060,.080,.2]))
assert all(isclose(a,b) for a,b in zip(bh,[.005,.030,1/30,.050,.2]))
alpha = .05
print("FWER under 20 independent nulls:", 1-(1-alpha)**20)
print("adjusted p-values:", holm, bh)

normal = NormalDist()
zcrit = normal.inv_cdf(1-alpha/2)
for n in (4, 8, 16, 32):
    shift = .5*sqrt(n)
    power = normal.cdf(-zcrit-shift) + 1-normal.cdf(zcrit-shift)
    print(n, round(power, 4))
```

Expected independent-null family risk for 20 tests: 0.6415. Holm adjusted values: 0.005, 0.048, 0.060, 0.080, 0.200 (two rejections at 0.05). BH adjusted values: 0.005, 0.030, 0.0333, 0.050, 0.200 (four rejections at 0.05 inclusive; compare using adequate precision). These distinct decisions reflect distinct error criteria, not a reason to choose the more permissive method after seeing data. Power for 4, 8, 16 and 32 independent paired units is approximately 0.1701, 0.2930, 0.5160 and 0.8074. The known-SD z model uses the standard error $\sigma/\sqrt n$; when SD is estimated or responses are dependent, use the actual planned test and plausible design-specific variance, sensitivity scenarios and loss assumptions. For a paired design, the relevant SD is that of independent unit differences, not individual trials. No retrospective observed-power calculation is needed to interpret an observed effect and its interval.

Before a practical, state a scientifically meaningful change in model-system units (e.g. a justified change in Hz), the planned contrast and uncertainty, allocation, repeat structure and intended independent-unit count. Report all planned outcomes and deviations, including inconclusive and contrary effects. A small p-value does not establish a meaningful effect, causal inference or biological applicability. An interval including zero is not proof of equivalence; equivalence requires a predeclared margin and appropriate inference. Exploratory analyses and parameter sweeps can generate hypotheses but require independent confirmation. The GUI does not perform the multiplicity or power calculations in this module.

**Inputs → outputs.** Prespecified analysis plan, hypothesis family, adjusted results with assumptions, power/sensitivity calculation and a conclusion anchored to magnitude and uncertainty. All numbers above are mathematical teaching references, not experimental acceptance or biological sampling recommendations.

**Sources / connections / priority.** Sources: \[O1 Statistics/Model Fitting; R4; R5; O6\]. Natural follow-ons: EPI-03, MET-05. Development priority: Advanced specialised module. Boundary: error control cannot rescue poor measurement, dependence violations or undisclosed analytical flexibility.

### Proposed pilot checks for STA-04–06

All checks remain pending for actual recordings and instructor use; the artificial numerical exercises are checked independently.

| ID | Check | Evidence to retain |
| --- | --- | --- |
| STA-P2-01 | Independent versus paired design, allocation and unit IDs verified; no repeated-sweep pseudoreplication | Design record, unit-level table and QC |
| STA-P2-02 | Group effect and interval use a stated estimand and assumptions; exact test matches the assignment design | Point plot, code, interval and test note |
| STA-P2-03 | Regression predictor units and within/between-unit interpretation documented | Input provenance, unit-labelled plots and coefficients |
| STA-P2-04 | Repeated-unit dependence, slope heterogeneity and residual/model limitations assessed | Residual plots and uncertainty rationale |
| STA-P2-05 | Planned family and error criterion specified; Holm/BH checked on known vectors | Analysis plan, raw and adjusted p-values |
| STA-P2-06 | Power assumptions, meaningful effect and independent-unit count stated; no inference from technical repeats alone | Sensitivity table and design rationale |
| STA-P2-07 | Instructor verifies reproducible outputs and interpretation on eligible recording-derived data | Raw inputs, versions, analysis outputs and pilot record |
