"""
NLC TURBINE AI — Phase 1 synthetic data generator

IMPORTANT:
This creates simulated demonstration data only. It is not NLC plant data,
not a turbine digital twin validated against plant specifications, and must
not be used for operational decisions.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
import pandas as pd


SENSOR_COLUMNS = [
    "bearing_temp_c",
    "vibration_mm_s",
    "shaft_speed_rpm",
    "steam_pressure_bar",
    "oil_temp_c",
    "oil_pressure_bar",
    "turbine_load_mw",
]


def make_dataset(
    rows: int = 50_000,
    seed: int = 42,
    start: str = "2026-01-01 00:00:00",
    frequency: str = "1min",
    missing_rate: float = 0.002,
) -> pd.DataFrame:
    """Create labelled, multivariate, minute-level synthetic turbine readings."""
    if rows < 500:
        raise ValueError("rows must be at least 500 to create meaningful scenarios.")
    if not 0 <= missing_rate < 0.1:
        raise ValueError("missing_rate must be between 0 and 0.1.")

    rng = np.random.default_rng(seed)
    ts = pd.date_range(start=start, periods=rows, freq=frequency)
    t = np.arange(rows, dtype=float)

    # Smooth load variation, with a small daily cycle and random operating changes.
    daily_cycle = 12 * np.sin(2 * np.pi * t / 1440)
    load = 145 + daily_cycle + rng.normal(0, 4.0, rows)
    load = np.clip(load, 95, 190)
    load_pct = load / 200.0

    # Normal operating signals; values are illustrative, not plant specifications.
    shaft_speed = 3000 + rng.normal(0, 3.0, rows)
    steam_pressure = 105 + 0.10 * (load - 145) + rng.normal(0, 0.8, rows)
    oil_temp = 43 + 0.055 * (load - 145) + rng.normal(0, 0.6, rows)
    oil_pressure = 4.2 - 0.002 * (load - 145) + rng.normal(0, 0.07, rows)
    bearing_temp = 63 + 0.085 * (load - 145) + 0.10 * (oil_temp - 43) + rng.normal(0, 0.7, rows)
    vibration = 1.55 + 0.004 * (load - 145) + rng.normal(0, 0.10, rows)

    fault_type = np.full(rows, "normal", dtype=object)
    fault_label = np.zeros(rows, dtype=np.int8)

    # Fault windows are deliberately separated so the labels remain understandable.
    # Each window includes a gradual onset, rather than only a single extreme spike.
    windows = [
        (int(rows * 0.18), int(rows * 0.205), "bearing_overheating"),
        (int(rows * 0.39), int(rows * 0.415), "excessive_vibration"),
        (int(rows * 0.61), int(rows * 0.635), "lubrication_issue"),
        (int(rows * 0.82), int(rows * 0.845), "pressure_instability"),
    ]

    for start_i, end_i, kind in windows:
        length = max(1, end_i - start_i)
        ramp = np.linspace(0.15, 1.0, length)
        idx = np.arange(start_i, end_i)
        fault_label[idx] = 1
        fault_type[idx] = kind

        if kind == "bearing_overheating":
            bearing_temp[idx] += 7.0 * ramp + rng.normal(0, 0.45, length)
            oil_temp[idx] += 2.0 * ramp
            vibration[idx] += 0.35 * ramp
        elif kind == "excessive_vibration":
            vibration[idx] += 3.2 * ramp + rng.normal(0, 0.20, length)
            bearing_temp[idx] += 2.0 * ramp
        elif kind == "lubrication_issue":
            oil_pressure[idx] -= 1.15 * ramp
            oil_temp[idx] += 5.0 * ramp
            bearing_temp[idx] += 3.5 * ramp
            vibration[idx] += 0.7 * ramp
        elif kind == "pressure_instability":
            steam_pressure[idx] += 7.0 * np.sin(np.linspace(0, 7 * np.pi, length))
            shaft_speed[idx] += 12.0 * np.sin(np.linspace(0, 5 * np.pi, length))
            vibration[idx] += 0.8 * ramp

    # Add a few isolated sensor spikes, labelled as sensor-quality events.
    spike_count = max(5, rows // 2500)
    spike_idx = rng.choice(rows, size=spike_count, replace=False)
    for i in spike_idx:
        col = rng.choice(["bearing_temp_c", "vibration_mm_s", "steam_pressure_bar"])
        if col == "bearing_temp_c":
            bearing_temp[i] += rng.choice([-10, 13])
        elif col == "vibration_mm_s":
            vibration[i] += 4.5
        else:
            steam_pressure[i] += rng.choice([-12, 15])
        fault_label[i] = 1
        fault_type[i] = "sensor_spike"

    data = pd.DataFrame({
        "timestamp": ts,
        "turbine_id": "NLC-DEMO-T001",
        "bearing_temp_c": bearing_temp,
        "vibration_mm_s": vibration,
        "shaft_speed_rpm": shaft_speed,
        "steam_pressure_bar": steam_pressure,
        "oil_temp_c": oil_temp,
        "oil_pressure_bar": oil_pressure,
        "turbine_load_mw": load,
        "fault_label": fault_label,
        "fault_type": fault_type,
    })

    # Random missing sensor samples simulate imperfect telemetry.
    for col in SENSOR_COLUMNS:
        mask = rng.random(rows) < missing_rate
        data.loc[mask, col] = np.nan

    # Round only for readable demonstration output.
    for col in SENSOR_COLUMNS:
        data[col] = data[col].round(3)

    data["data_quality_flag"] = np.where(
        data[SENSOR_COLUMNS].isna().any(axis=1), "missing_sensor_value", "ok"
    )
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic turbine sensor data.")
    parser.add_argument("--rows", type=int, default=50_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="data/raw/turbine_sensor_data.csv")
    parser.add_argument("--missing-rate", type=float, default=0.002)
    args = parser.parse_args()

    df = make_dataset(rows=args.rows, seed=args.seed, missing_rate=args.missing_rate)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)

    print("\nNLC TURBINE AI — Synthetic data generation complete")
    print(f"Rows generated : {len(df):,}")
    print(f"Output file    : {output.resolve()}")
    print(f"Time range     : {df['timestamp'].min()} to {df['timestamp'].max()}")
    print(f"Fault rows     : {int(df['fault_label'].sum()):,}")
    print("\nFault distribution:")
    print(df["fault_type"].value_counts().to_string())
    print("\nMissing sensor values by column:")
    print(df[SENSOR_COLUMNS].isna().sum().to_string())
    print("\nPreview:")
    print(df.head(8).to_string(index=False))


if __name__ == "__main__":
    main()
