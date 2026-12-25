# Phase 5: Streamlit dashboard

Copy `app.py` and `requirements_phase5.txt` into the **main** `nlc-turbine-ai` project folder (the one containing `data/processed`, `reports`, and `utils/alert_engine.py`). Do not replace existing model scripts or files.

```powershell
python -m pip install -r requirements_phase5.txt
python run_alerts.py
python ml_models/evaluate.py
python -m streamlit run app.py
```

Pages: Overview, Sensor Monitoring, AI Predictions, Fault Analysis, Maintenance, Simulator. The Simulator uses the Phase 4 rule engine on interactive readings; it does **not** run the trained ML models on simulated changes. Prediction charts use saved Phase 3 CSV outputs. Stored alerts are sampled historical test-data alerts and only displayed for matching timestamps. Inspection notes are session-only and will disappear when Streamlit restarts.

All data and thresholds are synthetic, illustrative, and not validated against NLC turbine specifications. Never use this prototype to operate equipment or authorize maintenance.
