# SkyBrain NeuroDev — UNICEF Blueprint

> **The open replication blueprint for SkyBrain's NeuroDev preschool EEG screening methodology.**
> The blueprint is licensed for free reuse. The SkyBrain commercial platform is one production
> implementation of this blueprint.

This repository accompanies SkyBrain's application to **UNICEF Innovation / Climate Ventures**. It
exists so that researchers, NGOs, ministries of health, and other implementers can replicate the
methodology — the protocol, the biomarker math, the data schemas, and the consent flow — without
needing access to SkyBrain's commercial platform.

---

## What is NeuroDev?

NeuroDev is a low-cost, hardware-agnostic protocol for **measuring cognitive readiness for
learning** in preschool children (ages 3–6) using a small consumer EEG headset (4 channels:
T3, T4, O1, O2 at 250 Hz). It produces five interpretable biomarkers from a one-minute recording:

| Biomarker | What it measures | Range |
| --- | --- | --- |
| **iAPF** | Individual Alpha Peak Frequency — a developmental marker | 7–13 Hz |
| **Cognitive Load** | Theta/Beta ratio, scaled | 0–100 |
| **Stress Index** | Beta/Alpha ratio, scaled | 0–100 |
| **Relaxation** | Relative alpha power | 0–100 |
| **Preparedness Score** | Weighted composite — "ready to learn?" | 0–100 |

The protocol is intended for use **before** a learning activity. Children who screen low on
preparedness are routed to a calming or break activity rather than instruction. Over time the
trajectory of these markers reveals environmental exposure effects (heat stress, air quality,
sleep disruption) that are core to UNICEF's Climate Ventures thesis.

---

## Why a blueprint, not the app?

SkyBrain's production platform — the React frontend, the FastAPI backend, the licensed SkyBrain
SDK — remains proprietary. We believe the **methodology** is the public good worth committing to
open source:

- A blueprint can be implemented on **any BrainFlow-compatible device** (Muse, Cyton, BrainBit,
  Neurosity, etc.), not just our hardware.
- A blueprint can be re-implemented in **any language or platform** — Android, embedded, R, MATLAB.
- A blueprint is **scientifically auditable** — the formulas, citations, and quality criteria
  are all here, not buried inside compiled code.
- A blueprint cannot be "abandoned" by a single vendor. If SkyBrain stops shipping tomorrow,
  partners can keep running the screening using this repo.

---

## Repository contents

| Path | Purpose |
| --- | --- |
| [`PROTOCOL.md`](./PROTOCOL.md) | Full screening protocol — electrode placement, session flow, QC criteria |
| [`BIOMARKERS.md`](./BIOMARKERS.md) | Pediatric biomarker formulas with scientific citations |
| [`CONSENT_FLOW.md`](./CONSENT_FLOW.md) | Parent consent workflow, sample form language, revocation |
| [`reference-implementation/`](./reference-implementation) | Minimal Python that computes the five biomarkers from a CSV |
| [`schema/`](./schema) | JSON Schemas for child profiles, sessions, exposures, consent, wellness logs |
| [`brainflow-example/`](./brainflow-example) | Hardware-agnostic recording example using BrainFlow |
| [`CONTRIBUTING.md`](./CONTRIBUTING.md) | How to adopt or extend the blueprint |

---

## Quick start (reference implementation)

```bash
cd reference-implementation
pip install -r requirements.txt
python cli.py example_data/sample_session.csv --age-months 48
```

Expected output (against the synthetic sample shipped in `example_data/`):

```
=== NeuroDev biomarkers ===
iAPF:               9.0 Hz
Cognitive Load:     41 / 100
Stress Index:       60 / 100
Relaxation:         69 / 100
Preparedness Score: 75 / 100   -> "Good to Go"
QC passed:          True
Analyzer version:   neurodev-reference-1.0.0
```

The reference implementation is ~300 lines of standalone Python (numpy + scipy). It is
**educational** — it has no hardware integration, no database, no authentication, and is not
intended for clinical use as-is.

---

## License

- **Code** (`reference-implementation/`, `brainflow-example/`, `schema/`): [Apache License 2.0](./LICENSE)
- **Documentation** (everything else, including this README): [CC-BY 4.0](./LICENSE-DOCS)

Attribution requested but not required: *"Based on the SkyBrain NeuroDev blueprint
(github.com/SkyBrain-Neurotech/SkyBrain-NeuroDev-Unicef)."*

---

## Relationship to the SkyBrain commercial product

The SkyBrain NeuroDev product is a closed-source SaaS platform that implements this blueprint
plus: classroom management, longitudinal dashboards, teacher workflows, multi-tenant data
isolation, India-localized compliance (CDSCO), and the licensed SkyBrain SDK for hardened
signal processing. Nothing in this repository depends on or exposes that platform.

If you are an implementer who would like commercial support — including the production-grade
SDK, mobile capture, dashboards, or deployment assistance — contact **research@skybrain.in**.

---

## Citing this work

If you use this blueprint in research or implementation, please cite:

> SkyBrain Neurotech. *NeuroDev: An open blueprint for preschool EEG screening.* 2026.
> https://github.com/SkyBrain-Neurotech/SkyBrain-NeuroDev-Unicef
