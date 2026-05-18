# NeuroDev Preschool Screening Protocol

> **Version 1.0** · 2026-05-18 · Status: Open for implementer review
>
> *This document specifies the standardized procedure for collecting and analyzing EEG
> from preschool children (ages 3–6) to assess cognitive readiness for learning activities.*

---

## 1. Scope and intended use

This protocol is designed for:

- **Setting**: preschools, anganwadis, early-childhood centers, climate-resilience programs
- **Age range**: 3.0–6.0 years
- **Operator**: trained teacher or community health worker (not a clinician)
- **Duration**: ≤ 2 minutes of EEG per child per session
- **Purpose**: pre-activity readiness assessment + longitudinal exposure monitoring

This protocol is **not** a diagnostic tool. Outputs are educational/operational signals, not
medical findings. Any output suggesting clinical concern should be referred to a qualified
pediatrician.

---

## 2. Hardware requirements

The blueprint is hardware-agnostic. Any consumer EEG device with the following minimum
specifications is acceptable:

| Specification | Minimum | Recommended |
| --- | --- | --- |
| Channels | 4 | 4–8 |
| Channel locations | T3, T4, O1, O2 (10–20 system) | T3, T4, O1, O2, optionally Fp1, Fp2 |
| Sampling rate | 250 Hz | 250–500 Hz |
| Reference | linked mastoid or single A1/A2 | linked mastoid |
| Resolution | ≥ 16-bit | 24-bit |
| Wireless | yes (BLE preferred) | BLE, latency < 100 ms |
| Battery life | ≥ 60 minutes | ≥ 4 hours |
| Comfort | child-sized headband, no gel | dry electrodes, no gel |

Verified hardware (community-tested with this protocol):

- **BrainBit Flex / BrainBit Smart** — the reference device for SkyBrain's commercial product
- **OpenBCI Cyton + Ultracortex** — full open-source stack
- **InteraXon Muse 2 / S** — needs T3/T4 → TP9/TP10 substitution (see §3.3)
- **Neurosity Crown** — full coverage, requires age-appropriate fit

Any device exposed through [BrainFlow](https://brainflow.org) can be used; see
`brainflow-example/` in this repository.

---

## 3. Electrode placement

### 3.1 Reference montage

The protocol uses four channels in the international 10–20 system:

```
        Front
          │
   Fp1 ───┼─── Fp2          ← optional (artifact monitoring only)
          │
   T3 ────┼──── T4          ← required (temporal)
          │
   O1 ────┼──── O2          ← required (occipital)
          │
        Back
```

- **T3, T4** capture lateral temporal activity associated with auditory processing and
  emotional regulation — key for attention and stress markers.
- **O1, O2** capture occipital activity dominated by the alpha rhythm — key for iAPF
  (developmental marker) and relaxation.

### 3.2 Placement procedure

1. Seat the child on a low chair facing the operator. A parent or familiar caregiver should
   be visible.
2. Use a measuring tape to find the inion (back of skull) and nasion (bridge of nose).
3. Mark the midline 50% point. O1/O2 sit roughly 10% of nasion–inion distance forward of
   inion, ~3 cm lateral.
4. T3/T4 sit at the midpoint between the preauricular point and the vertex, on each side.
5. Fit the headband or cap, pressing electrodes firmly but not painfully. For children with
   thick hair, part the hair under each electrode.
6. Confirm contact via the device's impedance/resistance indicator. Acceptable threshold:
   < 50 kΩ for dry electrodes (per channel).

### 3.3 Hardware substitutions

If the device offers TP9/TP10 instead of T3/T4 (e.g. Muse 2), use those. The biomarker
formulas in `BIOMARKERS.md` are robust to this substitution for the temporal-based metrics,
but iAPF should still be computed from O1/O2.

---

## 4. Session flow

A complete NeuroDev session is **≤ 4 minutes wall-clock** end-to-end. The recorded EEG
portion is **30–60 seconds** for a readiness check, or up to 5 minutes for a structured
activity session.

```
┌─────────────────────────────────────────────────────────────────┐
│  1. Consent verification        (10s — visual indicator)        │
│  2. Wellness log gating         (15s — three questions)         │
│  3. Device connection           (10–30s — BLE pairing)          │
│  4. Resistance check            (15s — visual feedback)         │
│  5. Session type selection      (5s — operator)                 │
│  6. Recording                   (30s–5min — see §4.6)           │
│  7. Analysis                    (≤ 5s — on-device or backend)   │
│  8. Verdict + routing decision  (5s — display + log)            │
└─────────────────────────────────────────────────────────────────┘
```

### 4.1 Consent verification

The operator must see a green "Active consent" indicator before any recording can begin. If
the child's parent/guardian consent record is missing, expired, or revoked, the session is
blocked. See `CONSENT_FLOW.md` for the full specification.

### 4.2 Wellness log gating

Before any session, the operator answers three quick questions about the child's general
state today:

1. **Sleep** — "Did the child sleep at least 8 hours last night?" (yes / no / unknown)
2. **Food** — "Has the child eaten in the last 3 hours?" (yes / no / unknown)
3. **Mood** — "How is the child's mood right now?" (cheerful / quiet / upset)

These answers are stored alongside the session (see `schema/wellness-log.schema.json`) and
are used as covariates in longitudinal analysis. If the child is **upset** OR has had **no
sleep AND no food**, the recommendation is to skip the session entirely and offer a break.

### 4.3 Device connection

Pair the EEG device over BLE. Confirm streaming by displaying a real-time signal for ~3
seconds. If samples per second drops below 90% of nominal for more than 2 seconds, abort and
retry.

### 4.4 Resistance check

Per-channel resistance is displayed as a color indicator:

- **Green** (< 50 kΩ for dry electrodes / < 10 kΩ for wet): good
- **Yellow** (50–150 kΩ): acceptable, will be flagged in QC
- **Red** (> 150 kΩ): retry placement

A session may proceed with at most one yellow channel. Two or more yellow/red channels →
re-fit the headband.

### 4.5 Session type selection

Six default session types are defined. Implementers may add their own:

| Type | Typical duration | Purpose |
| --- | --- | --- |
| `baseline` | 60 s | Eyes-open rest, no task. Reference state. |
| `learning-session` | 3–10 min | Active instruction (literacy, numeracy) |
| `story-time` | 5–15 min | Passive listening |
| `play-activity` | 5–20 min | Free or guided play |
| `creative-activity` | 5–15 min | Drawing, music, movement |
| `assessment` | 1–3 min | Structured task with a known target |

The **readiness check** is a fixed-duration (60 s) `baseline` recording.

### 4.6 Recording

During recording:

- Operator does not interact unless safety is involved
- Lighting is consistent (no flickering screens directly in front of the child)
- Other adults are quiet
- A simple visual fixation aid (an animated bird, a calm video) is shown for `baseline`
  sessions to reduce blinks

The operator may abort at any time. Aborted sessions < 20 s are discarded; ≥ 20 s are
analyzed with a `partial: true` flag.

### 4.7 Analysis

Analysis runs the pipeline described in `BIOMARKERS.md`:

```
raw EEG → bandpass 1–50 Hz → notch (50/60 Hz) → artifact rejection →
  per-channel FFT (Welch, 2s windows, 50% overlap) → band power →
  five biomarkers
```

This can run on-device (e.g. on the operator's tablet) for the reference implementation, or
in a backend service for production deployments. The reference implementation in this repo
runs offline against a CSV.

### 4.8 Verdict + routing decision

The composite **Preparedness Score** maps to a verdict:

| Score | Verdict | Recommended action |
| --- | --- | --- |
| 85–100 | "Ready to Learn!" | Proceed with planned activity |
| 70–84 | "Good to Go" | Proceed; monitor for fatigue |
| 55–69 | "Let's Take It Easy" | Lower-intensity activity (story, play) |
| 0–54 | "Time for a Break" | Skip instruction; offer break, water, snack |

The verdict is displayed in plain language with a friendly icon. The numeric score is
optional — operators have explicitly requested that scores not be shown to parents in raw
form.

---

## 5. Quality control criteria

A session is marked `qc_passed: true` only if **all** of the following hold:

| Criterion | Threshold |
| --- | --- |
| Effective sampling rate | ≥ 95% of nominal |
| Dropped samples | < 2% of total |
| Per-channel resistance | All green or one yellow channel |
| Artifact-free signal proportion | ≥ 60% after artifact rejection |
| Recording duration | ≥ 20 s |
| All five biomarkers computable | yes |

Sessions that fail QC are stored but excluded from longitudinal aggregates unless
explicitly opted in by the implementer.

---

## 6. Longitudinal aggregation

Single readings are noisy. The protocol's value comes from **trajectories** over weeks
and months. Recommended aggregation:

- **Daily**: mean of all baseline readings that day
- **Weekly**: median of dailies + IQR
- **Monthly**: median + slope (preparedness change per week)

Trajectories should be aligned with **exposure records** (see
`schema/exposure-record.schema.json`):

- Heat index (daily max temperature + humidity)
- PM2.5 (24-hour mean)
- Sleep disruption events
- Illness or absence

This alignment is the core of the UNICEF Climate Ventures thesis: cognitive readiness is
measurably affected by environmental exposure, and EEG is a fast, low-cost biomarker to
quantify that effect at population scale.

---

## 7. Data retention and minimization

- Raw EEG should be retained no longer than 30 days unless explicitly consented for
  research.
- Computed biomarkers (5 numbers per session) may be retained as long as consent is
  active.
- All data must be deletable on parent request within 30 days (see `CONSENT_FLOW.md`).
- No data leaves the country of origin without explicit data-transfer consent.

---

## 8. Operator training

Before using this protocol, an operator should complete:

1. ~30 minutes of guided practice fitting the headband on a doll/dummy
2. ~30 minutes of supervised practice with 2–3 consenting children
3. Reading of `CONSENT_FLOW.md` and the local data-protection regulations
4. A short quiz: when to abort, when to refer, what the verdicts mean

A community health worker with basic literacy can operate this protocol after one
half-day training.

---

## 9. Differences from clinical EEG

This is **not** clinical EEG. Specifically:

- Channel count is 4, not 19+
- No paste, no impedance < 5 kΩ requirement
- Operator is a teacher, not a technician
- Analysis is automated band-power, not visual review
- Output is a readiness score, not a diagnosis

Use of this protocol does not require a medical device license in most jurisdictions
because no diagnostic claim is made. Implementers must verify local regulations.

---

## 10. Changelog

| Version | Date | Notes |
| --- | --- | --- |
| 1.0 | 2026-05-18 | Initial public release as UNICEF blueprint |
