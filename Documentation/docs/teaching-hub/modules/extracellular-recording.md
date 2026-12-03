# Extracellular recording

!!! info "Curriculum status"
    EXT-01–05 are source-reviewed pilot teaching specifications with independent numerical references. Release-ready settings, worksheets, notebooks and answer keys still require empirical and instructor validation.

[Return to the module catalogue](index.md)


**Family source cluster:** \[P3; P4; O2; O4; G7\]

## EXT-01 — Intracellular versus extracellular signals { #ext-01 }

| Item | Pilot specification |
| --- | --- |
| Audience / prerequisites | Advanced undergraduate; FND-02, DAT-02 |
| Logistics | 45 min; 1–3 students; emulator or one compatible board; Extracellular Scope and saved-session analysis; optional Python |
| Mode / stages | GUI simulation; stages 6–11 |
| Spikeling relationship | 6 — GUI simulation workflow; 7 — Conceptual analogy; 8 — External computational comparison |

**Question.** How can one model voltage trace give rise to four extracellular waveforms that differ in amplitude and timing without being scaled copies of Vm?

**Learning outcomes.** Distinguish model Vm (mV), native event evidence, waveform launches, contact voltage (synthetic µV), contact crossings and grouped detections. Predict the causal template timing and compare it with the gated derivative proxy. Explain why a physical Spikeling source does not constitute a biological extracellular measurement.

**45-minute allocation (proposed).** 5 min predict and draw the signal stages; 15 min save quiet and active template captures or inspect locally checked sessions; 10 min quantify template features; 10 min compare the gated derivative; 5 min retain evidence and state limitations. Complete installation and station pilots in advance.

**Preparation and acquisition.** Follow Parts A–C of [Extracellular electrophysiology practicals](../../experiments/extracellular-practicals.md) and [Extracellular recording simulation](../../user-guide/extracellular-simulation.md). Prefer the emulator for the first pilot. Start Tonic Spiking in CC; isolate Patch, disable other drives, drugs and neuronal noise. Connect the Scope to the running source. Set Template, spatial fall-off 1.2, independent/shared noise and hum explicitly to zero, reference and bandpass off. Verify actual settings (the live CAR default is not an unreferenced observation). Fix a geometry with measurable main-source contribution at all contacts. Use the same supported board speed throughout.

1. Save a quiet reference at zero Patch and a separate active capture, starting at +8 a.u. and adjusting if necessary to obtain isolated launches. Target at least 1,000 ms of settled model time and ten complete isolated launches per active condition; three separate trials where feasible. Record attempted and eligible counts. Main-source launches are suppressed when the main source is known to be in VC; unused auxiliary native flags alone do not establish inactivity.
2. Save the complete versioned `.spikeling/` directory; stop and finalise before changing waveform mode. Inspect saved broadband, source Vm and `waveform_launch` events. Optional `native_model_spike` evidence is distinct, not guaranteed reset truth. The launch rule is previous Vm < −20 mV and current Vm ≥ −20 mV, subject to a 3 ms refractory interval per source. This differs from the offline electrophysiology upward crossing rule. The nominal 0.1 ms sample grid does not certify complete hardware telemetry.
3. For each launch use a quiet 2 ms pre-launch baseline and all 23 template samples from the launch row. Subtract the contact baseline mean; measure minimum, maximum, absolute peak, peak-to-peak and time to negative extremum. Exclude overlapping templates or other-source contributions, interruptions, invalid samples and inadequate baseline. Report each contact separately with the number of eligible launches; summarize the mean and sample SD where defined. Use common axes for all four contacts but separate Vm units.
4. Repeat with gated dV/dt and matching geometry and source histories. This proxy uses a smoothed voltage derivative (default 0.20 ms smoothing, scale 24 µV/(mV/ms), 1.8 ms gate); inspect a complete event-centred window including the gate and return to baseline. Do not prescribe the same waveform amplitude as Template. If source histories differ, label the comparison unmatched rather than attribute all differences to mode.

**Independent numerical reference.** For nominal 0.1 ms grid, construct the template coordinate $u=-0.6,\ldots,1.6$ ms. It is not an acquisition timestamp: the first template sample is emitted on the launch row, without modifying earlier samples. Normalise the largest absolute value to 120 µV before projection. The negative extremum occurs 0.6 ms after launch and the positive extremum 1.0 ms after launch.

```python
from math import exp, isclose

h = 0.1
u = [i * h for i in range(-6, 17)]
q = [-exp(-x*x/(2*0.18**2))
     + 0.55*exp(-(x-0.32)**2/(2*0.28**2)) for x in u]
w = [120*x/max(map(abs, q)) for x in q]
assert len(w) == 23
assert isclose(min(w), -120)
assert isclose(max(w), 74.538, abs_tol=0.001)
assert w.index(min(w)) == 6 and w.index(max(w)) == 10
print(min(w), max(w), max(w)-min(w))
```

The expected unprojected peak-to-peak amplitude is 194.538 µV. Neither 120 µV nor the template coordinate describes a physical contact calibration or a limit on projected amplitude. For comparison with a particular recording, use the actual geometry and observed launch stream. The calculation does not exercise the production Scope or its acquisition buffers.

**Student output.** A signal-stage diagram, aligned Vm/launch/contact plots, settings, per-contact feature table and comparison of waveform modes. Explain why an apparent contact peak does not mark the source spike time exactly and why the derivative proxy is not a transmembrane-current solution.

**Sources / connections / priority.** Sources: \[P3; P4; O2; O4; G7\]. Natural follow-ons: EXT-02, EXT-04. Development priority: Core module. Boundary: reduced forward simulation; not biological recordings or calibrated electrodes. See [Extracellular analysis](../../data-analysis/extracellular-analysis.md) for the observation stages and launch rule.

## EXT-02 — Electrode geometry and tetrode projection { #ext-02 }

| Item | Pilot specification |
| --- | --- |
| Audience / prerequisites | Advanced undergraduate; EXT-01 |
| Logistics | 60 min; 1–3 students; emulator or one board; geometry editor, saved sessions and Python |
| Mode / stages | GUI simulation; stages 6–11 |
| Spikeling relationship | 6 — GUI simulation workflow; 8 — External computational comparison |

**Question.** How do three-dimensional source-to-contact distances change a tetrode amplitude fingerprint? When would a positive distance gain fail to represent a signed extracellular field?

**Learning outcomes.** Calculate the distance matrix and clipped projection weights; predict and measure a four-contact amplitude vector; distinguish distance effects, mixture effects, reference effects and signed source–sink cancellation.

**60-minute allocation (proposed).** 10 min predict the distance effect; 15 min configure and record matched geometries or inspect checked captures; 15 min measure amplitude vectors and ratios; 15 min calculate the positive-gain and signed-field reference; 5 min document eligibility and limits.

**Protocol.** Reuse the settled, isolated main-source Template configuration of EXT-01 with zero noise/hum and no reference or filter. Follow Parts B–C of [Extracellular practicals](../../experiments/extracellular-practicals.md). Record the actual 3-D coordinates and orientation, rather than only the screen projection. Keep the same source, template, speed and contact identity for the distance sweep. Target 25, 50 and 100 µm (actual distances govern the prediction); if controls cannot reproduce these values, use attainable poses. Save separate sessions, verify the geometry propagated, and acquire at least ten isolated launches per pose and three separate trials where feasible. A standard group compares two distances and a displaced pose; distribute the full matrix across groups only if their settings and provenance agree.

The coordinate-based Scope uses $g_{ik}=\operatorname{clip}_{[0,6]}[a_i(25/\max(d_{ik},5))^{\alpha}]$, with distances in µm, $\alpha=1.2$ and relative gains 1, 0.9, 0.8. For one main source the unreferenced, noise-free peak absolute amplitude is $120g_{ik}$ µV. Moving a contact cannot invert an isolated waveform in this positive-gain model. Avoid clipped and distance-floored values when estimating a distance exponent. Do not substitute the older compatibility-path reference distance of 50 µm.

Next compare a symmetric four-contact arrangement against a lateral displacement. For each launch use the same complete window and baseline-relative absolute peak definition across contacts; preserve the raw vector and optionally divide by its largest positive component. A missing contact invalidates the complete vector; an all-zero vector has undefined normalisation. Inspect distances, launch histories and waveforms before interpreting changes. A second source is optional after the isolated-source pilot passes; simultaneous templates can mix and do not provide automatically labelled units.

**Independent numerical reference.** Use four coplanar contacts at $(\pm12.5,\pm12.5,0)$ µm, in E1–E4 order below. The following fixture does not prescribe the editor's contact numbering. In addition, compare an ideal point source and an equal sink separated by 20 µm in an infinite homogeneous isotropic conductor. Use SI units in the field calculation; this is a conceptual comparison, not the live projection law.

```python
from math import dist, pi, isclose

contacts = [(-12.5,-12.5,0), (12.5,-12.5,0),
            (-12.5,12.5,0), (12.5,12.5,0)]
def gain(d):
    return min(6, (25/max(d,5))**1.2)
def signature(source):
    return [120*gain(dist(source,p)) for p in contacts]
assert isclose(120*gain(50), 52.233, abs_tol=0.001)
assert gain(5) == 6
centred = signature((0,0,25))
displaced = signature((25,0,25))
assert all(isclose(v,94.086,abs_tol=0.001) for v in centred)
assert all(isclose(v,e,abs_tol=0.001) for v,e in
           zip(displaced,[56.590,94.086,56.590,94.086]))
# Equal +1 nA and -1 nA, conductivity 0.3 S/m, positions in µm.
def field_uv(p):
    r_plus = dist(p,(-10,0,0))*1e-6
    r_minus = dist(p,(10,0,0))*1e-6
    return 1e6*1e-9*(1/r_plus-1/r_minus)/(4*pi*0.3)
assert field_uv((0,0,20)) == 0
assert field_uv((-30,0,0)) > 0
assert isclose(field_uv((-30,0,0)), -field_uv((30,0,0)))
print(centred, displaced, field_uv((-30,0,0)))
```

| Distance (µm) | Peak absolute amplitude (µV) |
| ---: | ---: |
| 5 | 720.000 (clipped gain) |
| 25 | 120.000 |
| 50 | 52.233 |
| 100 | 22.736 |

The centred signature is approximately (94.086, 94.086, 94.086, 94.086) µV; displaced it becomes (56.590, 94.086, 56.590, 94.086) µV. The signed point-current example predicts zero on the perpendicular bisector, +6.631 µV at x = −30 µm and −6.631 µV at x = +30 µm. Cancellation and polarity changes arise from signed current contributions, not a negative scalar gain. In the conceptual model the ideal point sources are singular; do not evaluate at their positions.

!!! note "Spatial model development boundary"
    The morphology-derived field-bank reader and source–sink research are described in [Extracellular analysis](../../data-analysis/extracellular-analysis.md#geometry-beyond-positive-scalar-gains). The reviewed live Scope still selects only Template or gated dV/dt. Do not require a spatial bank for this class or claim an approved biological waveform bank is distributed or integrated. Future bank-based exercises must document model and licence provenance, manifest identity and hashes, valid grid support, poses, conductivity and integration acceptance; outside-grid extrapolation is not allowed. The point-current calculation above is independent of that bank.

**Student output.** Geometry and distance tables, predicted/observed vectors and ratios, explicit eligibility counts and a comparison of the positive-gain and signed-field models. Explain why changing orientation matters only through distances in the live model and why a distinct spatial signature does not establish a unique neuron.

**Sources / connections / priority.** Sources: \[P3; P4; O2; O4; G7\]. Natural follow-on: EXT-05. Development priority: High-priority extension. Boundary: clipped pedagogical projection; not calibrated volume conduction.

## EXT-03 — Recording chain: noise, hum, reference and filtering { #ext-03 }

| Item | Pilot specification |
| --- | --- |
| Audience / prerequisites | Master’s; EXT-01, EPH-05, EPH-04 |
| Logistics | 60 min; 1–3 students; emulator or one board; saved-session analysis; optional NumPy/SciPy |
| Mode / stages | GUI simulation + analysis; stages 6–11 |
| Spikeling relationship | 6 — GUI simulation workflow; 5 — Recorded-dataset analysis; 7 — Conceptual analogy |

**Question.** Can a reference or filter improve noise statistics while removing or distorting the neural waveform of interest?

**Learning outcomes.** Identify independent and shared noise and line pickup; derive CAR variance/covariance; compare causal filter effects using identical broadband observations; interpret RMS, PSD and a declared descriptive SNR without treating a processing artefact as neural physiology.

**60-minute allocation (proposed).** 10 min predict independent/shared noise and CAR effects; 15 min acquire or inspect fixed-settings broadband and baseline; 15 min compare reference recipes; 15 min measure filtering, spectral and waveform effects or run the numerical reference; 5 min save the recipes, exclusions and conclusion. Prepare suitable sessions in advance.

**Protocol.** Use Parts D–E of [Extracellular practicals](../../experiments/extracellular-practicals.md) and [Extracellular analysis](../../data-analysis/extracellular-analysis.md#referencing-and-causal-filtering). Save fixed-setting captures of a quiet CC source and isolated launches at fixed geometry. A minimum station covers quiet, mixed noise and one active capture; divide other captures among groups or prepare them beforehand. Each quiet interval should contain at least 1,000 ms of settled model time, with longer capture for low-band filtering. Keep each complete `.spikeling/` session unchanged. For each comparison pin Reference A (no reference, no bandpass, no notch) and change only one setting in Comparison B on **the identical saved broadband**, not a second live acquisition. Broadband already includes configured noise and hum.

| Capture | Independent noise SD (µV) | Shared noise SD (µV) | 50 Hz pickup E1 peak (µV) |
| --- | ---: | ---: | ---: |
| Quiet | 0 | 0 | 0 |
| Independent | 2 | 0 | 0 |
| Shared | 0 | 2 | 0 |
| Mixed | 2 | 2 | 0 |
| Equal hum | 0 | 0 | 10 |
| Unequal hum | 0 | 0 | 10 |

Verify actual override values. Compare no reference with full four-contact CAR on each quiet capture; use the same common valid settled interval, measure per-contact RMS (without DC subtraction) and pairwise Pearson correlation if both variances are positive. Report finite-sample departures rather than expecting exact population moments. Compare the 50 Hz spectral feature on the same settled data (the offline PSD uses the longest common settled block, constant detrending and Hann periodogram; at least 0.5 s of model time). Equal hum cancels; unequal hum coefficients $(10,7.5,5,2.5)$ µV become $(3.75,1.25,-1.25,-3.75)$ µV. A narrower spectrum does not prove a new neuronal source.

Full CAR subtracts the mean of four contacts sample by sample. For independent contact variance $v_i$ and shared variance $v_s$, raw variance is $v_i+v_s$ and pair covariance is $v_s$; after CAR the corresponding values are $3v_i/4$ and $-v_i/4$. The same reference also removes shared neural signal. Repeat the recipe comparison for centred and displaced Template captures from EXT-02; compare peak-to-peak and summed squared baseline-relative waveform samples on matched complete launch windows. An exact common signal cancels; approximate symmetry leaves a residual.

On one active, noise-free broadband recording compare the 300–3,000 Hz and 100–4,750 Hz bandpasses separately with Off. Keep reference off and notch off initially. Optional: use 1–300 Hz only with adequate warm-up and settled coverage; a 50 Hz notch comparison on the unequal-hum capture uses Q=30, bandpass off. At nominal 10 kHz, custom bandpass requires $0<f_{low}<f_{high}<5000$ Hz. The offline filter is causal; use common settled support for all recipes and exclude start/gap transients. Report actual applied settings and nominal model sampling rate, not wall-clock throughput. For a descriptive signal-to-noise ratio use peak-to-peak of a reviewed mean waveform divided by quiet baseline RMS on the same contact and recipe; report the definition, baseline interval and contributors. If RMS is zero or support absent, the ratio is undefined. A high ratio does not imply good detection or preserved waveform shape.

**Independent numerical reference.** Reproduce the CAR population predictions and neural energy ratio below. The optional SciPy extension reproduces the isolated template filter reference using zero prehistory (settled zero filter state), not the production warm-up mask. Run in the analysis environment from [Python quickstart](../../data-analysis/python-quickstart.md).

```python
from math import sqrt, isclose

def moments(vi, vs):
    raw = sqrt(vi+vs)
    car = sqrt(3*vi/4)
    return raw, car, vs/(vi+vs) if vi+vs else None, -1/3 if vi else None
assert moments(0,4) == (2,0,1,None)
raw,car,r0,r1 = moments(4,4)
assert isclose(raw,sqrt(8)) and isclose(car,sqrt(3))
assert r0 == 0.5 and r1 == -1/3
p = [-56.590,-94.086,-56.590,-94.086]
r = [x-sum(p)/4 for x in p]
assert all(isclose(x,y,abs_tol=1e-9) for x,y in
           zip(r,[18.748,-18.748,18.748,-18.748]))
energy = sum(x*x for x in r)/sum(x*x for x in p)
assert isclose(energy,0.05832,abs_tol=0.00001)
print(raw,car,r,energy)
```

| Noise | Raw RMS (µV) | CAR RMS (µV) | Correlation before / after |
| --- | ---: | ---: | --- |
| Independent only | 2.000 | 1.732 | 0 / −1/3 |
| Shared only | 2.000 | 0 | 1 / undefined |
| Mixed | 2.828 | 1.732 | 0.5 / −1/3 |

For the displaced pose, only about 5.83% of summed squared neural waveform samples remain after CAR under the isolated common-template assumptions. For the exactly symmetric pose, 0% remains. Positive CAR residuals do not imply a source-current polarity reversal.

```python
import numpy as np
from scipy.signal import butter, sosfilt
u = np.arange(-6,17)*0.1
q = -np.exp(-u*u/(2*0.18**2))+0.55*np.exp(-(u-0.32)**2/(2*0.28**2))
w = 120*q/np.max(np.abs(q))
x = np.r_[w, np.zeros(5000)]
for band, expected in [((300,3000),(-54.988,115.432)),
                       ((100,4750),(-91.609,104.307)),
                       ((1,300),(-23.913,11.065))]:
    y = sosfilt(butter(3,band,btype='bandpass',fs=10000,output='sos'),x)
    assert np.allclose([y.min(),y.max()],expected,atol=0.002,rtol=0)
    print(band, y.min(), y.max(), 0.1*np.argmin(y))
```

| Bandpass (Hz) | Negative minimum (µV) | Positive maximum (µV) | Negative minimum delay from launch (ms) |
| --- | ---: | ---: | ---: |
| Off | −120.000 | 74.538 | 0.6 |
| 300–3,000 | −54.988 | 115.432 | 0.6 |
| 100–4,750 | −91.609 | 104.307 | 0.5 |
| 1–300 | −23.913 | 11.065 | 1.3 |

The D7 reference warm-ups at 10 kHz are 10.0, 14.8 and 1,470.9 ms respectively for these bands; actual analysis must use the applied recipe and eligible settled support. These are isolated numerical results, not the measured Scope output or evidence of particular neural frequency bands.

**Student output.** Processing-chain diagram, raw/processed plots on matched intervals, RMS/correlation and spectral table, waveform distortion metrics, settings and exclusion log, and derivative A/B export retained with source session identity. Explain why a reference may remove neural signal and why filter cutoff and firing rate are different quantities.

**Sources / connections / priority.** Sources: \[P3; P4; O2; O4; G7\]. Natural follow-ons: EXT-04, EXT-05. Development priority: Advanced specialised module. Boundary: simulated noise/reference/filtering, not a complete physical amplifier/electrode model.

### EXT-01–03 pilot acceptance register

Use [Experimental acceptance](../experimental-acceptance.md); these checks remain NOT TESTED for local GUI and classroom acquisition. Preserve version, source, settings, original sessions and derivatives, and document deviations.

| ID | Evidence required |
| --- | --- |
| EXT-A01 | Compatible CC source; observed launch stream and separated native evidence; complete versioned session |
| EXT-A02 | Isolated template and derivative comparison with actual event timing, quiet baseline, valid complete windows and four contact features |
| EXT-A03 | Actual 3-D distance matrix, fixed settings and matched launch histories; compare positive-gain predictions with observed vectors |
| EXT-A04 | Signed source–sink reference understood as external calculation; spatial bank not claimed as live or validated |
| EXT-A05 | Same saved broadband used for A/B; CAR noise and neural cancellation evaluated, valid silence distinguished from missing support |
| EXT-A06 | Actual filter settings, common settled interval and valid nominal clock; report waveform distortion and denominator limitations |
| EXT-A07 | Raw sessions intact, derivative provenance and attempted/eligible counts retained; actual board/emulator pilots assessed independently |

## EXT-04 — Threshold detection and waveform features { #ext-04 }

| Item | Pilot specification |
| --- | --- |
| Audience / prerequisites | Master's; EXT-03, DAT-03 |
| Logistics | 60 min; 1–3 students; prepared versioned sessions; optional emulator or compatible board; GUI + Python/Jupyter |
| Mode / stages | GUI + Jupyter; stages 6–11 |
| Spikeling relationship | 6 — GUI simulation workflow; 5 — Recorded-dataset analysis; 8 — External computational comparison |

**Question.** How does a detection recipe change the event population and waveform measurements when the underlying broadband observations do not change?

**Learning outcomes.** Implement the signed threshold rule, distinguish contact refractory from grouping, compare detection recipes on common eligible observations, calculate temporal agreement with a declared reference and extract multichannel waveform features. Explain why a detection group is not a sorted unit.

**Preparation.** Use Parts F–G of [Extracellular electrophysiology practicals](../../experiments/extracellular-practicals.md) and [Extracellular analysis](../../data-analysis/extracellular-analysis.md). The instructor prepares a finalised main-only Template capture with displaced geometry, stable CC source and independent/shared noise at 2 µV each; a quiet noise-only recording and a separate evaluation capture are required. Retain the complete `.spikeling` directories and event provenance. Native model evidence is optional; the waveform-launch stream is the reference for the generator, not independent biological truth. Review source, epoch, gaps, settings and manifest status. Legacy processed CSV is insufficient for this recipe comparison.

**60-minute practical.**

1. (10 min) Load one capture in Extracellular Data Analysis. Select a fixed-settings continuous interval of at most 40,000 accepted rows (4 s nominal model time). Check sufficient settled baseline and isolated launches. Record the half-open selection and broadband identity. Set no reference, no notch, no bandpass; select all contacts, negative threshold −15 µV, contact refractory 0.6 ms, grouping 0.4 ms and waveform window 1 ms pre / 2 ms post. Run and pin Reference A. Inspect the source and processed traces; these are proposed screening parameters, not universally optimal settings.
2. (15 min) Compare thresholds −5, −30 and −60 µV separately, reverting other settings to A. Assign alternative refractory (0.2 or 1.0 ms) or grouping (0 or 0.8 ms) to different groups. Optionally compare full CAR or 300–3,000 Hz causal bandpass as a distinct intervention. Keep contact selection and source interval fixed. Record actual recipe IDs, counts, warm-up exclusions and quiet-baseline detections per observed model second. Run the fixed recipe on a separate evaluation capture; do not optimise on its revealed reference. Use the same threshold for the separate quiet recording and retain its own identity.
3. (15 min) Compare A and B on their common eligible rows; the first `warmup + 1` rows of each run are unavailable for detection. Report matches, A-only, B-only and ambiguous B separately. Use 2 ms matching tolerance initially, with prespecified 0.5 and 1 ms sensitivity checks. Then request a separate source comparison using `waveform_launch`. Native comparison is a separate optional operation only if its availability is documented; partial native coverage can include detections from unlabelled sources. Do not treat A as truth or assign missing evidence a zero count. Inspect signed lags, unmatched groups and ambiguous cases before drawing conclusions.
4. (15 min) Extract complete four-contact group-centred snippets at the earliest crossing, without additional peak alignment. At 10 kHz the default window has 31 samples including the anchor. Exclude windows crossing run/epoch limits or filter warm-up; do not pad. Inspect the individual overlays and mean (all valid selected snippets contribute, not merely the displayed 16). For recipe A/B comparisons of the same event, use the common matched and waveform-valid subset in external analysis; GUI means do not automatically use that subset. Compute per-contact peak-to-peak of the mean and, externally, individual peak-to-peak, signed extrema and squared-sample sum. Declare baseline subtraction if used externally; the GUI extraction does not subtract a baseline. The squared-sample sum is in µV², or µV²·ms when multiplied by the nominal interval, not physical energy in joules.
5. (5 min) Export event, waveform and comparison results under new names. Explain why a stringent threshold can miss weak contacts, why grouping can split one launch or merge two, and why CAR-induced losses need not imply changed source firing.

**Operational definitions.** Negative crossing requires previous $x>-T$ and current $x\le -T$; positive uses previous $x<T$ and current $x\ge T$. The first settled row primes the detector. Refractory is per contact, inclusive at expiry; rejected candidates do not restart it. Grouping is anchored to the earliest crossing, not the immediately preceding crossing: distinct ticks join only strictly inside the window; same-tick crossings group even at zero window. The offline matcher is ordered one-to-one within matching segment/epoch keys, maximising pair count and then minimising total absolute tick error, with inclusive tolerance. It is not the greedy nearest-first imaging matcher. Ambiguity is an additional diagnostic, not a disjoint count. See the analysis reference for implementation details.

For eligible and sufficiently complete source reference evidence on the left, let $M,L,R$ be matched, left-only and right-only counts. Compute precision $M/(M+R)$ and recall $M/(M+L)$ externally, and $F_1=2M/(2M+L+R)$ only when both ratios are defined. No true-negative denominator is defined for unlabelled time samples; use precision–recall and quiet detections per second rather than call the threshold sweep a conventional ROC. Report signed timing error as detection minus reference, conditional on matched events. These are agreement scores with the declared reference, not biological spike accuracy.

**Independent numerical exercise.** The integer-tick example below checks a single continuous, settled run. It is intentionally small; the exhaustive matcher is not suitable for full recordings and does not replace the production matcher. Apply it separately to each segment/epoch. Threshold, refractory and grouping are represented here in exact ticks of 0.1 ms.

```python
from functools import lru_cache
from statistics import median


def negative_crossings(x, threshold, refractory):
    out = []
    for i in range(1, len(x)):
        if x[i-1] > threshold >= x[i]:
            if not out or i-out[-1] >= refractory:
                out.append(i)
    return out


def group(crossings, width):
    groups = []
    for tick, contact in sorted(crossings):
        if not groups or (tick != groups[-1][0][0]
                          and tick-groups[-1][0][0] >= width):
            groups.append([])
        groups[-1].append((tick, contact))
    return groups


def match(left, right, tolerance):
    @lru_cache(None)
    def solve(i, j):
        if i == len(left) or j == len(right):
            return ()
        options = [solve(i+1, j), solve(i, j+1)]
        if abs(left[i]-right[j]) <= tolerance:
            options.append(((i, j),) + solve(i+1, j+1))
        return min(options, key=lambda p: (
            -len(p), sum(abs(left[a]-right[b]) for a, b in p), p))
    return solve(0, 0)


def scores(m, left_only, right_only):
    p = m/(m+right_only) if m+right_only else None
    r = m/(m+left_only) if m+left_only else None
    f = (2*m/(2*m+left_only+right_only)
         if p is not None and r is not None else None)
    return p, r, f

assert negative_crossings([-5, -15, -20, -14, -15], -15, 6) == [1]
assert negative_crossings([-5, -15, -20, -14, -15], -15, 0) == [1, 4]
assert negative_crossings([-20, -20, -5], -15, 0) == []
assert negative_crossings([0, -20, 0, -20, 0, 0, 0, -20], -15, 6) == [1, 7]
crossings = [(100, 1), (102, 2), (103, 3), (104, 4)]
assert [len(g) for g in group(crossings, 4)] == [3, 1]
assert len(group(crossings, 5)) == 1
assert len(group(crossings, 0)) == 4
assert len(group([(100, 1), (100, 2)], 0)) == 1
assert match([0, 4], [3, 7], 4) == ((0, 0), (1, 1))
assert match([0, 4], [3], 4) == ((1, 0),)
left, right = [100, 300, 500, 700], [102, 298, 900]
pairs = match(left, right, 5)
m = len(pairs)
assert scores(m, len(left)-m, len(right)-m) == (2/3, 1/2, 4/7)
assert scores(0, 4, 0) == (None, 0.0, None)
errors = [(right[j]-left[i])/10 for i, j in pairs]
assert median(errors) == 0 and median(map(abs, errors)) == 0.2
print('Matches:', pairs, 'scores:', scores(2, 2, 1), 'errors (ms):', errors)
```

The fixture gives 2 matches, 1 unmatched detection, 2 missed reference events, precision 2/3, recall 1/2, F1 4/7, median signed error 0 ms and median absolute error 0.2 ms. The `[0,4]` versus `[3,7]` case shows why a nearest-first greedy match can lose a valid pair. These are synthetic arithmetic checks, not a measured operating characteristic.

| Capture / recipe / reference | Eligible duration and reference count | Crossings / groups | Matched / left-only / right-only / ambiguous | Precision / recall or unavailable | Eligible snippets / exclusions | Waveform features / lag / notes |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

**Inputs → outputs.** Preserve original sessions, full recipe and interval identities, event tables, coverage masks or exclusions, waveform and baseline measurements, and a threshold trade-off report. Compare settings without selecting a favourable threshold from evaluation results. A quiet reference supports a false-detection rate per observed second, not recall.

**Sources / connections / priority.** Sources: \[P3; P4; O2; O4; G7\]. Natural follow-on: EXT-05. Development priority: High-priority extension. Source-reviewed pilot; production and classroom validation pending.

## EXT-05 — Clustering, spike sorting and quality metrics { #ext-05 }

| Item | Pilot specification |
| --- | --- |
| Audience / prerequisites | Master's/doctoral methods; EXT-02, EXT-04, STA-02 |
| Logistics | 60 min; 1–3 students; prepared labelled synthetic features and versioned sessions where feasible; Python/Jupyter; optional external SpikeInterface extension |
| Mode / stages | Prepared-dataset/Jupyter; stages 6–11 |
| Spikeling relationship | 5 — Recorded-dataset analysis; 6 — GUI simulation workflow; 8 — External computational comparison |

**Question.** Can a multichannel feature separate two simulated sources, and how can processing destroy that separation without changing the source identity?

**Learning outcomes.** Construct per-event features rather than classify ensemble means, fit an unsupervised two-cluster teaching model, map arbitrary cluster IDs using labelled calibration data, evaluate on separate observations and distinguish contamination, completeness and short-ISI diagnostics. State the limitations of an isolated-source reference and of extrapolation to biological recordings.

**Preparation.** Follow Part H of [Extracellular electrophysiology practicals](../../experiments/extracellular-practicals.md). Use the independent feature fixture below as the guaranteed numerical activity. For the optional live pathway, prepare isolated main and auxiliary source captures in the emulator (only if the source/geometry controls support it), then a separately recorded combined-source evaluation capture with the same geometry. Disable unintended synaptic drive to main, start with Template, zero noise, no reference or filter. Ensure source launch streams identify the generating channel and inspect isolated windows; exclude overlap, unresolved identity, incomplete windows and unsettled periods, preserving counts and reasons. A single-source calibration and a combined capture must not be overlapping slices of the same recording. Realised geometry can differ from the illustrative gain vectors. Do not assume the largest contact identifies the source. If labels cannot be established, report unsupervised clusters without accuracy claims.

**60-minute practical.**

1. (10 min) Review four-contact snippets from EXT-04. Extract one vector per eligible event: four peak-to-peak values, optional signed peak/trough at a common sample time and waveform samples for PCA if justified. Keep the same common window and contact order. Inspect raw waveforms and plot E1 versus E4. Optional max-normalisation is defined only for a positive maximum; retain absolute features and polarity, since normalisation loses scale.
2. (15 min) Fit two-means clustering on calibration features without labels, with Euclidean distance and a fixed deterministic initialisation. The chosen cluster count is a teaching assumption, not proof of two units. Use only calibration data for transformations, cluster count decisions and the mapping of cluster IDs to source IDs. Plot centroids, individual observations, ambiguous/overlapping features and residual distances. An empty cluster or identical centroids is a failure of this separation attempt, not justification to choose arbitrary labels.
3. (15 min) Freeze the feature recipe, centroids and calibration label mapping. Predict on independent combined-capture observations with comparable complete isolated windows, or the held-out artificial feature rows below. Keep unknown/rejected assignments explicit; do not silently discard incorrect labels. Report the labelled eligibility fraction, confusion matrix, per-source precision and recall conditional on this eligible subset. These measures are not full end-to-end sorting accuracy if detections were missed, split, merged or excluded; a separate count of unmatched launches and unassigned detections is required for end-to-end assessment.
4. (10 min) Repeat the whole calibration/evaluation procedure for a full-CAR recipe (same saved observations). Contrast absolute and signed features; show that opposite residual waveforms can share exactly the same peak-to-peak vector. Do not compare refitted cluster IDs directly between recipes. Optional noise or geometry change is a distinct evaluation, not a reason to tune on test labels.
5. (10 min) For each assigned candidate cluster, inspect complete within-run ISIs and report the fraction below a declared short-interval cutoff (e.g. 2 ms), counts and duration. No interval across a gap/epoch or recording boundary; no valid within-run interval means undefined. Require finite strictly increasing group times within each run; duplicate or unordered times must be investigated, not counted as ordinary ISIs. A refractory detector, group merging, missed events and mixtures can all alter this diagnostic. Use matched settled noise-only baseline and a declared amplitude/RMS ratio as a descriptive SNR proxy; zero or unavailable denominator gives undefined. No short intervals or high SNR does not establish isolation. Discuss whether to retain, merge, split, reject or leave unresolved; justify with waveforms, timing and provenance rather than a single score.

**Independent numerical reference.** For the D7 ideal gain vectors A=(0.8,0.4,0.8,0.4), B=(0.4,0.8,0.4,0.8), multiply each by template peak-to-peak 194.538 µV. Full CAR subtracts the mean signed gain before taking absolute amplitudes, producing identical vectors (38.9076,38.9076,38.9076,38.9076) µV. In contrast the signed gain vectors are opposites. This is a deliberately idealised fixture, not a claim about actual geometries or noise.

The following artificial feature-space example uses dimensionless vectors in units of the common template peak-to-peak. It fits two-means on four calibration observations, maps the clusters with the calibration labels, then tests four different observations including one confounded source A. Labels are withheld during fitting and prediction. A distinct tie is left unresolved. This example does not model continuous extracellular acquisition or evaluate a production sorter.

```python
from math import dist, sqrt
from statistics import mean

train = [(0.8,0.4,0.8,0.4), (0.7,0.3,0.7,0.3),
         (0.4,0.8,0.4,0.8), (0.3,0.7,0.3,0.7)]
train_labels = ['A','A','B','B']
test = [(0.75,0.35,0.75,0.35), (0.45,0.70,0.45,0.70),
        (0.35,0.75,0.35,0.75), (0.42,0.82,0.42,0.82)]
test_labels = ['A','A','B','B']


def assign(x, centers):
    distances = [dist(x, c) for c in centers]
    if abs(distances[0]-distances[1]) <= 1e-12:
        return None
    return min(range(2), key=lambda k: distances[k])


def fit_two_means(rows):
    # Deterministic farthest-point initialisation, no class labels.
    first = rows[0]
    second = max(rows, key=lambda x: dist(x, first))
    centers = [first, second]
    for _ in range(100):
        groups = [[x for x in rows if assign(x, centers) == k]
                  for k in range(2)]
        if not all(groups):
            raise ValueError('Unresolved or empty cluster')
        updated = [tuple(map(mean, zip(*g))) for g in groups]
        if max(dist(a, b) for a, b in zip(centers, updated)) < 1e-12:
            return updated
        centers = updated
    raise ValueError('Iteration limit reached')

centers = fit_two_means(train)
# Mapping is a calibration step, not part of unsupervised fitting.
cal = [assign(x, centers) for x in train]
mapping = {}
for k in range(2):
    counts = {s: sum(c == k and y == s for c,y in zip(cal,train_labels))
              for s in ('A','B')}
    if counts['A'] == counts['B']:
        raise ValueError('Ambiguous calibration mapping')
    mapping[k] = max(counts, key=counts.get)
assert len(set(mapping.values())) == 2
pred = [mapping.get(assign(x, centers), 'unknown') for x in test]
confusion = {s: {p: sum(y == s and z == p for y,z in zip(test_labels,pred))
                 for p in ('A','B','unknown')} for s in ('A','B')}
assert pred == ['A','B','B','B']
assert confusion == {'A': {'A':1,'B':1,'unknown':0},
                     'B': {'A':0,'B':2,'unknown':0}}
assert sum(y == p for y,p in zip(test_labels,pred))/len(test) == 0.75
assert assign((0.55,0.55,0.55,0.55), centers) is None


def car(g):
    return tuple(x-mean(g) for x in g)

signed_a = car(train[0]); signed_b = car(train[2])
assert all(abs(a+b) < 1e-12 for a,b in zip(signed_a,signed_b))
assert all(abs(abs(a)-0.2) < 1e-12 for a in signed_a+signed_b)
# Distinct source labels, identical unsigned features: no separability.
assert max(abs(abs(a)-abs(b)) for a,b in zip(signed_a,signed_b)) < 1e-12


def short_isi_fraction(segments, cutoff_ms=2):
    from math import isfinite
    if not isfinite(cutoff_ms) or cutoff_ms <= 0:
        raise ValueError('Require a finite positive cutoff')
    intervals = []
    for segment in segments:
        segment = list(segment)
        if not all(isfinite(t) for t in segment):
            raise ValueError('Nonfinite event time')
        for a, b in zip(segment, segment[1:]):
            if b <= a:
                raise ValueError('Duplicate or unordered event time; review grouping')
            intervals.append(b-a)
    return (sum(x < cutoff_ms for x in intervals)/len(intervals)
            if intervals else None)

assert short_isi_fraction([[10,11,30],[100,120]]) == 1/3
assert short_isi_fraction([[10],[100]]) is None
assert short_isi_fraction([[10,12]], 2) == 0
for invalid in ([[10,10]], [[11,10]], [[float('nan')]]):
    try:
        short_isi_fraction(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid event times accepted')
# Defined descriptive ratio of absolute peak to baseline RMS, not isolation.
baseline = [-2, 2, -2, 2]
rms = sqrt(mean(x*x for x in baseline))
assert 40/rms == 20
print('Centroids:', centers, 'held-out predictions:', pred, confusion)
```

The artificial evaluation gives 3/4 correct labels: A precision 1, recall 1/2; B precision 2/3, recall 1. These conditional scores do not estimate completeness of the detection pipeline. The CAR counterexample shows loss of unsigned feature separation; signed residuals still differ in this ideal case. The short-ISI example yields 1/3 within-segment intervals below 2 ms, not an estimated contamination fraction. A more sophisticated external SpikeInterface workflow would require an explicitly documented format adapter, compatible sampling/run boundaries, independent reference events and separate validation; the GUI does not currently implement a full sorter.

| Recipe / training and evaluation IDs | Eligible / excluded / unknown | Feature definitions and model | Confusion counts / per-source agreement | Short ISI count / denominator | Peak/RMS proxy | Curation decision / limitations |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

**Inputs → outputs.** Save per-event features, IDs, calibration/evaluation partitions, transformations, centroids, label mapping, predictions, confusion counts, waveform plots and reasoned curation report. Keep originals and derived outputs separate. Label all artificial examples as such. A sorted model source does not establish a biological cell type or recording quality.

**Sources / connections / priority.** Sources: \[P3; P4; O2; O4; G7\]. Natural follow-ons: EPI-01, DAT-08. Development priority: Advanced specialised module. Source-reviewed pilot; GUI/session pilots and instructor validation pending.

## Family pilot acceptance — detection and sorting

Use the [experimental acceptance register](../experimental-acceptance.md) and Parts F–I of the practicals. Independent arithmetic examples above have been checked; all production and classroom checks below remain pending.

| ID | Evidence required |
| --- | --- |
| EXT-T08 | Same saved broadband interval, declared recipes and common settled observation coverage; source files unchanged |
| EXT-T09 | Threshold equality, refractory expiry, anchored grouping and boundary behaviour verified on the installed analysis path |
| EXT-T10 | Ordered source and A/B comparisons, inclusive tolerance, ambiguity and missing native evidence distinguished; reference unavailable is not silence |
| EXT-T11 | Complete four-contact waveform windows, exclusion and overlay counts verified; same-event comparisons use common matched valid snippets |
| EXT-T12 | Feature extraction, calibration/evaluation separation and label mapping reproducible; overlap and unknown labels retained |
| EXT-T13 | Reference-dependent feature collapse, per-source confusion and complete within-run interval denominators assessed without isolation claims |
| EXT-T14 | Full provenance and derivative outputs preserved; numerical examples, actual GUI tests and instructor acceptance recorded separately |
