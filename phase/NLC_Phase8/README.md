# NLC TURBINE AI

**AI-powered synthetic steam-turbine monitoring and predictive maintenance prototype.**

> **Disclaimer:** This is an independent educational demonstration. All sensor data, faults, thresholds and recommendations are simulated. It does not use actual NLC operational data, is not endorsed by NLC, and must not be connected to turbine controls or used to authorize maintenance.

## What it does
- Explores synthetic turbine sensor histories and fault labels.
- Forecasts next-minute bearing temperature and vibration with an LSTM.
- Flags multivariate anomalies with Isolation Forest.
- Combines illustrative thresholds, forecast residuals and anomaly status into explainable demo alerts.
- Replays synthetic readings with Start / Pause / Reset and fault injection.
- Stores maintenance notes locally in JSON for a single-user demonstration.

## Run locally

Python 3.11 recommended. From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Required files: `app.py`, `dashboard/`, `utils/`, `models/lstm_model.keras`, `models/isolation_forest.joblib`, `data/processed/sensor_scaler.joblib`, `data/processed/test_clean.csv`, and the relevant `reports/` outputs. **Do not commit a virtual environment.** Include synthetic model/data artifacts only if licensing, size and repository policy permit; otherwise provide a documented generation/training workflow.

## Evaluation: independent synthetic scenarios

| Scenario | F1 | Precision | Recall | Bearing LSTM MAE / persistence | Vibration LSTM MAE / persistence |
|---|---:|---:|---:|---:|---:|
| 101 | 0.7263 | 0.8662 | 0.6253 | 0.6645 / 0.8971 °C | 0.0931 / 0.1206 mm/s |
| 202 | 0.7140 | 0.8711 | 0.6049 | 0.6729 / 0.9043 °C | 0.0946 / 0.1227 mm/s |
| 303 | 0.6947 | 0.8682 | 0.5790 | 0.6607 / 0.8981 °C | 0.0933 / 0.1217 mm/s |

These metrics are on synthetic scenarios with similar engineering assumptions to the training simulator, **not real-world generalization estimates**. Recall is limited. F1 is not a safety validation metric. MAE is lower than the persistence baseline in each scenario.

## Testing

```powershell
python -m pytest -v
```

User-reported local result: 19 tests passed after correcting test paths. Test coverage is functional and does not establish turbine engineering validity.

## Deployment

See [Deployment guide](docs/DEPLOYMENT.md). Cloud deployments may not preserve locally written maintenance JSON records. Avoid uploading any real plant data, credentials or personal information.

## Architecture

See [Architecture](docs/ARCHITECTURE.md).
