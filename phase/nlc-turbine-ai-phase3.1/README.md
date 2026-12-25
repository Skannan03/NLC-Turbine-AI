# Phase 3.1: Independent synthetic evaluation

Copy `ml_models/generate_independent_tests.py` and `ml_models/evaluate_independent.py` into your existing project's `ml_models/` folder. Do not replace your existing trained models or Phase 2 datasets.

Run from the main `nlc-turbine-ai` folder, using the same virtual environment as Phase 3:

```powershell
python ml_models/generate_independent_tests.py
python ml_models/evaluate_independent.py
```

Results: `data/evaluation/scenario_101.csv`, `scenario_202.csv`, `scenario_303.csv`, and `reports/independent_evaluation.json`.

Each new scenario uses a different random seed and eight randomized, separated fault windows (two per fault type), with 12,000 minute-level rows. This is a stronger synthetic holdout than the original fixed-window test, but is **not** proof of generalization to real equipment: simulated data and faults still use the same simplified engineering assumptions. All thresholds, units and fault effects require plant-specific validation.

The evaluation reports per-run Isolation Forest precision/recall/F1 and LSTM MAE/RMSE alongside a persistence baseline (next reading = previous reading). If the LSTM does not outperform persistence, don't claim it improves forecasting. No retraining on evaluation scenarios.
