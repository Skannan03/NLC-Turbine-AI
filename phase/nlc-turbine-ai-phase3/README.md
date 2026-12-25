# NLC TURBINE AI Phase 3: Machine Learning

Copy `ml_models/`, `models/`, `reports/`, and `requirements_phase3.txt` into the **root of your existing Phase 2 project**. Keep the existing `data/processed/` folder. Run commands from the project root using Python 3.11:

```powershell
python -m pip install -r requirements_phase3.txt
python ml_models/train_lstm.py
python ml_models/anomaly_detection.py
python ml_models/evaluate.py
python ml_models/predict.py
```

Artifacts: `models/lstm_model.keras`, `models/isolation_forest.joblib`, `reports/training_loss.png`, `reports/model_evaluation.json`, and validation/test predictions CSVs.

LSTM: 60-minute history of 7 scaled sensor features, one-step forecast for bearing temperature and vibration. Early stopping uses validation data. Isolation Forest is trained on normal-labelled training readings; contamination 2% is a **demo assumption**, not a plant-calibrated false-alarm rate.

**Limitations:** Synthetic generator's faults occur in fixed windows; chronological splits give test data almost no faults. The test anomaly precision/recall/F1 therefore cannot establish real-world performance. Before presenting a final evaluation, generate multiple independent simulations with varied fault positions and use whole simulation runs for held-out testing. No operational use or NLC endorsement implied.
