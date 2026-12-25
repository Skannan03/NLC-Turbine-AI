# NLC TURBINE AI: Phase 7 testing

Copy `tests/test_*phase7.py`, `tests/conftest.py`, `pytest.ini`, and `requirements_phase7.txt` into the **main unified project root**. Preserve existing tests. If you already have `pytest.ini`, merge the `python_files` setting rather than overwrite your custom settings.

From the main project root (Python 3.11 virtual environment):

```powershell
python -m pip install -r requirements_phase7.txt
python -m pytest -v --html=reports/phase7_test_results.html --self-contained-html
```

Checks include synthetic sensor data, chronological splits, alert thresholds, missing readings, model artifacts, LSTM output shape, Isolation Forest prediction, and six simulator scenarios. Tests that depend on unavailable trained artifacts or data will be **skipped**, not counted as passed. Inspect the final pytest summary for skips/failures. `test_models_phase7.py` loads model files: only run it with artifacts you generated yourself and trust.

This suite checks functional behavior, **not** physical turbine validity or real-world model accuracy. Before the internship demo, compare LSTM MAE/RMSE with the persistence baseline in `reports/independent_evaluation.json`, manually test all Streamlit pages, and keep the synthetic-data disclaimer visible.
