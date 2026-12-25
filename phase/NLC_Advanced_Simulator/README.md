# NLC TURBINE AI: Advanced Digital Twin Simulator

This is the revised Phase 6 (no MySQL). It performs **real inference using your existing trained LSTM and Isolation Forest** on a synthetic, interactive 61-minute scenario.

## Install
Copy `dashboard/advanced_simulator.py` and `simulator_app.py` to your **main unified project folder**. Keep `utils/alert_engine.py`, `models/lstm_model.keras`, `models/isolation_forest.joblib`, `data/processed/sensor_scaler.joblib`, and `data/processed/test_clean.csv`.

## Run standalone
From your main project root with the existing Python 3.11 environment:

```powershell
python -m streamlit run simulator_app.py
```

## Integrate into the existing dashboard
In your existing `app.py`, find the `elif page=='Simulator':` branch. Replace its existing contents with these two lines (indented under the `elif`):

```python
    from dashboard.advanced_simulator import render
    render(ROOT)
```

Then run `python -m streamlit run app.py` and open the Simulator page.

## Technical behavior
- Select a 61-row chronological baseline from the cleaned test dataset.
- Inject a gradual synthetic fault into the last 1-61 minutes.
- Forecast the final minute from the **preceding 60 simulated readings** (no current-reading look-ahead).
- Isolation Forest scores the final simulated sensor vector.
- Phase 4 rules combine thresholds, forecast residuals and anomaly status into a severity and inspection suggestions.
- Download the simulated scenario CSV for demonstrations.

The models were trained on synthetic data and may respond poorly to large or novel fault scenarios. The scenario generator is not a physics-calibrated digital twin. All limits and recommendations are illustrative, not NLC specifications or operational instructions.
