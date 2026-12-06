# Extracellular analysis

The extracellular analysis workspace is designed for offline inspection of saved simulated multichannel recordings. Keep the recording and any accompanying event or metadata files together; a plotted trace alone does not preserve the complete acquisition context.

!!! info "Scope and evidence"
    This reference describes the implementation at [revision `2f6d4c7`](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7). The Scope synthesises extracellular contact voltages from neuronal model observations; neither a physical Spikeling nor its emulator is a biological extracellular amplifier. The equations below describe the source-reviewed implementation, not experimentally validated tissue recordings. See [the recording format](csv-format.md) and the [Scope guide](../user-guide/extracellular-simulation.md) for acquisition procedures.

## Analysis questions

- How does changing probe position affect the relative amplitudes at four contacts?
- How does changing the reference alter the displayed signals?
- How do filtering and threshold choices affect event detection?
- How do waveform shape and amplitude vary across electrodes?

Compare processing settings on the same saved broadband recording rather than treating different acquisitions as identical. Geometry, neuronal activity and noise can differ across captures even when the same control values are used. Distinguish recorded events from events detected during offline processing.

## Forward model and observation stages

```mermaid
graph TD
    A[Neuronal Vm, stimulus and trigger] --> B[Inferred waveform launches]
    A --> N[Saved neuronal observations]
    E[Native model event flags when available] --> T[Optional native event evidence]
    B --> C[Template or gated derivative]
    C --> D[Spatial gain matrix]
    D --> F[Independent and shared noise plus hum]
    F --> G[Synthetic broadband E1-E4]
    G --> H[Live referencing and filtering]
    H --> I[Processed E1-E4]
    I --> J[Contact crossings and grouped detections]
    G --> S[Saved versioned session]
    I --> S
    J --> S
    N --> S
    T --> S
    B --> S
    S --> K[Offline analysis of saved broadband]
```

The nominal model sample interval is 0.1 ms (10 kHz), not necessarily the actual wall-clock delivery rate. Three neuronal observations (main, aux1, aux2) feed four synthetic tetrode contacts (E1–E4). The board source lacks device timestamps; accepted input is assigned nominal model time. A contiguous host-side sample sequence does not establish that no hardware packets were lost upstream. See [recording clocks and schemas](csv-format.md).

### Event evidence and launch rule

| Evidence | Meaning | Limitation |
| --- | --- | --- |
| `native_model_spike` | Emulator integrator event flag, where declared available | Model event, not independent biological truth; optional native truth dataset |
| `waveform_launch` | Inferred Vm crossing used by the forward generator | Can differ from native integrator events |
| `contact_crossing` | Detector accepted a threshold crossing on one processed contact | Depends on geometry, noise, reference and filtering |
| `grouped_detection` | Associated processed contact crossings | Not a unique neuron identity or necessarily one source event |

For source $i$ and consecutive accepted voltages, the Scope launches a waveform if

$$
V_i[n-1]<-20\ \mathrm{mV},\qquad V_i[n]\geq-20\ \mathrm{mV},
$$

and at least 3 ms have elapsed since the previous accepted launch for that source. This inclusive upper crossing rule is not identical to the [electrophysiology offline detector](spike-detection.md). At a new primed segment, the previous Vm is set from the first observed row to avoid inventing a crossing at acquisition start. When the main source is known to be clamped, new main-source launches are suppressed; this is not a full voltage-clamp extracellular current model. An unavailable auxiliary native flag does not by itself prove zero neuronal activity. The generator processes the incoming voltage observations.

Native flags, when supplied and available, are saved independently of inferred launches. In particular, different integrator/reset conventions can lead to different event times or counts. Do not equate launch-to-detection agreement with biological spike-detection accuracy.

## Waveform construction

### Fixed biphasic template

The default template is sampled from the difference of two Gaussian components:

$$
q(u)=-\exp\left(-\frac{u^2}{2\sigma_n^2}\right)
+\beta\exp\left(-\frac{(u-\delta)^2}{2\sigma_p^2}\right),
\qquad w_j=A\frac{q(u_j)}{\max_k|q(u_k)|}.
$$

| Parameter | Default |
| --- | ---: |
| $A$ (absolute sampled peak) | 120 µV |
| $\sigma_n$ | 0.18 ms |
| $\sigma_p$ | 0.28 ms |
| $\delta$ | 0.32 ms |
| $\beta$ | 0.55 |
| Template coordinate | −0.6 to +1.6 ms, nominal 0.1 ms grid |

The template coordinate is not an acquisition timestamp. A launch emits the first sample (coordinate −0.6 ms) on its own row, then advances the template one sample per accepted row. There is no retroactive injection into preceding samples. Active copies are summed when they overlap. A native event, inferred launch and negative contact peak can therefore have different timestamps even before referencing or filtering. The 120 µV normalisation is a source-waveform scale, not a contact amplitude limit.

### Gated voltage derivative

The alternative `dvdt` mode updates a one-pole smoothed voltage for each source at the observed time step $\Delta t$:

$$
a=1-\exp(-\Delta t/\tau_s),\qquad
\widetilde V_n=\widetilde V_{n-1}+a(V_n-\widetilde V_{n-1}),
$$

$$
q_n=-K\frac{\widetilde V_n-\widetilde V_{n-1}}{\Delta t}\,g_n.
$$

The gate $g_n$ is one while the remaining gate time is positive and zero otherwise. It is reset to 1.8 ms by each accepted launch and decremented by the time step on subsequent non-launch rows. The default $\tau_s$ is 0.20 ms and $K$ is 24 µV/(mV/ms); the implementation floors tiny denominators. A positive voltage derivative produces a negative surrogate voltage during the gate. This is a causal teaching proxy, not a reconstruction of membrane current density. Neither template nor derivative mode solves a volume-conductor problem.

## Spatial gain and tetrode geometry

For source position $\mathbf r_i$ and contact position $\mathbf p_k$, the coordinate-based path uses the Euclidean distance $d_{ik}=\|\mathbf r_i-\mathbf p_k\|_2$ (µm) and the gain

$$
G_{ik}=\operatorname{clip}_{[0,6]}\left[a_i\left(\frac{d_{\mathrm{ref}}}{\max(d_{ik},d_{\min})}\right)^{\alpha}\right].
$$

| Parameter | Value in coordinate-based path |
| --- | --- |
| Reference distance $d_{\mathrm{ref}}$ | 25 µm by default |
| Distance floor $d_{\min}$ | 5 µm |
| Fall-off $\alpha$ | 1.2 by default; lower bound 0.1 |
| Relative source gains $a_i$ | 1.00, 0.90, 0.80 |
| Gain clipping | 0–6, dimensionless |

The active projection is a cached 3-by-4 matrix computed from the distance matrix. The initial positions are planar; the geometry editor can provide 3-D coordinates. The older compatibility functions have different reference-distance constants (50 µm); do not apply those constants to the active coordinate-based path. The default gain law depends only on distances, not orientation of a current dipole.

For source waveforms $q_i(t)$ in µV, the clean synthetic contact potential is

$$
x_k^{\mathrm{clean}}(t)=\sum_{i=1}^{3}G_{ik}\,q_i(t).
$$

With only the main source, at 25 µm a 120 µV template has a maximum absolute contact amplitude of 120 µV; at 50 µm the same peak is approximately 52.23 µV for $\alpha=1.2$. Very small distances do not yield unbounded amplitude: the distance floor and gain cap apply. These are analytical predictions for an isolated template with zero noise and no referencing/filtering, not observed recording results.

Since each gain is nonnegative, moving a contact cannot invert the polarity or change the intrinsic shape of a single isolated template in this path. Mixtures of sources with different timing, or processing such as referencing, can alter shape and apparent polarity. Moving an equidistant probe may yield nearly identical waveforms across its four contacts, which are particularly vulnerable to common-average cancellation.

## Broadband noise and interference

The saved broadband observation is

$$
x_k(t)=x_k^{\mathrm{clean}}(t)+\epsilon_k(t)+c(t)+H b_k\sin(2\pi 50t/1000+\varphi),
$$

where time is in ms, $\epsilon_k$ is independent zero-mean Gaussian noise per contact, $c$ is one shared Gaussian draw per sample, and $H$ is the E1 peak pickup amplitude in µV. For equal pickup, all $b_k=1$; for unequal pickup they are $(1,0.75,0.5,0.25)$.

| Quantity | Default |
| --- | ---: |
| Independent contact-noise SD | 2 µV |
| Shared-noise SD | 2 µV |
| 50 Hz pickup peak | 0 µV |

With no neural signal or hum and independent draws between noise sources, each contact has variance $\sigma_{\epsilon}^2+\sigma_c^2$, and the covariance of two different contacts is $\sigma_c^2$. At the stated defaults the predicted per-contact SD is $\sqrt{8}$ µV and pairwise noise correlation is 0.5. These are expectations, not guaranteed finite-recording statistics.

The regular live generator uses a NumPy random generator without a user-fixed seed; its hum phase is generated from that RNG. Do not expect a repeated capture to reproduce identical noise. The saved broadband is already contaminated by these terms: it is not the clean source waveform and cannot be reprojected to another geometry by ordinary offline reference/filter changes. Preserve a single recording to compare recipes with exactly the same noise realization.

## Geometry beyond positive scalar gains

A conceptual point-current approximation in an infinite homogeneous isotropic conductor is

$$
\phi(\mathbf r,t)=\frac{1}{4\pi\sigma}\sum_j\frac{I_j(t)}{|\mathbf r-\mathbf r_j|}.
$$

Use amperes, metres, S/m and volts in this equation; it is not the live projection law. Spatially separated sources and sinks can cancel and yield pose-dependent polarity and waveform shape. A scalar gain applied to one fixed template cannot represent this effect. Morphology, compartmental currents, conductivity assumptions, sampling, referencing and supported electrode positions all matter in a more physical model.

### Spatial field reader: development boundary

The audited `spatial_bank.py` implements a reader for a `spikeling.spatial_eap` version 1 bank. It validates the bank ID and status, units (µm, ms, µV), infinity reference, 10 kHz time grid, conductivity, declared provenance, file sizes, types and SHA-256 digests. Provisional banks require an explicit opt-in. It transforms world coordinates into the cell frame using $(\mathbf p-\mathbf r_{\mathrm{soma}})R$ in row-vector notation, checks that $R$ is a proper rotation, then trilinearly interpolates the eight grid corners of each supported cell. The output is a time-by-four-contact voltage array. Outside-grid and invalid-cell lookups are rejected, not extrapolated.

The generic reader is retained for synthetic regression tests; the former Hay/ModelDB candidate workflow has been retired from the maintained tree. No approved morphology-derived bank is distributed or integrated with the live Scope. At the audited revision the live generator uses template and gated derivative branches, not spatial-bank lookup. Do not claim biological validity or availability of a separately developed source–sink practical or bank from this reader alone. Model and licensing provenance, independent field validation and integration acceptance are separate requirements.

## Saved acquisition provenance and analysis limits

The versioned session retains broadband, live processed contacts, neuronal observations and model time, plus event records, settings epochs and acquisition segments. The `synthetic` epoch settings include waveform mode, distance matrix, relevant generator parameters, hum phase and geometry coordinates. Source settings, live processing, detection and pacing are separate epoch fields. A settings epoch is not necessarily a clock discontinuity; consult the segment and sample interval. The writer records `random_seed: null` in its normal manifest. Even a recorded hum phase does not establish reproducibility of independent noise draws or of pre-capture generator state.

Choose a continuous interval with stable waveform mode, geometry and source for quantitative amplitude comparisons. If a capture spans a settings change, stratify by epoch or explicitly state why pooling is appropriate. Keep the complete session directory; a legacy processed CSV lacks the original broadband and cannot recover it. The [recording schema reference](csv-format.md) describes the file and event contracts.

## Forward-model checks

The following are proposed analytical or regression checks. They do not constitute newly executed hardware or biological acceptance.

| Check | Expected behaviour |
| --- | --- |
| E1.1 Template normalisation | Maximum absolute source sample equals 120 µV |
| E1.2 Launch timing | First template value at launch; no waveform added before launch |
| E1.3 Refractory logic | Crossings less than 3 ms after an accepted launch are rejected |
| E1.4 Derivative gate | Ungated surrogate is zero; rising smoothed Vm yields a negative gated value |
| E1.5 Distance scaling | At 25 and 50 µm, main-source peak ratio is $2^{1.2}$ without clipping |
| E1.6 Distance limit | Finite gain, at most 6, for coincident source and contact |
| E1.7 Superposition | Sum of source projections equals clean multichannel output |
| E1.8 Noise covariance | Long zero-source run approaches stated independent/shared variance and covariance |
| E1.9 Equal geometry | Identical single-source, zero-noise contacts cancel under CAR |
| E1.10 Provenance | Native and inferred launches retained as distinct event types |
| E1.11 Spatial bank boundaries | Invalid or unsupported cells rejected; no extrapolation |

The repository contains `phase2_practical.py`, a deterministic emulator fixture that creates a 3,200-row session with one main source equidistant from the four contacts, zero contact/shared noise and no hum, using the template mode. Its `verify()` checks that the same broadband produces grouped detections with referencing off but none with CAR, with native event agreement for the unreferenced recipe and source-file digests unchanged. This is an existing executable teaching check, not a new test result from this documentation audit. Run it in the appropriate GUI environment before using the example as accepted evidence.

## Referencing and causal filtering

Offline analysis starts from the saved synthetic broadband, not from already filtered contacts. In `offline_processing.py`, the recipe is applied in the order **reference → optional notch → optional bandpass**. The live Scope supports no reference or all-contact CAR and the bandpass, but not the offline single-contact, subset-CAR or notch options. All operations retain E1–E4 order and µV units. Changing the recipe does not regenerate the neural sources or their noise.

### Spatial reference operators

Let $\mathbf x[n]\in\mathbb R^4$ denote one broadband sample and $R$ a set of reference contacts. The operation is

$$
y_k[n]=x_k[n]-\frac{1}{|R|}\sum_{j\in R}x_j[n].
$$

| Method | Reference set | Consequence |
| --- | --- | --- |
| None | Not used | Independent copy of broadband |
| Single | Exactly one of E1–E4 | Reference contact becomes zero; its signal and noise enter every other contact with negative sign |
| CAR | At least two distinct contacts, in E1–E4 order | The selected contacts sum to zero after referencing; other contacts need not |

All four output contacts are retained, even those used as references. All-contact CAR has matrix $P=I-\mathbf 1\mathbf 1^T/4$, with rank 3 and $P^2=P$. The common component is irretrievably lost from the referenced output. Referencing does not provide an independent measurement of the extracellular potential at infinity.

For an illustrative sample $[-80,-40,-20,0]$ µV, the full CAR reference is −35 µV and the output is $[-45,-5,15,35]$ µV. Referencing to E1 produces $[0,40,60,80]$ µV. CAR using E1 and E2 gives $[-20,20,40,60]$ µV. Four identical −40 µV samples become zero under any of these nontrivial references. Apparent sign reversals can therefore arise from reference choice alone.

For an isolated template with gain vector $\mathbf g$, all-contact CAR retains $P\mathbf g$ times the same waveform. Its clean squared-amplitude energy fraction, when the denominator is nonzero, is $\|P\mathbf g\|^2/\|\mathbf g\|^2$. Equal gains give zero; asymmetric geometry can retain a substantial fraction. This quantity is not a detection probability.

### Noise and interference after referencing

For independent equal-variance Gaussian contact noise $\sigma_i^2$ and shared noise variance $\sigma_s^2$, the broadband covariance is $\Sigma=\sigma_i^2 I+\sigma_s^2\mathbf 1\mathbf 1^T$. Full CAR gives $P\Sigma P^T=\sigma_i^2P$. Thus the residual per-contact variance is $3\sigma_i^2/4$, off-diagonal covariance is $-\sigma_i^2/4$, and correlation is −1/3 when independent noise is nonzero. These are population predictions, not sample statistics guaranteed for every capture.

With the default 2 µV independent and 2 µV shared noise, the unreferenced SD is $\sqrt{8}=2.83$ µV and inter-contact correlation is 0.5. After full CAR, SD is $\sqrt{3}=1.73$ µV. Single-contact referencing instead gives the three non-reference contacts variance $2\sigma_i^2$ and mutual covariance $\sigma_i^2$, under the same assumptions. The reference contact is identically zero.

Equal 50 Hz pickup cancels under full CAR. For unequal pickup with amplitude $H$ and coupling $[1,0.75,0.5,0.25]$, the residual coupling is $[0.375,0.125,-0.125,-0.375]H$. Filtering and spatial referencing address different aspects of the signal; neither distinguishes shared neural activity from shared artefact by itself.

### Temporal filters

At nominal model sampling rate $f_s=10,000$ Hz, the Nyquist frequency is 5,000 Hz. The live presets and the default offline `Processing` bandpass are defined in model time, irrespective of GUI board speed. The offline design uses the validated session's declared nominal model rate.

| Bandpass | Cutoffs (Hz) | Interpretation |
| --- | --- | --- |
| Spike band (offline default) | 300–3,000 | Fast components; attenuation of slower and higher-frequency content |
| Wide band | 100–4,750 | More low- and high-frequency content retained |
| Low band | 1–300 | Slow components; long settling time |
| Off | None | No bandpass; reference and optional notch can remain active |
| Custom | $0<f_l<f_h<f_s/2$ | Explicit frequency-domain experiment |

The implementation calls `butter(3, (low, high), btype="bandpass", fs=rate, output="sos")`: order 3 is the low-pass prototype, yielding a sixth-order digital bandpass (three second-order sections). A Butterworth cutoff is approximately −3.01 dB in amplitude response ($1/\sqrt{2}$), not a hard spectral boundary. Offline notch selection is None, 50 Hz or 60 Hz with $Q=30$, designed using `iirnotch` and converted to SOS before the bandpass cascade. The nominal notch bandwidth at −3 dB is $f_0/Q$ (about 1.67 Hz at 50 Hz). A narrow notch also suppresses signal components at that frequency. An unstable or nonfinite SOS design is rejected; invalid live cutoffs leave the last applied filter in place.

For each section, the causal transfer function can be written

$$
H(z)=\frac{b_0+b_1z^{-1}+b_2z^{-2}}{1+a_1z^{-1}+a_2z^{-2}}.
$$

The cascade response is the product of section responses. `sosfilt` propagates delay state along the time axis independently for each contact. This is not forward-backward zero-phase filtering. Waveform amplitude, polarity of individual lobes, peak timing, and threshold crossings may change; a fixed timing offset cannot generally correct frequency-dependent phase distortion. The bandpass is a teaching analysis filter, not a model of an analogue amplifier or an anti-aliasing stage prior to acquisition.

### Initial conditions and observation coverage

Each offline analysis run starts with zero SOS delay state. The minimum excluded warm-up duration is 10 ms when filtering is enabled. If $r$ is the largest absolute pole magnitude, the implemented exclusion length in rows is

$$
N_w=\max\left(\left\lceil0.01 f_s\right\rceil,\left\lceil\frac{\log(0.01)}{\log r}\right\rceil\right),\qquad 0<r<1.
$$

For $r=0$ only the minimum applies; with no notch and no bandpass, warm-up is zero. This pole-envelope heuristic is not a rigorous bound on the magnitude of the transient for arbitrary inputs or cascades.

Illustrative numerical design calculations using SciPy 1.17.0 at 10 kHz (isolated filters, not a measured recording):

| Filter | Largest pole magnitude | Warm-up rows | Model duration (ms) |
| --- | ---: | ---: | ---: |
| Spike band | 0.917362 | 100 | 10.0 |
| Wide band | 0.969158 | 148 | 14.8 |
| Low band | 0.999687 | 14,709 | 1,470.9 |
| 50 Hz notch alone | 0.999477 | 8,796 | 879.6 |
| 60 Hz notch alone | 0.999372 | 7,330 | 733.0 |

A notch plus bandpass uses the largest pole of the complete cascade. A short interval can be entirely consumed by warm-up. Warm-up samples remain in the processed traces, but are excluded from detection; the first settled sample establishes the detector's previous value. Do not interpret these excluded rows as silence. Measurements over settled data and event eligibility are distinct (event crossings additionally require a previous sample).

Offline `process_interval` accepts a validated session and a half-open interval of 1–40,000 accepted rows (up to 4,000 ms of samples at 10 kHz, not necessarily a continuous wall-clock interval). A new run starts at the selected interval boundary, segment, settings epoch, clock change, or nonconsecutive index or tick. State is retained across ordinary storage chunks if these scientific continuity conditions hold. It is not retained across missing samples. The output marks warm-up separately for each run, capped at its length. Offline processing can reset at an epoch where the live filter did not reset (for example a pacing-only change); starting mid-capture also lacks the live preceding filter history. Even identical nominal recipes need not reproduce saved live processed samples at boundaries. There is no implicit pre-roll.

### Reproducible recipe comparison

Use the same immutable session and accepted-index interval for both recipes. `analyse` hashes the selected broadband values as little-endian float64 in row-major E1–E4 order; analysis identity includes capture/acquisition IDs, interval, this digest, and the result ID additionally incorporates algorithm identifier (`spikeling-extracellular-offline-v2`), run boundaries and recipe. The algorithm does not consult source truth to generate detections. `compare` requires matching identity and run boundaries, and compares detections only from the later of the two warm-up exclusions plus one sample for each run. Counts excluded by unequal warm-up are reported separately. This avoids treating untestable events as recipe-specific failures. It does not ensure the recipes have equivalent frequency response, or guarantee that common-settled measurements are representative of an entire capture.

The derivative export records the source stage, broadband digest, filter family, prototype/overall bandpass order, notch Q, processing order, warm-up rule and reset policy. Keep the original session, exact recipe and interval, and record software/dependency versions separately. See [CSV format](csv-format.md) for recording integrity. Inspect the same broadband first; do not filter the saved live processed stream again and label it a new broadband analysis.

!!! tip "Teaching comparison"
    Capture one stable source with a fixed geometry. First compare no reference with full CAR using bandpass and notch off. Then keep the reference fixed and compare two bandpasses. Finally add unequal hum and compare a notch with CAR. Use the same broadband for each pair of recipes and inspect the common settled interval. Predict both neural peak amplitude and noise covariance before looking at detections.

### Processing checks

The following checks are proposed for regression/teaching acceptance; the numeric filter designs above are analytical computations, not a full application test.

| Check | Expected behaviour |
| --- | --- |
| E2.1 Reference algebra | Full CAR and subset CAR reproduce the worked vectors; reference-set sum zero |
| E2.2 Single reference | Selected contact identically zero; other contacts retained |
| E2.3 Symmetric source | Shared neural signal cancels, even without noise |
| E2.4 Noise covariance | Long synthetic noise-only run approaches the predicted SD and covariance |
| E2.5 Unequal hum | Full CAR retains the predicted spatial contrast |
| E2.6 Bandpass response | Three SOS, stable poles and approximately −3 dB at each isolated band edge |
| E2.7 Notch response | Strong rejection at selected centre, stable poles, Q=30 |
| E2.8 Chunk invariance | Continuous blocks processed separately with carried state agree with one block |
| E2.9 Scientific boundaries | State resets at epoch/segment/clock/tick interruption; no bridging |
| E2.10 Warm-up | Exclusion matches pole rule; all-short runs have no eligible crossing |
| E2.11 Comparison coverage | Exclude detections unavailable to either recipe during settling |
| E2.12 Integrity | Source file hashes unchanged after processing and export |

## Extracellular event detection

Detection is performed on the processed E1–E4 signal, not the underlying intracellular voltage or the broadband display stage. A waveform launch is an input to the synthetic forward model; a crossing is a property of the processed signal; a group is a temporal association of crossings. These are different event populations. A group is not a spike-sorted unit.

### Threshold polarity and contact selection

The live Scope uses a negative threshold and all four contacts. Offline `Detector` supports a selected nonempty subset of E1–E4, in canonical contact order, and three polarities. With positive magnitude $T=|\theta|$ and consecutive eligible samples $x_{i-1},x_i$ on one contact, the crossing rules are

$$
\begin{aligned}
\text{negative:}\quad &x_{i-1}>-T,\quad x_i\leq -T,\\
\text{positive:}\quad &x_{i-1}<T,\quad x_i\geq T.
\end{aligned}
$$

Both-polarities mode accepts the union of these rules with the same magnitude. The parameter must be finite and strictly negative in negative mode, strictly positive in positive or both mode. The event retains the signed threshold actually crossed, including in both-polarities mode, and its corresponding provenance (`offline_negative_threshold` or `offline_positive_threshold`). The timestamp is the qualifying sample's recorded time, not an interpolated threshold-crossing time or the waveform peak. Merely remaining beyond threshold does not generate additional crossings.

| Setting | Live Scope | Offline `Detector` default |
| --- | --- | --- |
| Threshold | −15 µV initially; negative only | −15 µV |
| Polarity | Negative | Negative (positive and both also supported) |
| Detection contacts | E1–E4 | E1–E4 (subset supported) |
| Contact refractory | 0.6 ms | 0.6 ms |
| Grouping window | 0.4 ms | 0.4 ms |

Refractory and grouping windows must be finite and nonnegative. At the nominal 10 kHz model sampling rate, 0.6 ms corresponds to six ticks and 0.4 ms to four ticks. The same milliseconds refer to model time, not elapsed host time.

### Crossing eligibility and refractory policy

Within a processed run, samples are finite. The first settled sample at index `run.first + run.warmup` primes the detector. The earliest eligible crossing is one sample later. If fewer than two settled samples remain, the run cannot yield a crossing, including when a trace starts beyond threshold. No crossing is inferred across the reset boundary. The detector starts a fresh refractory and grouping state for each offline run. Ordinary storage chunks within a continuous run do not impose extra resets.

For successive accepted crossings of the same contact at ticks $k_a$ and $k_b$, a candidate is accepted when

$$
 k_b-k_a \geq T_{\mathrm{ref}} f_s/1000,
$$

with the implementation's small floating-point tolerance. A candidate rejected during refractory does not update the last accepted tick. At exact expiry the next crossing is eligible. In both-polarities mode the two polarities share this state, so one lobe can suppress a subsequent opposite-polarity crossing. The rule is a detector setting, not a physiological estimate of absolute refractory duration. It does not impose a common refractory time across the four contacts.

Example: with negative threshold −15 µV, the eligible sequence `[-5, -15, -20, -14, -15]` has candidate crossings at zero-based indices 1 and 4. With a six-tick refractory only index 1 survives; with refractory disabled both survive. A first sample already at −20 µV is not itself a crossing.

### First-crossing-anchored groups

Sort accepted crossings by sample index and contact. The first crossing starts a group; subsequent crossings at distinct ticks join only while their tick distance from the first crossing is strictly less than the grouping duration in ticks (with the implementation's numerical tolerance). At the boundary a new group begins. Crossings at exactly the same tick always remain together offline, even if the grouping window is zero. The group is anchored at the first member's sample, tick and time; its members retain individual contact identity and threshold polarity. There is no requirement that members represent distinct contacts. A grouping window longer than the contact refractory may include repeated crossings of one contact.

Example at 10 kHz with the default grouping window:

| Contact | Crossing tick relative to start | Group |
| --- | ---: | --- |
| E1 | 0 | 1 |
| E2 | 2 | 1 |
| E3 | 3 | 1 |
| E4 | 4 | 2 |

The crossing at tick 4 is close to E3 but outside group 1's anchored window. The group is not extended by E3. Grouping neither establishes common neuronal origin nor performs template matching, clustering or spike sorting. An isolated waveform can ring or cross twice; overlapping sources can yield only one group. The live Scope maintains detector state across acquisition blocks until relevant resets; the offline detector runs over reconstructed scientific runs, so equality of nominal settings alone does not ensure identical events at boundaries.

## Validation against recorded event evidence

### Source event streams and availability

The versioned session preserves evidence independently of the offline detector. `analyse` reads broadband and does not consult the reference-event streams to produce detections. `compare_source` is a separate operation that can compare the current recipe's groups with one of two selected streams:

| Stream | Provenance and interpretation |
| --- | --- |
| `waveform_launch` | Inferred upward Vm crossing used to generate a synthetic source waveform; not independent neuronal ground truth |
| `native_model_spike` | Saved native source flags, when available and included in the session; evidence from the source model, not biological electrode truth |

Inspect the manifest's `native_truth` availability and the per-row, per-neuron `native_available` masks. If native truth was not captured, native comparison is unavailable rather than a zero-event result. For a native comparison a detection row is eligible when at least one source channel has native evidence available. A native reference event is additionally required to have its own source channel available at that row. Waveform-launch comparison does not require native availability. Both streams exclude the first `warmup + 1` rows of each run, restricted to the selected half-open accepted-index interval. If no eligible rows remain, the comparison is unavailable. The export retains eligible-row and excluded-detection counts. The eligible mask is applied at event anchors, not over the entire matching tolerance neighbourhood.

!!! warning "Partial source evidence"
    Native comparisons are not necessarily complete ground truth for all detected sources: a detection from an unavailable source may be eligible because another source is available. A B-only group cannot automatically be called a false biological spike. Launch-based comparisons quantify agreement with the synthetic generator and do not independently validate the Vm crossing detector. Missing events outside observable rows are not counted as missed reference events.

### One-to-one temporal matching

The extracellular matcher differs from the greedy nearest-first imaging matcher described in [Fluorescence analysis](fluorescence-analysis.md). It groups events by `(segment, epoch)` and works in nominal model ticks. The allowed matching tolerance is 0–5 model ms inclusive. With reference tick $a_i$, detection tick $b_j$ and tolerance $T_m$, a candidate pair satisfies

$$
|a_i-b_j|\leq T_m f_s/1000.
$$

The implementation allows a small numerical tolerance. It selects ordered, strictly one-to-one pairs: both event sequences advance monotonically in their sorted order. The primary objective is to maximise match count; among those solutions it minimises the sum of absolute tick errors. The Fenwick prefix table in `analysis_comparison.py` stores the best preceding chain, avoiding a dense all-pairs assignment matrix. Matching never crosses segment or epoch keys. It does not enforce source identity or contact identity as a matching condition, and does not compensate for template or filter delays.

For instance, at 10 kHz with tolerance 0.4 ms (four ticks), reference ticks `[0, 4]` and detection ticks `[3, 7]` admit two ordered matches: `(0, 3)` and `(4, 7)`. Choosing the nearest pair `(4, 3)` first would leave only one possible match. The implemented count-first matcher retains both. A detection at tick 3 is ambiguous because two reference events are within tolerance, even if it is ultimately matched.

| Result | Meaning for source comparison (source on left, current recipe B on right) |
| --- | --- |
| Matched | Accepted one-to-one event pair |
| Source only | Eligible source event without a matched group |
| B only | Eligible detection without a matched source event |
| Ambiguous B | More than one eligible left event within tolerance; may overlap matched or B-only counts |
| Excluded detections | B groups outside the eligible observation mask |

Ambiguity is a separate diagnostic, not a mutually exclusive fourth classification. A match is temporal agreement rather than proof of neuronal identity. Template delay, causal filtering, detection polarity, noise and grouping all affect matching. The nominal tolerance should be declared before comparing recipes; increasing it can inflate apparent agreement. Inspect event timing and waveforms alongside counts.

### Optional derived agreement statistics

The reviewed extracellular workspace reports matched, source-only, B-only and ambiguous counts; it does not calculate the imaging inference precision/recall/F1 metrics as part of this agreement result. If the selected source stream is an appropriate and sufficiently complete reference, users may compute descriptive agreement fractions externally. With $M$ matches, $L$ left-only events and $R$ right-only detections,

$$
P=\frac{M}{M+R},\qquad Q=\frac{M}{M+L},\qquad F_1=\frac{2M}{2M+L+R}.
$$

Here $P$ and $Q$ correspond to precision and recall relative to the selected eligible evidence, not biological truth. Report undefined ratios when denominators vanish; declare the convention used for empty event sets. For example $M=8,L=2,R=4$ gives $P=66.7\%$, $Q=80\%$, and $F_1=72.7\%$. A symmetric source cancelled by CAR may show no B detections despite valid source events. This is a measurement/detection outcome, not a change in neuronal firing. Retain the raw counts and coverage; do not treat repeated events from one simulation as independent biological replicates.

### Detection and validation checks

These are proposed regression/teaching cases; they are not newly executed GUI acceptance tests. Use fixed broadband, the stated detector recipe, and an eligible interval.

| Check | Expected behaviour |
| --- | --- |
| E3.1 Equality at threshold | Crossing into equality accepted from the strict opposite side |
| E3.2 Boundary priming | No detection from a first settled sample already beyond threshold |
| E3.3 Refractory expiry | Candidate at six ticks accepted; earlier candidate rejected without resetting timer |
| E3.4 Both polarities | Opposite-polarity candidate within refractory rejected on same contact |
| E3.5 Contact subset | Only selected contacts produce crossings |
| E3.6 Anchored grouping | Ticks 0, 2, 3 group together; tick 4 starts new group |
| E3.7 Zero grouping | Same-tick crossings group; different ticks separate |
| E3.8 Run boundary | No cross-boundary detection or temporal match |
| E3.9 Count-first matching | Worked `[0,4]` versus `[3,7]` example yields two pairs |
| E3.10 Ambiguity | Detection within tolerance of two source events flagged independently of matching |
| E3.11 Missing native evidence | Missing truth or no eligible rows yields unavailable, not zero recall |
| E3.12 Common settled coverage | Warm-up and priming rows excluded from source and recipe agreement |
| E3.13 Symmetric CAR | Source stream unchanged while detections disappear in an ideal equal-gain case |
| E3.14 Derivative provenance | Export group members, recipe, signed thresholds, source availability, tolerance and agreement IDs without altering the source session |


## Extracellular waveform extraction and spatial signatures

This analysis characterises the **processed** extracellular signal produced by a declared recipe. It does not retrieve the original neuronal membrane potential, infer the transmembrane current, or assign a neuronal identity to a detection. The distinction between native model events, waveform launches, contact crossings and grouped detections established above remains essential.

### Event-centred multichannel snippets

`WaveformSettings` selects a contiguous range of grouped detections (one-based group numbering) from the analysis result. Each selected group is anchored at its first accepted contact crossing, not at the minimum of any individual contact or at the source spike time. Extract all four processed contact signals in E1–E4 order, even when a subset of contacts was used for detection. A common time origin preserves intercontact timing and polarity relationships.

For nominal model rate $f_s$ in Hz, requested pre-event and post-event durations $T_{\mathrm{pre}}$ and $T_{\mathrm{post}}$ in ms become integer sample counts by half-up rounding:

$$
 n_{\mathrm{pre}}=\left\lfloor T_{\mathrm{pre}}f_s/1000+0.5\right\rfloor,\qquad
 n_{\mathrm{post}}=\left\lfloor T_{\mathrm{post}}f_s/1000+0.5\right\rfloor.
$$

The relative time grid is $1000j/f_s$ ms for integer $j$ from $-n_{\mathrm{pre}}$ through $n_{\mathrm{post}}$ inclusive. With group anchor at accepted sample index $i$, snippet $W_{g,k}[j]=y_k[i+j]$ contains the processed contact voltage at every relative sample. There is no interpolation, extremum realignment, baseline subtraction or amplitude normalisation at extraction. The horizontal axis is nominal model time, not wall-clock acquisition time.

| Setting | Default | Interpretation |
| --- | ---: | --- |
| Pre-event duration | 1 ms | Ten samples at 10 kHz |
| Post-event duration | 2 ms | Twenty samples at 10 kHz |
| First group | 1 | Index in the current ordered detection list |
| Group count | All remaining | Optional positive count, applied before exclusion |
| Individual overlays | 16 | Display subset only; 0–64 supported |

The default window contains 31 samples per contact: ten before, the anchor, and twenty after. The realised sample window is limited to 2–40,000 samples inclusive. Nonfinite or negative durations are rejected; a positive duration that rounds to zero on both sides is also rejected. Report the realised grid when a requested time is not an integer multiple of the sample interval. The selection refers to the current recipe's group list: group number 5 in recipe A need not identify the same physical event as group number 5 in recipe B.

```mermaid
graph TD
    A[Ordered grouped detections] --> B[Select group range]
    B --> C[Anchor each four-contact window]
    C --> D{Complete and settled within one run?}
    D -->|No| E[Record exclusion reason]
    D -->|Yes| F[Accumulate valid snippets]
    F --> G[Mean over all valid selected groups]
    F --> H[Bounded display subset]
```

### Observation boundaries and selection bias

A complete snippet must fit in the processed run identified by the group's segment and epoch, including the requested post-event endpoint. If either endpoint falls outside that run, the exclusion reason is `interval_segment_or_epoch_boundary`. If the window starts before the first settled row, the reason is `filter_warmup`. No partial waveform is padded, truncated or stitched across a boundary. A snippet beginning exactly at the first settled row is eligible, provided all remaining samples fit within the run. The detector's separate priming rule still governs which group anchors can exist.

The group selection is made before these validity checks. Excluded groups are not replaced by later detections to fill a requested count. Report separately the selected group count, valid waveform count, excluded count and displayed overlay count. Longer windows, short epochs and larger warm-up intervals can reduce the valid population even if the detector finds the same events. If no valid snippet remains, the mean is unavailable (`None`), not a waveform consisting of zeros.

### Ensemble mean versus displayed waveforms

For $N$ valid selected groups, the mean waveform at each contact and relative sample is

$$
 \overline{W}_k[j]=\frac{1}{N}\sum_{g=1}^N W_{g,k}[j].
$$

All eligible snippets contribute equally; each has the same complete grid. Unlike imaging cycle averaging, no per-bin contributor count is needed in this finite, complete-window extraction. Changing the maximum number of overlays does not change $N$ or the mean. The individual displayed snippets are chosen at approximately evenly spaced indices in the valid group list (`numpy.linspace` with integer indices), not by amplitude, clustering, random sampling or waveform quality. With zero overlays the mean remains visible if valid snippets exist. A single overlay shows the first valid snippet; it is not necessarily representative of the mean.

The comparison workspace shows the means from recipes A and B and individual overlays from the current recipe B. For long windows the renderer uses reduced sets of plotted points; numerical averages and measurements use the original extracted samples, not the reduced display. No waveform variance, confidence interval or cluster assignment is computed by this extraction routine.

### Spatial amplitude signatures

The four-contact mean peak-to-peak amplitude vector is available through the analysis measurements:

$$
 p_k=\max_j\overline{W}_k[j]-\min_j\overline{W}_k[j],\qquad
 \mathbf p=(p_{E1},p_{E2},p_{E3},p_{E4}).
$$

The quantity is in µV and is the peak-to-peak amplitude **of the ensemble mean**, not the mean of individual peak-to-peak amplitudes. For example, two two-sample snippets `[0, -40]` and `[-40, 0]` µV each have 40 µV peak-to-peak amplitude, while their mean `[-20, -20]` has 0 µV peak-to-peak amplitude. Temporal misalignment or opposite-polarity waveforms can attenuate an average even when individual events remain large. Inspect the individual overlays as well as the mean.

For one isolated fixed template in the unreferenced noiseless coordinate-based model, contact peak-to-peak ratios follow the positive spatial gains, assuming every snippet includes the full extrema. For example, a template with 150 µV peak-to-peak and gains `(1, 0.5, 0.25, 0.1)` gives `(150, 75, 37.5, 15)` µV. Full CAR instead acts on the signed gain vector by subtracting its mean, and the peak-to-peak amplitudes are proportional to the absolute residual gains. Thus the same source may exhibit polarity reversals and different apparent spatial signatures after referencing. Geometry, overlapping sources, noise, filtering and the selection/detection recipe can all alter the measured signature.

For a manual comparison of relative spatial profiles, one may divide each $p_k$ by $\max_k p_k$ when this maximum is positive. This dimensionless vector is an optional derived descriptor, not an implemented waveform normalisation or a spike-sorting algorithm. Retain the original signed traces and absolute amplitudes; the descriptor loses polarity, timing and magnitude information. A zero-amplitude vector has no defined such normalisation.

!!! warning "Not a spike sorter"
    A distinct four-contact amplitude pattern can be a useful teaching cue for identifying different simulated sources. Neither the waveform average nor this amplitude vector establishes unit identity, sorting accuracy, isolation quality, or a morphology-specific extracellular action potential. A mean may combine multiple neuronal sources, noise detections or overlapping waveforms. The current extraction does not perform template clustering, PCA, automated drift correction, or per-unit assignment.

### Comparing waveform averages between recipes

Use the same saved broadband interval, common units and matching temporal windows. Record the reference contacts, detection contacts, polarity, threshold, refractory and grouping parameters, and pre/post window. Changing a detection parameter can change the selected events even when the underlying processed signal does not change. Changing reference or filter can additionally shift the anchor relative to the waveform extrema. Independently computed means can therefore differ because of event selection, alignment or transformation of the signal.

Recipe matching is a separate temporal agreement operation and does not automatically restrict the extracted A and B means to their matched events or the common settled waveform population. When the objective is to compare processing effects on the same events, inspect matched event IDs and both waveform-validity lists and use a common set of complete, settled snippets in a separate controlled analysis. Do not equate group-index ranges or equal valid counts with identical events. The derivative export retains valid event IDs, display IDs, exclusion reasons, relative time grid and mean waveform; it does not contain every individual snippet. Keep the validated source session for reproducibility.

### Waveform regression and teaching checks

The following checks define a practical validation matrix. The existing repository test `tests/test_extracellular_offline_analysis.py` contains a waveform selection/mean/boundary test and measurements tests. An isolated documentation audit additionally exercised the exact `waveform_analysis.py` blob `dccece604ebcdc0eae7932469a9bf002a248e977` with synthetic run/group objects and the audited constants `CONTACTS` and `MAX_ANALYSIS_ROWS`. This is not a full saved-session, detector, GUI or hardware acceptance test.

| Check | Expected behaviour | Audit evidence |
| --- | --- | --- |
| F1.1 Default sample window and rounding | 31 samples at 10 kHz; half-up rounding | Isolated check passed |
| F1.2 Boundary and warm-up rejection | Entire invalid snippet excluded, with reason | Isolated check passed |
| F1.3 Four-contact mean | Exact arithmetic mean of complete selected arrays | Isolated check passed |
| F1.4 Overlay limit | 0, 1, 2 and 64 requested overlays leave the mean and valid IDs unchanged | Isolated check passed |
| F1.5 One-based group selection | Select before rejecting invalid groups; no replacement | Isolated check passed |
| F1.6 No valid groups | Unavailable mean rather than zeros | Isolated check passed |
| F1.7 Warm-up edge | Window beginning exactly at first settled row eligible | Isolated check passed |
| F1.8 Invalid options and cancellation | Reject invalid window/selection/cap; return no result on cancellation | Isolated check passed |
| F1.9 Spatial signature | Isolated full noiseless template follows gains; full CAR follows residual gains | Analytical prediction; practical pending |
| F1.10 Different event populations | A/B means retain independent event lists, even after temporal comparison | Source reviewed; end-to-end practical pending |


## Quantitative signal measurements and spectra

The Measurements and Spectrum tabs quantify the **processed** contact signals of the current recipe B and, when retained, reference recipe A. These are measurements of synthetic extracellular observations, not of an electrode amplifier or tissue. Use the same validated broadband interval for both recipes; changing acquisition geometry or noise between captures does not isolate a processing effect.

### Common settled observation blocks

`settled_blocks` in `analysis_measurements.py` uses the runs produced by offline processing. When A is present, the two analyses must have corresponding run boundaries (as enforced by the recipe-comparison workflow). For each run, skip the larger of the A and B warm-up row counts. With B only, skip B's warm-up. A run with no remaining samples is not a measurement block. Ordinary contiguous file chunks are already joined by offline processing; scientific boundaries remain separate.

The first settled sample can contribute to RMS and spectral measurements. This differs from threshold crossing eligibility, which additionally requires a preceding eligible sample. No samples are inserted across gaps, clock changes, epoch boundaries or filter resets.

### Baseline RMS

Enter a baseline start **accepted-row index** and a sample count in the Measurements tab. The GUI requires at least two samples within the analysed interval. The requested half-open interval `[start, start + count)` must fit wholly inside one common settled block. For example, start 1200 and count 500 means rows 1200 through 1699, or 50 ms of nominal samples at 10 kHz. These indices are not timestamps or hardware packet ordinals.

Choose a quiet region by inspecting the traces first. No automatic exclusion of spikes, artefacts or drift is applied. If the range is missing or invalid, or overlaps a gap or warm-up, baseline RMS is unavailable; the waveform measurements remain independent of this baseline selection. The table displays unavailable values as a dash, not a measured zero.

For contact $k$ with $N$ selected processed samples $v_{i,k}$ in µV,

$$
\mathrm{RMS}_k=\sqrt{\frac{1}{N}\sum_{i=1}^{N}v_{i,k}^2}.
$$

The mean is **not** subtracted. With population variance defined using denominator $N$,

$$
\mathrm{RMS}_k^2=\sigma_k^2+\bar v_k^2.
$$

A zero-mean sinusoid of 10 µV peak over complete periods has RMS $10/\sqrt{2}\approx7.07$ µV. Adding a 20 µV DC offset raises RMS to $\sqrt{450}\approx21.21$ µV while leaving the population standard deviation unchanged. RMS is a noise proxy only when the chosen window is representative of noise and the contribution from baseline offset and physiological signal is understood.

The table also reports peak-to-peak amplitude of each recipe's **mean waveform**, in µV, and the count of valid waveforms in that mean (see the waveform analysis section above). These counts need not be equal across recipes; the amplitude statistic does not use the quiet RMS interval. No mean waveform means unavailable peak-to-peak amplitude, not zero amplitude.

### Power spectral density (PSD)

Select E1, E2, E3 or E4 in the Spectrum tab. The algorithm chooses the longest single common settled block, using the first such block on a length tie. It does not use the quiet baseline range and does not concatenate shorter runs. At least half a second of nominal model samples is required (5,000 rows at 10 kHz); otherwise the spectrum is unavailable, even if the total duration across runs is longer. The GUI reports the first and last included accepted-row indices and the frequency-bin spacing. The initial visible frequency range is 0–200 Hz; wider bands can be inspected with the plot controls.

The actual call is `scipy.signal.periodogram(signal, fs=rate, window="hann")`. SciPy's defaults give constant detrending (subtracting the sample mean before windowing), a one-sided density for real-valued data, and an FFT length equal to the block length. There is no zero padding, overlapping-window averaging or Welch estimation. The frequency axis is in Hz of **model time**, not wall-clock acquisition throughput; density is in µV²/Hz, not µV or µV² per bin.

For $N$ samples and nominal rate $f_s$, let $w_n$ be the periodic Hann window and $u_n=v_n-\bar v$. The two-sided density before folding is

$$
P_j=\frac{|\sum_{n=0}^{N-1}w_n u_n e^{-2\pi ijn/N}|^2}{f_s\sum_{n=0}^{N-1}w_n^2}.
$$

For the returned one-sided spectrum, positive-frequency bins are doubled to include their negative-frequency partners, except DC and the Nyquist bin when $N$ is even. This is a window-energy-normalised estimate. Constant detrending before windowing does not guarantee a zero DC bin for every nonconstant signal. The discrete density integral $\sum_j P_j\,\Delta f$ corresponds to the window-weighted mean square of the detrended data; it is not in general identical to the unwindowed baseline RMS squared.

The FFT-bin spacing is $\Delta f=f_s/N$. It is a grid spacing, not a guarantee of resolving two nearby sinusoids. The Hann window reduces spectral leakage compared with a rectangular window but broadens spectral peaks; its equivalent noise bandwidth is approximately 1.5 bins. A single periodogram can have high statistical variance, especially for noise.

| Common settled samples at 10 kHz | Nominal duration | Bin spacing |
| ---: | ---: | ---: |
| 5,000 | 0.5 s | 2 Hz |
| 10,000 | 1 s | 1 Hz |
| 20,000 | 2 s | 0.5 Hz |
| 40,000 | 4 s | 0.25 Hz |

The last row is the maximum offline analysis interval, attainable only when it is a single fully settled block without a warm-up exclusion. Nyquist is 5,000 Hz at the nominal 10 kHz rate. Longer wall-clock acquisition at a slower board speed does not improve the frequency spacing for the same number of model samples.

### Interpreting power and processing effects

For an ideal 50 Hz sinusoid of 10 µV peak, a sufficiently long coherent observation gives a spectral peak at 50 Hz and integrated one-sided power of 50 µV². Halving the signal amplitude halves its RMS and reduces its PSD by a factor of four (approximately −6.02 dB in power). Peak density alone is dependent on window and bin spacing; integrate the relevant frequency band or compare spectra on the same grid when quantifying suppression of interference. Band-integrated power and decibel ratios are optional derived measurements, not dedicated controls in the audited workspace.

For a linear filter in settled conditions, the expected output PSD is the input PSD multiplied by the squared magnitude of the transfer function. In a finite record, filter transients, window leakage and the particular noise realisation affect the estimate. A notch attenuates a narrow region around its design frequency, whereas a bandpass attenuates both low and high frequencies. Unequal hum pickup need not cancel under CAR. A low RMS or reduced spike-band power may reflect cancellation of the neural waveform, not improved detection.

A useful controlled practical is to capture a single broadband interval with fixed geometry, neuronal input and interference. Compare A (unreferenced, no temporal filters) with B after changing only the reference or filter. Choose a quiet common settled baseline, inspect all four mean-waveform peak-to-peak values and counts, and examine the selected contact's PSD. Repeat with equal and unequal pickup. Ensure that the longest settled block remains at least 0.5 model seconds; particularly slow filters can consume much of a short recording. Compare source-event agreement separately, rather than choosing a recipe only because its RMS is low.

### Measurement provenance and export limitations

The analysis derivative JSON includes `measurements` when supplied by the GUI exporter: `baseline_interval`, `baseline_available`, and recipe-specific `baseline_rms_uV`, `mean_waveform_peak_to_peak_uV` and `waveform_count`. The interval is half-open and the amplitude arrays use E1–E4 order. Missing quantities remain null. The export also preserves the recipe and run metadata; it does not contain the individual spectral frequency and density arrays, the selected spectrum contact or an explicit spectral block record. Preserve the source session and note the contact and displayed row bounds, and recompute the periodogram with the same algorithm and numerical environment for reproducibility. A spectrum screenshot is not a numerical PSD export.

### Numerical checks for D6F.2

The following checks were executed on the exact `analysis_measurements.py` Git blob `052c60e5d0604273fad1472fb0aa1d666f75a9a5` using synthetic four-contact run objects and SciPy 1.17.0. These isolated checks exercise the numerical functions, not the GUI, session reader or hardware. The existing `tests/test_extracellular_offline_analysis.py` also contains a common-settled-rows measurement and spectrum test; the full repository suite was not executed in this audit.

| Check | Expected behaviour | Audit evidence |
| --- | --- | --- |
| F2.1 RMS and DC offset | 10 µV sinusoid: 7.07 µV RMS; with 20 µV offset: 21.21 µV | Passed |
| F2.2 Common baseline | Both recipes use the requested rows after the longer warm-up | Passed |
| F2.3 Baseline unavailable | Missing baseline, warm-up overlap or cross-boundary interval yields no RMS | Passed |
| F2.4 Mean waveform amplitude | Peak-to-peak of mean and valid waveform count retained | Passed |
| F2.5 Spectral peak and spacing | 50 Hz tone; spacing equals rate divided by actual settled length | Passed |
| F2.6 Density scaling | Halving amplitude quarters PSD; coherent tone integrates to 50 µV² | Passed |
| F2.7 Minimum duration | 4,999 samples rejected, 5,000 accepted at 10 kHz | Passed |
| F2.8 Discontinuous short blocks | No concatenation to reach minimum duration | Passed |
| F2.9 Longest settled block | Longest block selected; B-only spectrum has no A array | Passed |
| F2.10 Export provenance | Baseline metrics retained; spectral arrays not exported | Source reviewed; GUI practical pending |


## Reproducible A/B recipe comparison and derivative exports

The offline comparison is a controlled intervention on the observation and analysis pipeline. It does not rerun the neuronal model, alter the probe geometry or generate another noise realisation. Both recipes must operate on the same validated synthetic broadband samples. The saved live processed stream is a historical observation, not the input for a new recipe. See [Recording schemas and provenance](csv-format.md) for the session contract.

### Establishing a controlled comparison

1. Open a complete versioned `.spikeling` session in Recording (or explicitly inspect the validated prefix of a recovered session). Keep its complete directory intact. Select a half-open interval of 1–40,000 accepted rows. Legacy processed CSV cannot supply missing pre-reference broadband.
2. In Analysis, set reference, notch, bandpass, detection polarity, contacts, threshold, refractory and grouping windows, and waveform selection. Run B. Inspect its actual applied recipe, run boundaries, settling exclusions and detection counts.
3. Save completed B as baseline A. A retains that result rather than being recomputed from edited controls. Change one parameter (for example CAR instead of no reference), and run B again. A is dashed and B solid in the comparison plots; the individual waveform overlays are from B.
4. Review the changed-settings list, common-coverage event agreement and independent waveform populations. Choose a quiet baseline entirely within one common settled block for RMS. For PSD, note the selected contact and the longest common settled block reported in Spectrum.
5. Set the temporal matching tolerance and, if needed, choose a source-event stream. These settings change agreement calculations, not the underlying processed waveforms or detection recipe. Use the same tolerance when comparing alternatives; unavailable native reference evidence is not a zero-event result.
6. Export a new analysis JSON outside the original session. Record the GUI commit/release and numerical dependency versions, the experimental question, the reason for selecting the interval and the interpretation of the results. Preserve earlier exports.

A change to the recording or interval clears both results. A recipe edit marks the current result dirty: the plots can still show the last completed run, but it is not a result of the edited settings until Run B succeeds. Editing agreement settings invalidates agreement and requires recalculation; selecting a different source can trigger this automatically. The GUI only enables export for a completed current result with current agreement settings and no active job. Asynchronous worker results are accepted by generation, so outdated computations should not replace a more recent selection. These are source-reviewed behaviours, not newly executed GUI acceptance tests.

### Input identity and analysis identity

`offline_analysis.py` defines two distinct identifiers. `Analysis.identity` is the input identity tuple `(capture_id, acquisition_id, start, stop, samples_sha256)`. `samples_sha256` is the SHA-256 of the selected broadband voltage rows in E1–E4 order, converted to little-endian float64 and hashed as C-order bytes, concatenating the selected chunks in reader order. It is not the digest of the complete manifest, directory, source events, live processed stream or every file. The validated session reader supplies the scientific boundaries and checks stored session integrity separately.

The `Analysis.id` digest identifies the recipe-specific analysis. Its construction is equivalent to the following code, with `recipe` a `Recipe` dataclass and `runs` the actual processed runs:

```python
from dataclasses import asdict
from hashlib import sha256
import json

boundaries = tuple(
    (r.first, r.end, r.segment, r.epoch, r.tick, r.clock)
    for r in runs
)
identity_payload = (
    "spikeling-extracellular-offline-v2",
    capture_id, acquisition_id, start, stop,
    samples_sha256, boundaries, asdict(recipe),
)
encoded = json.dumps(
    identity_payload, sort_keys=True, separators=(",", ":"),
    ensure_ascii=False, allow_nan=False,
).encode("utf-8")
analysis_id = sha256(encoded).hexdigest()
```

This illustrative reconstruction assumes ordinary JSON-compatible primitive values; the repository's `recording_schema.canonical` additionally supports UUIDs, NumPy scalars and dataclasses. Run boundaries are ordered and each run end is exclusive. The full recipe includes processing, detector and waveform settings, including the number of displayed snippets. Two analyses can therefore have different IDs even when only the overlay count changed and their numerical means and detections are equivalent. Group IDs incorporate the analysis ID, segment, epoch and first crossing's accepted-row index; match groups using the declared comparison, not equality of recipe-specific group IDs.

The matching tolerance, selected reference-evidence stream, quiet baseline, and spectrum contact are not members of `Recipe` and are not encoded in the analysis ID. Preserve these separately. The algorithm identifier is not a cryptographic digest of the implementation, nor does the ID include dependency versions or every session metadata field. An identical ID is not a guarantee of bitwise identical numerical outputs on another platform or scientific validity. Retain the exact source session, version and environment as well.

### Common observation coverage and event agreement

The A/B matcher checks both input identities and exact ordered run boundaries before comparing events. Within each corresponding run starting at accepted index `s`, eligible group anchors begin at `s + max(warmup_A, warmup_B) + 1`. The extra row primes the crossing detector. For a run starting at 1000 with A warm-up 0 and B warm-up 100, both compared event populations begin at 1101; an A event at 1099 is outside common exposure, not A-only. RMS and PSD can use the first settled row (1100 in this example) because they do not require a previous sample for a crossing. A completely consumed run contributes no eligible events.

The ordered temporal matcher described above maximises one-to-one match count, then minimises absolute tick error within the declared tolerance and segment/epoch. Report raw counts and common-coverage counts separately:

| Example | A | B |
| --- | ---: | ---: |
| All grouped detections | 12 | 9 |
| Excluded before common crossing coverage | 2 | 0 |
| Eligible detections | 10 | 9 |
| Matched pairs (same eight pairs) | 8 | 8 |
| A-only or B-only detections | 2 | 1 |

These are hypothetical internally consistent counts, not a measured result. A-only and B-only indicate recipe disagreement, not automatically true/false positives. The B-only source comparison is a separate calculation with its own eligible mask, evidence stream and ambiguity count. Partial native evidence can leave detections from other sources unmatched. Neither temporal agreement nor the lowest RMS establishes a unique neuronal identity or a universally optimal recipe. The A/B waveform means still use each recipe's own valid selected groups, not only the matched groups.

### Derivative JSON contract

The export format is `spikeling.extracellular.analysis` with algorithm `spikeling-extracellular-offline-v2`. The file is a derived analysis, not a replacement session or a complete dump of the processed signal. The following fields are emitted at the audited revision:

| Field | Contents |
| --- | --- |
| `format`, `algorithm` | Format discriminator and analysis algorithm identifier |
| `capture_id`, `acquisition_id`, `accepted_interval` | Input identifiers and half-open accepted-row range |
| `recovered_prefix` | Whether the reader used a recovered validated prefix |
| `source_stage`, `broadband_sha256` | Pre-reference synthetic broadband stage and selected voltage-byte digest |
| `channels`, `voltage_unit`, `model_rate_hz` | E1–E4, µV, nominal model Hz |
| `recorded_live_initial_state`, `filter` | Recorded live initial-state description and offline filter convention (causal, zero state, reset policy, prototype order, notch Q and warm-up rule) |
| `analysis_b` | Current recipe, its ID, runs, all groups and waveform summary |
| `analysis_a` | Reference analysis, present when A/B comparison is exported |
| `matching_tolerance_ms`, `comparison` | A/B match tolerance, matched ID pairs, left-only/right-only/ambiguous-right IDs and `warmup_only_a` / `warmup_only_b` counts |
| `source_comparison` | Optional B/source evidence stream, availability, tolerance, eligible rows, excluded detections, source event records and agreement (or null) |
| `measurements` | Optional quiet baseline interval and availability, per-recipe RMS, mean-waveform peak-to-peak and valid waveform count |

Each `analysis_a` or `analysis_b` contains `id`, `recipe`, `excluded_warmup_rows`, `runs`, `groups` and `waveforms`. Run records store `start`, `stop`, `segment`, `epoch`, `first_tick`, `clock` and `warmup`. Group records contain an ID, accepted sample index, model tick, time, segment/epoch and all member crossings with contact, signed threshold, provenance and recipe ID. Waveform records include `event_ids`, `displayed_ids`, `excluded`, `time_ms` and `mean_uV` (time rows by four contacts, or null). The number of valid waveform IDs is the averaging count; the display IDs are a subset, not the averaging population. Exclusion pairs contain the group ID and reason. The export does not explicitly store `selected_count`, but valid and excluded lists describe the selected outcomes.

The `filter` object describes the algorithm conventions even when the selected recipe bypasses filtering; the actual enabled filters are declared in `recipe.processing`. The export is canonical UTF-8 JSON with finite numeric values and null for unavailable quantities. The writer resolves the destination, rejects destinations inside the source session directory and opens the destination in exclusive-create mode (`xb`), so an existing export cannot be overwritten. It does not stage and atomically publish a temporary export: an interruption or write failure can leave an incomplete derivative. Check that the JSON parses before archiving it, and use a new filename if repeating a failed export.

The derivative contains no complete offline processed sample arrays, full individual waveform snippets, spectral frequency/PSD arrays, selected spectrum contact or explicit spectral block record. It also does not contain a complete source file inventory or environment lockfile. Store the original versioned session alongside the derivative in an experiment directory, and preserve the source manifest and all referenced files. Recompute the numerical arrays from broadband with the recorded recipe rather than treating a screenshot or a JSON summary as raw data.

### Suggested reproducibility record

Keep the following in the experiment notes: source session name and capture/acquisition IDs; accepted interval and broadband digest; GUI commit and Python/NumPy/SciPy versions; source type, model-time and continuity caveats; A/B IDs and settings; matching tolerance and source availability; baseline bounds, spectrum contact and displayed row bounds; counts and exclusions; scientific question, expected outcome and deviations. For a recovered session note the validated prefix and stop reason. Use unique export names that identify the experiment and analysis revision, rather than overwriting earlier results. The native source stream may be intentionally withheld during teaching; record whether it was revealed before publishing an agreement result.

A practical experiment is to use the equidistant-source fixture described earlier with no added noise. Pin the unreferenced, unfiltered recipe as A, apply only full CAR to B, and inspect broadband, the four processed traces, raw and common-exposure counts, and waveform availability. A vanishing B trace is predicted by the spatial cancellation model; it does not mean the underlying neuron stopped firing. Retain both IDs, the common input digest, source agreement and derivative export. The existing `phase2_practical.py` provides an executable fixture for this specific cancellation experiment, but it was not rerun for D6F.3.

### Reproducibility acceptance matrix

The following checks are proposed for end-to-end verification with a validated session. They are grounded in the reviewed implementation; they are not newly executed GUI results. The existing `tests/test_extracellular_offline_analysis.py` covers independent recipe exports, provenance and temporal matching.

| Check | Expected behaviour |
| --- | --- |
| F3.1 Repeat identical recipe | Same input tuple and analysis ID, equivalent numerical results in the same environment |
| F3.2 Change only reference | Same broadband digest, distinct recipe ID, independent processed results |
| F3.3 Change overlay cap | ID changes; valid group anchors and numerical mean unchanged |
| F3.4 Change selected interval | A/B reset in GUI; direct comparison of distinct input identities rejected |
| F3.5 Boundary mismatch | Direct comparison rejects differing ordered run boundaries |
| F3.6 Unequal settling | Events before common crossing eligibility counted as warm-up exclusions, not unmatched |
| F3.7 Tolerance/source change | Same analysis IDs; agreement and source provenance updated separately |
| F3.8 Export B alone | B and supplied measurements present; A/B comparison absent |
| F3.9 Export A/B and source agreement | Both recipes, run boundaries, group IDs, agreement and eligible-row counts retained |
| F3.10 Missing native truth | Native comparison unavailable rather than a zero-event ground-truth result |
| F3.11 Immutable source and output names | Source-directory destinations and existing derivative paths rejected; original session hashes unchanged |
| F3.12 Regenerate derived arrays | Re-run from validated session with same recipe, environment and measurement choices; compare IDs, values and counts |


## Related documentation and implementation

See [Extracellular recording simulation](../user-guide/extracellular-simulation.md), [Data analysis](index.md), [Recording and export](../user-guide/recording-and-export.md) and the [extracellular recording curriculum](../teaching-hub/modules/extracellular-recording.md).

Implementation references: [extracellular source directory at 2f6d4c7](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular), particularly `scope.py` (launch, template, projection, epochs and noise), `acquisition.py`, `input_adapters.py`, `recording_schema.py`, `session_writer.py`, `spatial_bank.py` and `phase2_practical.py`. Offline referencing and filtering are implemented in `offline_processing.py`; `offline_analysis.py` orchestrates recipe identity, comparison and derivative export. Detection is implemented in `offline_detection.py`; ordered event matching is implemented in `analysis_comparison.py`. Waveform extraction is implemented in `waveform_analysis.py`; `analysis_measurements.py` computes peak-to-peak of the mean waveform and other signal measurements. `analysis_page.py` controls selection, presentation and export. The quantitative measurement and spectrum functions are described above. Reproducible A/B recipe exports are described above. See [Python quickstart](python-quickstart.md) for general external analysis workflows.
