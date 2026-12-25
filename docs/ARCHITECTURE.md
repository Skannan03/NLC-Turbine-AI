# Architecture

```text
Synthetic data generator
    -> CSV datasets
    -> chronological preprocessing + training-only scaler
    -> LSTM forecasting model (.keras)
    -> Isolation Forest anomaly model (.joblib)

Streamlit UI
    -> Overview / Sensor Monitoring / AI Predictions
    -> Model Performance / Fault Analysis
    -> Live Simulator -> historical 60-row window -> LSTM forecast
                      -> current simulated sensor vector -> Isolation Forest
                      -> alert engine -> explanations + inspection suggestions
    -> Maintenance -> local JSON file
```

**Data leakage boundary:** The next-minute forecast uses the previous 60 readings, not the current reading. Scaling was fitted on training data. Independent scenario evaluation uses new synthetic seeds, but the synthetic physics and fault assumptions remain related.

**Scope:** No PLC/SCADA connectivity, plant interlocks, operational control or validated alarm limits.
