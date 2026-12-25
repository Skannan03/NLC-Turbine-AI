# NLC TURBINE AI Phase 4: Explainable Alert Engine

Copy `utils/alert_engine.py`, `run_alerts.py`, and `test_alert_engine.py` to your **main** `nlc-turbine-ai` folder, preserving the folder layout. Keep your Phase 3 trained models and Phase 2 processed data. Do not copy into a separate phase folder unless you also copy those dependencies.

From the main project root with `.venv` activated:

```powershell
python test_alert_engine.py
python run_alerts.py
```

Optional: run on an independent scenario only **after cleaning missing values** using train-fitted medians. The default uses `data/processed/test_clean.csv`. Use `--sample-step 1` to score every minute (slower).

Outputs: `reports/latest_alert.json`, `reports/alert_history.json`, `reports/alert_summary.csv`.

The decision engine combines five **illustrative** engineering threshold rules, LSTM absolute forecast residuals, Isolation Forest anomalies, and data-quality checks. Critical is assigned by threshold only; ML signals alone assign warning. Recommendations are inspection suggestions, not diagnoses or instructions to operate equipment. The thresholds and residual limits are placeholders, not NLC specifications or validated alarm limits. Do not connect this code to plant control systems or use it to authorize maintenance.
