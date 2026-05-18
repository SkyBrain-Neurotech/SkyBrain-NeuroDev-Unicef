"""NeuroDev biomarker reference implementation.

This module computes the five NeuroDev biomarkers from a multi-channel EEG recording:

    1. iAPF             - Individual Alpha Peak Frequency
    2. Cognitive Load   - scaled theta/beta ratio
    3. Stress Index     - scaled beta/alpha ratio
    4. Relaxation       - relative occipital alpha
    5. Preparedness     - weighted composite, 0..100

It is intentionally minimal. Production deployments should layer in better artifact
rejection (ICA, ASR), cohort-calibrated reference values, and proper logging. The
formulas here are the authoritative specification from BIOMARKERS.md.

Reference: https://github.com/SkyBrain-Neurotech/SkyBrain-NeuroDev-Unicef

Copyright 2026 SkyBrain Neurotech Pvt. Ltd. Licensed under the Apache License, Version 2.0.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
from scipy.signal import butter, iirnotch, sosfiltfilt, welch

ANALYZER_VERSION = "neurodev-reference-1.0.0"

TEMPORAL_CHANNELS = ("T3", "T4", "TP9", "TP10")
OCCIPITAL_CHANNELS = ("O1", "O2", "Oz")

DEFAULT_IAPF_FALLBACK_HZ = 9.0
COGNITIVE_LOAD_RATIO_REF = 2.0
STRESS_INDEX_RATIO_REF = 1.0

RELAXATION_RAW_LO = 0.05
RELAXATION_RAW_HI = 0.45


@dataclass
class Biomarkers:
    iapf_hz: float | None
    cognitive_load: float
    stress_index: float
    relaxation: float
    preparedness_score: float
    verdict: str
    band_power: dict[str, dict[str, float]]
    qc_passed: bool


def _bandpass_notch(eeg: np.ndarray, fs: float, mains_hz: float = 50.0) -> np.ndarray:
    """Bandpass 1-50 Hz + notch at mains frequency, per channel."""
    sos = butter(4, [1.0, 50.0], btype="bandpass", fs=fs, output="sos")
    filtered = sosfiltfilt(sos, eeg, axis=-1)
    b, a = iirnotch(mains_hz, Q=30.0, fs=fs)
    from scipy.signal import filtfilt

    return filtfilt(b, a, filtered, axis=-1)


def _reject_artifacts(eeg: np.ndarray, fs: float) -> tuple[np.ndarray, float]:
    """Drop 2-second segments with peak-to-peak > 200 uV on any channel.

    Returns concatenated surviving samples and the proportion of segments kept.
    """
    seg_len = int(2 * fs)
    if eeg.shape[-1] < seg_len:
        return eeg, 1.0

    n_segments = eeg.shape[-1] // seg_len
    kept = []
    for i in range(n_segments):
        seg = eeg[:, i * seg_len : (i + 1) * seg_len]
        ptp = np.ptp(seg, axis=-1)
        if np.all(ptp < 200.0):
            kept.append(seg)

    if not kept:
        return eeg[:, :0], 0.0
    surviving = np.concatenate(kept, axis=-1)
    return surviving, len(kept) / n_segments


def _psd(channel: np.ndarray, fs: float) -> tuple[np.ndarray, np.ndarray]:
    """Welch PSD with 2-second Hann segments, 50% overlap."""
    nperseg = int(2 * fs)
    return welch(
        channel,
        fs=fs,
        window="hann",
        nperseg=nperseg,
        noverlap=nperseg // 2,
        detrend="linear",
        return_onesided=True,
        scaling="density",
    )


def _band_power(freqs: np.ndarray, psd: np.ndarray, lo: float, hi: float) -> float:
    mask = (freqs >= lo) & (freqs <= hi)
    if not np.any(mask):
        return 0.0
    return float(np.trapezoid(psd[mask], freqs[mask]))


def _estimate_iapf(occipital_psds: list[tuple[np.ndarray, np.ndarray]]) -> float | None:
    """Find the alpha peak in [5, 14] Hz with SNR check.

    Returns median peak across occipital channels, or None on failure.
    """
    peaks: list[float] = []
    for freqs, psd in occipital_psds:
        mask = (freqs >= 5.0) & (freqs <= 14.0)
        if not np.any(mask):
            continue
        band_freqs = freqs[mask]
        band_psd = psd[mask]
        peak_idx = int(np.argmax(band_psd))
        peak_freq = float(band_freqs[peak_idx])
        peak_power = float(band_psd[peak_idx])

        if peak_power < 1.5 * float(np.mean(band_psd)):
            continue
        if peak_power < float(np.mean(band_psd)) + 2.0 * float(np.std(band_psd)):
            continue
        peaks.append(peak_freq)

    if not peaks:
        return None
    return float(np.median(peaks))


def _channel_index(names: Iterable[str], targets: Iterable[str]) -> list[int]:
    upper = [n.upper() for n in names]
    return [i for i, n in enumerate(upper) if n in {t.upper() for t in targets}]


def _verdict(score: float) -> str:
    if score >= 85:
        return "ready_to_learn"
    if score >= 70:
        return "good_to_go"
    if score >= 55:
        return "take_it_easy"
    return "time_for_a_break"


def _iapf_score(iapf_hz: float | None, age_months: int | None) -> float:
    """Map measured iAPF against the age-norm to a 0-100 score.

    Uses Marshall et al. 2002 / Cragg et al. 2011 derived defaults:
        mean(age) = 6.0 + 0.6 * age_years
        std       = 0.8 Hz
    """
    if iapf_hz is None:
        return 0.0
    if age_months is None:
        age_years = 4.5
    else:
        age_years = age_months / 12.0
    mean = 6.0 + 0.6 * age_years
    sd = 0.8
    z = (iapf_hz - mean) / sd
    return float(np.clip(100.0 - 25.0 * abs(z), 0.0, 100.0))


def compute_biomarkers(
    eeg: np.ndarray,
    fs: float,
    channel_names: list[str],
    *,
    mains_hz: float = 50.0,
    age_months: int | None = None,
) -> Biomarkers:
    """Compute the five NeuroDev biomarkers from raw multi-channel EEG.

    Parameters
    ----------
    eeg : array of shape (n_channels, n_samples), microvolts
    fs : sampling rate in Hz
    channel_names : list of 10-20 labels, same length as eeg.shape[0]
    mains_hz : mains frequency for notch filter (50 in IN/EU, 60 in US)
    age_months : child's age in months, used for iAPF norm scoring
    """
    if eeg.ndim != 2:
        raise ValueError("eeg must be 2-D (n_channels, n_samples)")
    if eeg.shape[0] != len(channel_names):
        raise ValueError("channel_names length must match eeg.shape[0]")
    if eeg.shape[-1] < int(20 * fs):
        raise ValueError("recording too short: need at least 20 seconds")

    filtered = _bandpass_notch(eeg, fs, mains_hz=mains_hz)
    clean, kept_fraction = _reject_artifacts(filtered, fs)

    qc_passed = kept_fraction >= 0.60 and clean.shape[-1] >= int(20 * fs)

    temporal_idx = _channel_index(channel_names, TEMPORAL_CHANNELS)
    occipital_idx = _channel_index(channel_names, OCCIPITAL_CHANNELS)

    if not occipital_idx:
        raise ValueError("no occipital channels found (need at least one of O1/O2/Oz)")

    occipital_psds = [_psd(clean[i], fs) for i in occipital_idx]
    iapf = _estimate_iapf(occipital_psds)
    iapf_for_bands = iapf if iapf is not None else DEFAULT_IAPF_FALLBACK_HZ

    alpha_lo = max(iapf_for_bands - 2.0, 5.0)
    alpha_hi = min(iapf_for_bands + 2.0, 14.0)
    theta_lo = 4.0
    theta_hi = max(alpha_lo - 0.1, 5.0)
    beta_lo = alpha_hi + 0.1
    beta_hi = 30.0

    band_power_per_channel: dict[str, dict[str, float]] = {}

    def all_bands(freqs: np.ndarray, psd: np.ndarray) -> dict[str, float]:
        return {
            "delta": _band_power(freqs, psd, 1.0, 4.0),
            "theta": _band_power(freqs, psd, theta_lo, theta_hi),
            "alpha": _band_power(freqs, psd, alpha_lo, alpha_hi),
            "beta": _band_power(freqs, psd, beta_lo, beta_hi),
            "gamma": _band_power(freqs, psd, 30.0, 50.0),
        }

    for i, name in enumerate(channel_names):
        freqs, psd = _psd(clean[i], fs)
        band_power_per_channel[name] = all_bands(freqs, psd)

    if temporal_idx:
        theta_beta_ratios = []
        beta_alpha_ratios = []
        for i in temporal_idx:
            name = channel_names[i]
            bp = band_power_per_channel[name]
            if bp["beta"] > 0:
                theta_beta_ratios.append(bp["theta"] / bp["beta"])
            if bp["alpha"] > 0:
                beta_alpha_ratios.append(bp["beta"] / bp["alpha"])
        cl_raw = float(np.mean(theta_beta_ratios)) if theta_beta_ratios else COGNITIVE_LOAD_RATIO_REF
        si_raw = float(np.mean(beta_alpha_ratios)) if beta_alpha_ratios else STRESS_INDEX_RATIO_REF
    else:
        cl_raw = COGNITIVE_LOAD_RATIO_REF
        si_raw = STRESS_INDEX_RATIO_REF

    cognitive_load = float(np.clip(50.0 + 20.0 * np.log10(cl_raw / COGNITIVE_LOAD_RATIO_REF), 0, 100))
    stress_index = float(np.clip(50.0 + 25.0 * np.log10(si_raw / STRESS_INDEX_RATIO_REF), 0, 100))

    rel_alpha_values: list[float] = []
    for i in occipital_idx:
        bp = band_power_per_channel[channel_names[i]]
        total = bp["delta"] + bp["theta"] + bp["alpha"] + bp["beta"] + bp["gamma"]
        if total > 0:
            rel_alpha_values.append(bp["alpha"] / total)
    rel_alpha_raw = float(np.mean(rel_alpha_values)) if rel_alpha_values else 0.0
    relaxation = float(
        np.clip(
            (rel_alpha_raw - RELAXATION_RAW_LO) / (RELAXATION_RAW_HI - RELAXATION_RAW_LO) * 100.0,
            0,
            100,
        )
    )

    cl_dev = abs(cognitive_load - 45.0)
    qc_factor = 100.0 if qc_passed else 60.0
    preparedness = float(
        np.clip(
            0.20 * _iapf_score(iapf, age_months)
            + 0.25 * relaxation
            + 0.25 * (100.0 - cl_dev)
            + 0.20 * (100.0 - stress_index)
            + 0.10 * qc_factor,
            0,
            100,
        )
    )

    return Biomarkers(
        iapf_hz=iapf,
        cognitive_load=cognitive_load,
        stress_index=stress_index,
        relaxation=relaxation,
        preparedness_score=preparedness,
        verdict=_verdict(preparedness),
        band_power=band_power_per_channel,
        qc_passed=qc_passed,
    )
