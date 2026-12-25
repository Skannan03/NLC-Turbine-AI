# NLC TURBINE AI: Phase 2

Synthetic, illustrative steam-turbine monitoring data only. Not NLC operational data, a validated digital twin, or safety decision support.

## Run in VS Code terminal (from this folder)

```bash
python -m pip install -r requirements.txt
python generate_data.py
python 04_data_preprocessing.py
python 05_dataset_splitting.py
jupyter lab
```

Open the three notebooks in `notebooks/` and run all cells. The generator defaults to 50,000 rows. If you already have the Phase 1 CSV, replace `data/raw/turbine_sensor_data.csv` and skip generation.

Outputs: `data/processed/{train,validation,test}_clean.csv`, `*_sequences.npz`, `sensor_scaler.joblib`, `train_medians.json`, `data_quality_report.json`, and `sequence_metadata.json`.

The split is 70%/15%/15% chronologically. Train-only median and scaler statistics prevent direct look-ahead leakage. Short gaps are interpolated inside each split, with median fallback. Window targets are next-step bearing temperature and vibration in standardized units. No window crosses a split boundary.

**Important evaluation caveat:** Phase 1 injects distinct fault types into different chronological regions. Consequently, the training split does not cover all fault types and the test split is not a representative independent benchmark. Generate additional independent seeded simulations with fault placement randomized for credible model assessment. Do not report classifier accuracy on these splits as real-world fault detection performance.
