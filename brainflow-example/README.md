# BrainFlow Example — Hardware-Agnostic Recording

This example shows that the NeuroDev protocol can run on **any BrainFlow-compatible
device**, not just the BrainBit headset SkyBrain's commercial product uses. It records a
session, writes a CSV in the format the reference implementation reads, and prints the
command to analyze it.

[BrainFlow](https://brainflow.org) supports 60+ EEG devices including BrainBit, Muse,
OpenBCI (Cyton, Ganglion, Daisy), Neurosity Crown, Notion, Mentalab Explore, AntNeuro,
Emotiv, and more.

---

## Quick start

```bash
pip install -r requirements.txt

# Run with a synthetic board (no hardware needed) to verify the install
python record_session.py --board synthetic --duration 30

# Then analyze
python ../reference-implementation/cli.py recording.csv --age-months 48
```

The synthetic board generates plausible fake EEG with realistic spectra — useful for
end-to-end testing without owning hardware.

---

## Real-hardware examples

### BrainBit (BLE)

```bash
python record_session.py --board brainbit --mac-address AA:BB:CC:DD:EE:FF --duration 60
```

### Muse 2 (BLE — needs Bluemuse on Windows or muse-lsl on Linux/Mac as a bridge)

```bash
python record_session.py --board muse_2 --mac-address AA:BB:CC:DD:EE:FF --duration 60
```

Muse 2 exposes TP9/TP10 instead of T3/T4. The protocol allows this substitution for the
temporal biomarkers; see [`PROTOCOL.md`](../PROTOCOL.md) §3.3.

### OpenBCI Cyton (serial dongle)

```bash
python record_session.py --board cyton --serial-port COM4 --duration 60
```

Cyton with an Ultracortex headset has full 10–20 coverage, so it picks up all four
canonical channels (T3, T4, O1, O2) directly.

---

## What the script does

1. Looks up the board's sampling rate and EEG channel indices via BrainFlow.
2. Selects the protocol-relevant channels (T3/T4 or substitutes, and O1/O2/Oz).
   Refuses to proceed if no occipital channel is available.
3. Streams for the requested duration.
4. Writes a CSV in this format:
   ```
   timestamp_s,T3,T4,O1,O2
   0.0000,12.345,-3.210,8.901,-2.345
   ...
   ```
5. Prints the next command to analyze the result.

---

## What the script does NOT do

This is **a recording adapter, not a complete clinical workflow**. It does not:

- Verify parental consent (must happen before this script runs — see
  [`../CONSENT_FLOW.md`](../CONSENT_FLOW.md))
- Capture a wellness log (see [`../schema/wellness-log.schema.json`](../schema/wellness-log.schema.json))
- Display per-channel impedance / resistance
- Detect aborted sessions due to child distress
- Persist results to a database
- Show a user interface to the operator

Real deployments must add those — the script's purpose here is to demonstrate that the
*protocol* and *biomarker math* are hardware-agnostic.

---

## Adding a new device

To support a device this script doesn't list yet:

1. Add the BrainFlow board ID to `BOARD_ID_MAP` in `record_session.py`.
2. Add the device's channel layout to `BOARD_PROTOCOL_CHANNEL_MAP`. The keys are the
   *relative* EEG channel indices BrainFlow returns; the values are the 10–20 label that
   electrode corresponds to.
3. Run with `--board <your-name> --duration 30` and confirm an occipital channel was
   selected.

See `CONTRIBUTING.md` for how to upstream the addition.

---

## Troubleshooting

**"No occipital channels exposed."** Your device does not have O1, O2, or Oz coverage at
the standard 10–20 locations. NeuroDev cannot run on this device — iAPF and relaxation
both require occipital alpha. Devices like Muse 2 do have occipital-ish coverage through
TP9/TP10 (mastoid-area); some implementations approximate by adding those, but the
biomarker semantics drift. We do not recommend that substitution.

**"BrainFlow error: failed to start stream."** Check that the device is powered on,
paired, and not connected to another application. For BLE devices, restart Bluetooth on
the host.

**"All samples are zero / NaN."** The board prepared but produced no data. Verify
electrode contact via the device's own SDK first; impedance should be below 50 kΩ.

---

## License

Apache License 2.0. See `../LICENSE`.
