# NLC TURBINE AI — Phase 1

## What this phase delivers
- A reproducible synthetic multivariate turbine sensor dataset.
- Four simulated degradation/fault scenarios plus isolated sensor spikes.
- Ground-truth labels (`fault_label`, `fault_type`) for later model evaluation.
- Small random missing-value patterns to test data-quality handling.

## Important data disclaimer
All records are synthetically generated for a student/internship demonstration.
They are not NLC operational data, not validated turbine operating limits, and
must not be used for real plant operation, diagnosis, protection, or maintenance.
Confirm all sensor ranges and engineering assumptions with authorized NLC personnel
before using any real plant data.

## Windows + VS Code setup

1. Install Python 3.11 and Git.
2. Open this folder in VS Code.
3. Open Terminal > New Terminal (PowerShell).
4. Create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Generate 50,000 records

```powershell
python data_generator/generate_data.py
```

The CSV is written to:

`data/raw/turbine_sensor_data.csv`

## Optional commands

Generate 100,000 rows with a different seed:

```powershell
python data_generator/generate_data.py --rows 100000 --seed 7
```

Change output path:

```powershell
python data_generator/generate_data.py --output data/raw/demo_run.csv
```

## Dataset columns

| Column | Meaning |
|---|---|
| timestamp | Simulated one-minute timestamp |
| turbine_id | Demo asset identifier |
| bearing_temp_c | Bearing temperature (°C) |
| vibration_mm_s | Vibration (mm/s) |
| shaft_speed_rpm | Shaft speed (RPM) |
| steam_pressure_bar | Steam pressure (bar) |
| oil_temp_c | Lubricating-oil temperature (°C) |
| oil_pressure_bar | Lubricating-oil pressure (bar) |
| turbine_load_mw | Simulated turbine load (MW) |
| fault_label | 0 = normal, 1 = simulated fault/event |
| fault_type | Scenario label |
| data_quality_flag | `ok` or `missing_sensor_value` |

## Reproducibility
The default random seed is 42. Running the generator with the same arguments
creates the same sensor values and labels.

## Next phase
Phase 2 will perform data profiling, visualization, data-quality checks,
time-aware train/validation/test splitting, and preprocessing.
