"""Hardware-agnostic NeuroDev session recorder using BrainFlow.

This example demonstrates the *protocol* on any BrainFlow-compatible device: BrainBit,
Muse, OpenBCI Cyton, Neurosity Crown, Ganglion, Notion, etc. BrainFlow handles the
hardware abstraction; this script handles the NeuroDev session flow.

What this example does:
    1. Connects to a BrainFlow board (model selected via --board)
    2. Streams ~60 seconds of EEG
    3. Saves it as a CSV in the format the reference implementation reads
    4. Optionally runs the reference implementation on the result

What this example does NOT do:
    - Consent verification (must happen out-of-band — see CONSENT_FLOW.md)
    - Wellness log capture (see schema/wellness-log.schema.json)
    - Per-channel resistance UI (use BrainFlow's `get_eeg_channels` + device-specific
      impedance API)
    - Data persistence beyond the local CSV

Usage:
    pip install brainflow numpy
    python record_session.py --board synthetic --duration 30

    # Real BrainBit:
    python record_session.py --board brainbit --serial-port COM3 --duration 60

    # Then analyze:
    python ../reference-implementation/cli.py recording.csv --age-months 48

Copyright 2026 SkyBrain Neurotech Pvt. Ltd. Apache License 2.0.
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

try:
    from brainflow.board_shim import BoardIds, BoardShim, BrainFlowInputParams
except ImportError:
    print(
        "brainflow not installed. Run: pip install brainflow",
        file=sys.stderr,
    )
    raise

import numpy as np


BOARD_PROTOCOL_CHANNEL_MAP = {
    "synthetic": {0: "Fp1", 1: "Fp2", 2: "C3", 3: "C4", 4: "T3", 5: "T4", 6: "O1", 7: "O2"},
    "brainbit": {0: "T3", 1: "T4", 2: "O1", 3: "O2"},
    "muse_2": {0: "TP9", 1: "Fp1", 2: "Fp2", 3: "TP10"},
    "cyton": {0: "Fp1", 1: "Fp2", 2: "C3", 3: "C4", 4: "T3", 5: "T4", 6: "O1", 7: "O2"},
}

BOARD_ID_MAP = {
    "synthetic": BoardIds.SYNTHETIC_BOARD,
    "brainbit": BoardIds.BRAINBIT_BOARD,
    "muse_2": BoardIds.MUSE_2_BOARD,
    "cyton": BoardIds.CYTON_BOARD,
}


def select_protocol_channels(board_name: str, channel_map: dict[int, str]) -> dict[int, str]:
    """Pick the channels the NeuroDev protocol requires (T3/T4/O1/O2 or substitutes).

    Different boards expose different montages. Muse 2, for example, lacks T3/T4 at the
    standard locations and uses TP9/TP10 instead. The PROTOCOL.md allows this
    substitution for temporal-derived biomarkers.
    """
    targets_temporal = {"T3", "T4", "TP9", "TP10"}
    targets_occipital = {"O1", "O2", "Oz"}

    selected = {
        idx: name
        for idx, name in channel_map.items()
        if name in targets_temporal or name in targets_occipital
    }
    if not any(n in targets_occipital for n in selected.values()):
        raise RuntimeError(
            f"Board '{board_name}' has no occipital channels exposed. NeuroDev requires "
            f"at least one of O1/O2/Oz. Got: {list(channel_map.values())}"
        )
    return selected


def record(board: BoardShim, duration_s: float) -> np.ndarray:
    """Stream for duration_s and return all collected samples."""
    print(f"Recording for {duration_s:.0f} seconds. Stay still and quiet...")
    board.start_stream()
    try:
        time.sleep(duration_s)
        data = board.get_board_data()
    finally:
        board.stop_stream()
    print(f"Captured {data.shape[1]} samples across {data.shape[0]} rows.")
    return data


def write_csv(
    output_path: Path,
    samples: np.ndarray,
    channel_indices: list[int],
    channel_names: list[str],
    fs: float,
) -> None:
    """Write the protocol-required CSV format."""
    n_samples = samples.shape[1]
    timestamps = np.arange(n_samples) / fs
    with output_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp_s", *channel_names])
        for i in range(n_samples):
            row = [f"{timestamps[i]:.4f}"]
            row.extend(f"{samples[idx, i]:.3f}" for idx in channel_indices)
            writer.writerow(row)
    print(f"Wrote {output_path}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Record a NeuroDev session via BrainFlow.")
    parser.add_argument(
        "--board",
        choices=list(BOARD_ID_MAP.keys()),
        default="synthetic",
        help="BrainFlow board to use. 'synthetic' generates fake data; useful for testing.",
    )
    parser.add_argument("--serial-port", default="", help="Serial port for boards that need it.")
    parser.add_argument("--mac-address", default="", help="MAC address for BLE boards.")
    parser.add_argument(
        "--duration",
        type=float,
        default=60.0,
        help="Recording duration in seconds. NeuroDev baseline = 60.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("recording.csv"),
        help="Output CSV path.",
    )
    args = parser.parse_args(argv)

    board_id = BOARD_ID_MAP[args.board]
    raw_channel_map = BOARD_PROTOCOL_CHANNEL_MAP[args.board]
    protocol_channels = select_protocol_channels(args.board, raw_channel_map)

    print(f"Board: {args.board}  (id={int(board_id)})")
    print(f"Protocol channels: {protocol_channels}")

    params = BrainFlowInputParams()
    if args.serial_port:
        params.serial_port = args.serial_port
    if args.mac_address:
        params.mac_address = args.mac_address

    fs = BoardShim.get_sampling_rate(int(board_id))
    eeg_channel_indices = BoardShim.get_eeg_channels(int(board_id))
    print(f"Sampling rate: {fs} Hz")

    board = BoardShim(int(board_id), params)
    board.prepare_session()
    try:
        all_samples = record(board, args.duration)
    finally:
        board.release_session()

    selected_brainflow_rows = []
    selected_names = []
    for relative_idx, name in protocol_channels.items():
        if relative_idx >= len(eeg_channel_indices):
            raise RuntimeError(
                f"Channel index {relative_idx} out of range for board '{args.board}'."
            )
        selected_brainflow_rows.append(eeg_channel_indices[relative_idx])
        selected_names.append(name)

    write_csv(
        args.output,
        all_samples,
        channel_indices=selected_brainflow_rows,
        channel_names=selected_names,
        fs=fs,
    )

    print("\nNext: analyze the recording with the reference implementation:")
    print(
        f"  python ../reference-implementation/cli.py {args.output} "
        f"--fs {fs} --age-months <child_age_months>"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
