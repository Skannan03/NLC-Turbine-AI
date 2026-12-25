# 5-minute interview demonstration

0:00 - Explain the simulated turbine problem and synthetic-data disclaimer.
0:30 - Show seven sensor streams and operating overview.
1:15 - Show actual vs LSTM forecast and the persistence baseline comparison.
2:00 - Explain Isolation Forest precision ~87% and recall ~60% on three synthetic scenarios; note missed faults.
2:45 - Start replay; inject bearing overheating, then combined fault; show alerts and explanations.
4:00 - Record an inspection note (local demo only), pause and reset.
4:30 - Discuss limits: synthetic physics, no NLC sensor data, no plant safety validation, no SCADA/PLC integration.

## Likely questions
- Why LSTM? Compare against persistence and simpler baselines; justify only if measured improvement is meaningful.
- Why Isolation Forest? It detects unusual multivariate combinations without requiring every anomaly to have a supervised label.
- What is the biggest weakness? Synthetic-to-real domain gap, limited recall and unvalidated thresholds.
- How would production integration work? Governed read-only telemetry ingestion, asset-specific validation, calibrated alarms, operator review and security controls, never direct automatic trips from this prototype.
