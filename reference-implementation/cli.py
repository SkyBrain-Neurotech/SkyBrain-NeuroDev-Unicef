"""Command-line entrypoint for the NeuroDev reference implementation.

Reads a CSV of multi-channel EEG and prints the five biomarkers + verdict.

CSV format (header required):
    timestamp_s,T3,T4,O1,O2

The 'timestamp_s' column is optional but recommended. Sampling rate is inferred from
consecutive timestamps or passed explicitly with --fs. EEG values must be in microvolts.

Usage:
    python cli.py example_data/sample_session.csv
    python cli.py recording.csv --fs 250 --age-months 48 --mains 50

Copyright 2026 SkyBrain Neurotech Pvt. Ltd. Apache License 2.0.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from biomarkers import ANALYZER_VERSION, compute_biomarkers


VERDICT_LABELS = {
    "ready_to_learn": "Ready to Learn!",
    "good_to_go": "Good to Go",
    "take_it_easy": "Let's Take It Easy",
    "time_for_a_break": "Time for a Break",
}


def load_csv(path: Path) -> tuple[np.ndarray, list[str], float | None]:
    """Load multi-channel EEG from a CSV.

    Returns (eeg [n_channels, n_samples], channel_names, fs_or_none).
    """
    with path.open("r", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [row for row in reader if row]

    has_timestamps = header[0].lower() in ("timestamp_s", "timestamp", "time_s", "time")
    if has_timestamps:
        channel_names = header[1:]
        timestamps = np.array([float(r[0]) for r in rows])
        samples = np.array([[float(v) for v in r[1:]] for r in rows], dtype=float)
        if len(timestamps) >= 2:
            dt = float(np.median(np.diff(timestamps)))
            fs = 1.0 / dt if dt > 0 else None
        else:
            fs = None
    else:
        channel_names = header
        samples = np.array([[float(v) for v in r] for r in rows], dtype=float)
        fs = None

    return samples.T, channel_names, fs


def format_output(biomarkers, as_json: bool = False) -> str:
    if as_json:
        return json.dumps(
            {
                "iapf_hz": biomarkers.iapf_hz,
                "cognitive_load": biomarkers.cognitive_load,
                "stress_index": biomarkers.stress_index,
                "relaxation": biomarkers.relaxation,
                "preparedness_score": biomarkers.preparedness_score,
                "verdict": biomarkers.verdict,
                "qc_passed": biomarkers.qc_passed,
                "band_power": biomarkers.band_power,
                "analyzer_version": ANALYZER_VERSION,
            },
            indent=2,
        )

    iapf = f"{biomarkers.iapf_hz:.1f} Hz" if biomarkers.iapf_hz is not None else "n/a"
    lines = [
        "=== NeuroDev biomarkers ===",
        f"iAPF:               {iapf}",
        f"Cognitive Load:     {biomarkers.cognitive_load:.0f} / 100",
        f"Stress Index:       {biomarkers.stress_index:.0f} / 100",
        f"Relaxation:         {biomarkers.relaxation:.0f} / 100",
        f"Preparedness Score: {biomarkers.preparedness_score:.0f} / 100"
        f"   -> \"{VERDICT_LABELS[biomarkers.verdict]}\"",
        f"QC passed:          {biomarkers.qc_passed}",
        f"Analyzer version:   {ANALYZER_VERSION}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compute NeuroDev biomarkers from a CSV.")
    parser.add_argument("csv_path", type=Path, help="Path to multi-channel EEG CSV.")
    parser.add_argument(
        "--fs",
        type=float,
        default=None,
        help="Sampling rate in Hz. If omitted, inferred from timestamp_s column.",
    )
    parser.add_argument(
        "--mains",
        type=float,
        default=50.0,
        help="Mains frequency in Hz for notch filter (50 for IN/EU, 60 for US). Default 50.",
    )
    parser.add_argument(
        "--age-months",
        type=int,
        default=None,
        help="Child age in months (24-84). Used for iAPF norm scoring.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON instead of human-readable output.",
    )
    args = parser.parse_args(argv)

    if not args.csv_path.exists():
        print(f"Error: file not found: {args.csv_path}", file=sys.stderr)
        return 1

    eeg, channel_names, inferred_fs = load_csv(args.csv_path)
    fs = args.fs if args.fs is not None else inferred_fs
    if fs is None:
        print(
            "Error: cannot determine sampling rate. Pass --fs or include a timestamp_s column.",
            file=sys.stderr,
        )
        return 2

    biomarkers = compute_biomarkers(
        eeg,
        fs=fs,
        channel_names=channel_names,
        mains_hz=args.mains,
        age_months=args.age_months,
    )
    print(format_output(biomarkers, as_json=args.json))
    return 0


if __name__ == "__main__":
    sys.exit(main())
