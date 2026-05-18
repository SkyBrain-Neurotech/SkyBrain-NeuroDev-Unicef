"""Generate a synthetic sample EEG CSV for testing the reference implementation.

This is NOT real data. It produces a 30-second 4-channel recording at 250 Hz with:
  - 1/f pink-noise background
  - 9 Hz alpha rhythm prominent on O1/O2
  - mild 6 Hz theta on T3/T4
  - small mains-frequency contamination at 50 Hz

Running: python generate_sample.py
Output : sample_session.csv

Copyright 2026 SkyBrain Neurotech Pvt. Ltd. Apache License 2.0.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np


def pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Generate 1/f pink noise via frequency-domain shaping."""
    white = rng.normal(size=n)
    spectrum = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n)
    freqs[0] = 1.0
    spectrum /= np.sqrt(freqs)
    return np.fft.irfft(spectrum, n=n)


def make_channel(
    duration_s: float,
    fs: float,
    alpha_amp_uv: float,
    theta_amp_uv: float,
    mains_amp_uv: float,
    iapf_hz: float,
    rng: np.random.Generator,
) -> np.ndarray:
    n = int(duration_s * fs)
    t = np.arange(n) / fs
    bg = 6.0 * pink_noise(n, rng)
    alpha = alpha_amp_uv * np.sin(2 * np.pi * iapf_hz * t + rng.uniform(0, 2 * np.pi))
    theta = theta_amp_uv * np.sin(2 * np.pi * 6.2 * t + rng.uniform(0, 2 * np.pi))
    mains = mains_amp_uv * np.sin(2 * np.pi * 50.0 * t)
    return bg + alpha + theta + mains


def main() -> None:
    rng = np.random.default_rng(seed=42)
    fs = 250.0
    duration_s = 30.0

    iapf = 9.2

    channels = {
        "T3": make_channel(duration_s, fs, alpha_amp_uv=3.0, theta_amp_uv=5.0, mains_amp_uv=0.8, iapf_hz=iapf, rng=rng),
        "T4": make_channel(duration_s, fs, alpha_amp_uv=3.0, theta_amp_uv=5.0, mains_amp_uv=0.8, iapf_hz=iapf, rng=rng),
        "O1": make_channel(duration_s, fs, alpha_amp_uv=12.0, theta_amp_uv=2.0, mains_amp_uv=0.8, iapf_hz=iapf, rng=rng),
        "O2": make_channel(duration_s, fs, alpha_amp_uv=12.0, theta_amp_uv=2.0, mains_amp_uv=0.8, iapf_hz=iapf, rng=rng),
    }

    n = len(next(iter(channels.values())))
    timestamps = np.arange(n) / fs

    out_path = Path(__file__).parent / "sample_session.csv"
    with out_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp_s", *channels.keys()])
        for i in range(n):
            writer.writerow([f"{timestamps[i]:.4f}", *(f"{channels[c][i]:.3f}" for c in channels)])

    print(f"Wrote {out_path} ({n} samples, fs={fs} Hz, duration={duration_s} s)")


if __name__ == "__main__":
    main()
