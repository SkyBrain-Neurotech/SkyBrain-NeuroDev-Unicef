# NeuroDev Biomarker Definitions

> **Version 1.0** · 2026-05-18
>
> This document defines, with formulas and citations, the five biomarkers produced by the
> NeuroDev preschool screening protocol. The reference implementation in this repository is
> the authoritative computational expression of these definitions.

---

## Notation

| Symbol | Meaning |
| --- | --- |
| `x[n]` | discrete-time EEG signal, n = 0..N-1, sample rate fs |
| `Px(f)` | power spectral density of channel x, units μV²/Hz |
| `BP(c, lo, hi)` | band power on channel c between lo and hi Hz: ∫ Px(f) df |
| `BP_total(c)` | total band power on channel c between 1 and 50 Hz |
| `rel(c, lo, hi)` | relative band power: BP(c, lo, hi) / BP_total(c) |

## Standard frequency bands (pediatric adjustment)

Adult EEG band boundaries are too wide for children — alpha peaks slower (around 7–9 Hz at
age 3 instead of 10 Hz in adults), and the theta/alpha boundary shifts with age. The
protocol uses **age-adjusted** boundaries, with the iAPF computed first and used to anchor
the alpha band:

| Band | Adult range | Pediatric range used here |
| --- | --- | --- |
| Delta (δ) | 1–4 Hz | 1–4 Hz |
| Theta (θ) | 4–8 Hz | 4–(iAPF − 2) Hz |
| Alpha (α) | 8–13 Hz | (iAPF − 2)–(iAPF + 2) Hz |
| Beta (β) | 13–30 Hz | (iAPF + 2)–30 Hz |
| Gamma (γ) | 30–50 Hz | 30–50 Hz |

If iAPF cannot be reliably estimated (see §1 below), the implementation falls back to a
fixed pediatric default: alpha = 7–10 Hz, theta = 4–7 Hz, beta = 10–30 Hz.

The pediatric adjustment is supported by developmental EEG literature; see references at
the end.

---

## 1. Individual Alpha Peak Frequency (iAPF)

### Definition

The frequency, in Hz, at which the alpha rhythm reaches its maximum power, averaged across
occipital channels.

### Formula

```
For each occipital channel c in {O1, O2}:
    Pc(f) = PSD of c via Welch's method
            (2-second Hann windows, 50% overlap)
    fc*    = argmax over f in [5, 14] Hz of Pc(f)

iAPF = median(fc*) across occipital channels

If the dominant peak fails the SNR check below, iAPF is reported as null.
```

### Quality check

A peak is accepted only if:

- The power at fc* is at least **1.5×** the mean power across [5, 14] Hz on the same channel
- The peak is at least **2 standard deviations** above the local noise floor
- At least one occipital channel produces an accepted peak

### Valid range

`iAPF ∈ [5.0, 14.0] Hz`. Below 5 Hz or above 14 Hz, the result is treated as a measurement
failure for a preschool child.

### Why it matters

iAPF is a robust developmental marker. In typical development, iAPF increases monotonically
from roughly 6–7 Hz at age 3 to 9–10 Hz at age 6, and continues to climb into adolescence.
Persistently low iAPF for age, or stagnant iAPF over months, is associated with cognitive
delay and environmental stress.

### References

- Klimesch, W. (1999). *EEG alpha and theta oscillations reflect cognitive and memory
  performance: a review and analysis.* Brain Research Reviews, 29(2–3), 169–195.
- Marshall, P. J., Bar-Haim, Y., & Fox, N. A. (2002). *Development of the EEG from 5 months
  to 4 years of age.* Clinical Neurophysiology, 113(8), 1199–1208.
- Cragg, L., Kovacevic, N., McIntosh, A. R., et al. (2011). *Maturation of EEG power
  spectra in early adolescence: a longitudinal study.* Developmental Science, 14(5),
  935–943.

---

## 2. Cognitive Load

### Definition

A scaled theta-to-beta ratio averaged across frontal-temporal channels, mapped to 0–100.

### Formula

```
For each temporal channel c in {T3, T4}:
    θc = BP(c, 4, iAPF − 2)         # pediatric theta
    βc = BP(c, iAPF + 2, 30)        # pediatric beta
    ratio_c = θc / βc

raw_ratio = mean(ratio_c) across temporal channels

# Scale to 0–100 using a clipped log mapping calibrated on
# preschool population norms.
cognitive_load = clip(50 + 20 * log10(raw_ratio / ratio_ref), 0, 100)

# ratio_ref is the median theta/beta ratio in the reference
# preschool cohort. Default: ratio_ref = 2.0.
```

### Interpretation

| Score | Meaning |
| --- | --- |
| < 30 | Under-engaged — child is not mentally active |
| 30–60 | Optimal range for learning |
| 60–80 | Elevated load — task may be too demanding |
| > 80 | Overload — break recommended |

### Why theta/beta?

The theta/beta ratio is one of the most-studied EEG indices of cognitive engagement and
attention. Elevated theta/beta is associated with reduced sustained attention; low
theta/beta with vigilance and active task engagement.

### References

- Putman, P., Verkuil, B., Arias-Garcia, E., Pantazi, I., & van Schie, C. (2014). *EEG
  theta/beta ratio as a potential biomarker for attentional control and resilience against
  deleterious effects of stress on attention.* Cognitive, Affective, & Behavioral
  Neuroscience, 14(2), 782–791.
- Snyder, S. M., & Hall, J. R. (2006). *A meta-analysis of quantitative EEG power
  associated with attention-deficit hyperactivity disorder.* Journal of Clinical
  Neurophysiology, 23(5), 440–455.
- van Son, D., De Blasio, F. M., Fogarty, J. S., et al. (2019). *Frontal EEG theta/beta
  ratio during mind wandering episodes.* Biological Psychology, 140, 19–27.

---

## 3. Stress Index

### Definition

A scaled beta-to-alpha ratio averaged across temporal channels, mapped to 0–100.

### Formula

```
For each temporal channel c in {T3, T4}:
    αc = BP(c, iAPF − 2, iAPF + 2)
    βc = BP(c, iAPF + 2, 30)
    ratio_c = βc / αc

raw_ratio = mean(ratio_c) across temporal channels

stress_index = clip(50 + 25 * log10(raw_ratio / ratio_ref), 0, 100)

# Default ratio_ref = 1.0 for pediatric population.
```

### Interpretation

| Score | Meaning |
| --- | --- |
| < 30 | Calm, low arousal |
| 30–60 | Normal alertness |
| 60–80 | Elevated stress / hyperarousal |
| > 80 | Acute stress — break recommended |

### Why beta/alpha?

Beta power increases with arousal, vigilance, and sympathetic activation. Alpha power
decreases ("alpha desynchronization") under cognitive or emotional stress. Their ratio is a
sensitive, well-validated marker of acute stress states.

### References

- Tran, Y., Craig, A., Boord, P., & Craig, D. (2004). *Using independent component analysis
  to remove artifact from electroencephalographic measured during stuttered speech.*
  Medical & Biological Engineering & Computing, 42(5), 627–633.
- Al-Shargie, F., Tang, T. B., & Kiguchi, M. (2017). *Assessment of mental stress effects
  on prefrontal cortical activities using canonical correlation analysis: an fNIRS-EEG
  study.* Biomedical Optics Express, 8(5), 2583–2598.
- Subhani, A. R., Mumtaz, W., Saad, M. N. M., et al. (2017). *Machine learning framework
  for the detection of mental stress at multiple levels.* IEEE Access, 5, 13545–13556.

---

## 4. Relaxation

### Definition

Relative occipital alpha power, mapped to 0–100.

### Formula

```
For each occipital channel c in {O1, O2}:
    rel_α_c = BP(c, iAPF − 2, iAPF + 2) / BP_total(c)

relaxation_raw = mean(rel_α_c) across occipital channels

# rel_α in preschool children typically ranges 0.10–0.45 at rest.
# Map linearly to 0–100 with clipping:
relaxation = clip((relaxation_raw - 0.05) / (0.45 - 0.05) * 100, 0, 100)
```

### Interpretation

| Score | Meaning |
| --- | --- |
| < 30 | Very low alpha — agitated, hyperaroused, or noisy signal |
| 30–60 | Active engagement |
| 60–85 | Relaxed-but-alert (ideal pre-learning state) |
| > 85 | Drowsy — about to disengage |

### Why occipital alpha?

The dominant occipital alpha rhythm (8–13 Hz in adults, 7–10 Hz in young children) is the
clearest signature of a calm, alert resting state. It diminishes with eye opening, mental
effort, and arousal — making relative alpha a clean inverse marker of stress/effort.

### References

- Klimesch, W. (1999). *EEG alpha and theta oscillations reflect cognitive and memory
  performance: a review and analysis.* Brain Research Reviews, 29(2–3), 169–195.
- Niedermeyer, E. (1997). *Alpha rhythms as physiological and abnormal phenomena.*
  International Journal of Psychophysiology, 26(1–3), 31–49.

---

## 5. Preparedness Score (composite)

### Definition

A single 0–100 readiness-for-learning score, computed from the four upstream biomarkers
using a weighted formula.

### Formula

```
preparedness = clip(
      0.20 * iAPF_score(iAPF, age)
    + 0.25 * relaxation
    + 0.25 * (100 - cognitive_load_deviation)
    + 0.20 * (100 - stress_index)
    + 0.10 * qc_factor,
    0, 100
)

where:
    iAPF_score(iAPF, age) maps measured iAPF against the age-norm
        (95% wide confidence band) to a 0–100 score.

    cognitive_load_deviation = |cognitive_load - 45|
        (peak performance is around the middle of the load scale;
         too low = disengaged, too high = overloaded)

    qc_factor = 100 if all QC criteria pass, else 60
        (so a session that fails QC can never exceed ~94)
```

### Verdict mapping

| Score | Verdict |
| --- | --- |
| 85–100 | "Ready to Learn!" |
| 70–84 | "Good to Go" |
| 55–69 | "Let's Take It Easy" |
| 0–54 | "Time for a Break" |

These thresholds were chosen for interpretability, not derived from a clinical cutoff. They
should be re-validated for each local cohort.

### Why a composite?

Each upstream biomarker is informative but noisy at the individual-session level. The
composite is more stable, easier to communicate to non-technical operators, and easier to
trend longitudinally. **The four upstream biomarkers MUST still be stored** — researchers
will want to inspect them individually.

---

## Implementation notes

### Spectral estimation

Use **Welch's method** with a Hann window. Recommended parameters for 250 Hz, 60-second
recordings:

- Segment length: 500 samples (2 seconds)
- Overlap: 50%
- Detrend: linear, per segment
- FFT length: next power of 2 ≥ segment length (512)

This yields a frequency resolution of ~0.5 Hz, which is adequate for iAPF estimation in
the 5–14 Hz range.

### Artifact rejection (minimum)

Reject any 2-second segment where:

- Peak-to-peak amplitude on any channel exceeds 200 μV
- More than 10% of samples saturate at the device's ADC limit
- The segment contains a flat-line region ≥ 200 ms

After rejection, recompute the spectrum on the surviving segments. A session needs ≥ 60% of
segments surviving to be QC-pass.

The reference implementation uses these minimum criteria. Production systems can layer in
ICA or ASR for higher fidelity — see SkyBrain's commercial SDK for one approach.

### Pediatric age norms for iAPF

Implementers should accumulate their own local cohort norms over time. As a starting
default, use this linear model derived from the developmental EEG literature
(Marshall et al. 2002; Cragg et al. 2011; Miskovic et al. 2015):

```
mean_iAPF(age_years) ≈ 6.0 + 0.6 * age_years
std_iAPF             ≈ 0.8 Hz
```

So at age 4, the mean predicted iAPF is ~8.4 Hz, with most healthy children in the range
6.8–10.0 Hz.

### Additional references

- Miskovic, V., Ma, X., Chou, C.-A., Fan, M., Owens, M., Sayama, H., & Gibb, B. E. (2015).
  *Developmental changes in spontaneous electrocortical activity and network organization
  from early to late childhood.* NeuroImage, 118, 237–247.
- Saby, J. N., & Marshall, P. J. (2012). *The utility of EEG band power analysis in the
  study of infancy and early childhood.* Developmental Neuropsychology, 37(3), 253–273.

---

## Open questions for the community

These are areas where the blueprint is deliberately conservative and would benefit from
community validation:

1. **iAPF lower bound.** The 5 Hz floor is permissive. In a high-quality clinical setting,
   3-year-olds can show iAPF < 6 Hz; with 4-channel consumer EEG we cannot reliably
   distinguish those from drowsy theta.
2. **Composite weights.** The 0.20/0.25/0.25/0.20/0.10 weighting in the preparedness score
   is a working default. A cohort study would let us learn these weights against an
   external readiness ground truth (teacher rating, task performance).
3. **Stress index reference ratio.** ratio_ref = 1.0 is reasonable globally but probably
   needs regional calibration.

Pull requests and issues on these topics are welcome.
