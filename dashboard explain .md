# NLC TURBINE AI: How to Explain and Demonstrate the Streamlit Dashboard

**Audience:** College students with little or no knowledge of industrial monitoring or machine learning  
**Application:** `app.py`  
**Purpose:** A step-by-step teaching and demonstration guide

> **Important:** All sensor readings, faults, thresholds and inspection suggestions in this project are simulated. This is not real NLC plant telemetry, a validated turbine digital twin or a plant protection system.

## 1. Start with the big picture

Say to the student:

> Imagine you're an engineer in a thermal power plant. You need to monitor a steam turbine and investigate unusual behavior. Our application displays simulated sensor readings, forecasts future values and flags abnormal patterns. We use synthetic data because we do not have authorized real plant data.

**What each technology does:**

- **Python:** Main programming language.
- **Streamlit:** Builds the interactive web dashboard.
- **Pandas:** Loads and processes sensor data.
- **Plotly:** Displays interactive charts.
- **TensorFlow/Keras:** Runs the LSTM forecasting model.
- **Scikit-learn:** Runs Isolation Forest anomaly detection.
- **JSON/CSV:** Stores demonstration data, results and local maintenance notes.

### Launch the application

Open VS Code in the project folder, activate the virtual environment and run:

```powershell
python -m streamlit run app.py
```

Open the local address shown in the terminal, usually `http://localhost:8501`. To stop Streamlit, press **Ctrl+C** in the terminal.

## 2. Dashboard walkthrough

### Page 1: Overview

**Say:**

> This is the main monitoring screen. It gives a quick summary of the selected turbine reading.

**Show:**

| Item | Simple explanation |
|---|---|
| Bearing temperature | How hot the turbine bearing is |
| Vibration | How much mechanical vibration is measured |
| Turbine load | Simulated power output/load |
| Oil pressure | Pressure in the lubrication system |
| Temperature trend | How readings change over time |

**Try:** Move the **Timeline Position** slider. Point out how the timestamp, cards and trends change. These are historical synthetic readings, not live plant data.

### Page 2: Sensor Monitoring

**Say:**

> A turbine has several sensors. This page lets us select individual measurements and compare their trends.

**Try:** Select bearing temperature, vibration and steam pressure. Observe their charts. Explain that an unusual trend may justify investigation, but does not prove a mechanical fault.

**Concepts learned:** Time-series data, trend visualization, interactive filters.

### Page 3: AI Predictions

**Say:**

> Our LSTM model looks at the previous 60 readings from seven sensors and predicts the next bearing temperature and vibration values.

**Explain the graph:**

- **Actual:** Simulated reading at that timestamp.
- **Predicted:** LSTM forecast.
- **Residual:** Absolute difference between actual and predicted.

**Illustrative example:** Actual temperature = 70.5 °C, predicted = 69.8 °C, absolute error = 0.7 °C. This example is not a particular dashboard result.

**Why it matters:** A large residual can support an investigation, but prediction error alone does not diagnose a fault.

### Page 4: Fault Analysis

**Say:**

> This page shows the abnormal scenarios intentionally included in the synthetic dataset.

**Show the simulated fault categories:**

1. Bearing overheating
2. Excessive vibration
3. Lubrication issue
4. Pressure instability
5. Sensor spike

**Try:** Show the fault distribution chart and alert history. Clarify that synthetic fault labels come from the generator, while Isolation Forest independently flags unusual sensor combinations. It does not directly classify every fault type.

### Page 5: Model Performance

**Say:**

> A machine learning model must be evaluated. We compare its predictions against actual simulated readings and a simple baseline.

| Metric | Meaning |
|---|---|
| MAE | Average absolute forecasting error; lower is better |
| Precision | Of flagged anomalies, the proportion that were labelled faults |
| Recall | Of labelled faults, the proportion detected |
| F1-score | Balance between precision and recall |

**Actual synthetic evaluation summary:**

| Metric | Approximate average |
|---|---:|
| Isolation Forest precision | 86.85% |
| Isolation Forest recall | 60.31% |
| Isolation Forest F1 | 71.17% |
| Bearing LSTM MAE | 0.666 °C |
| Vibration LSTM MAE | 0.094 mm/s |

**Explain honestly:** The LSTM beat a one-step persistence baseline on the three synthetic scenarios. Isolation Forest has fairly strong precision but misses many labelled fault records because recall is around 60%. These results do **not** establish real turbine reliability.

### Page 6: Maintenance

**Say:**

> Detecting a possible problem is only the first step. An engineer also needs to investigate and document observations.

**Try:**

1. Open the Maintenance page.
2. Review the available alert explanation and suggested inspections.
3. Enter an inspection note.
4. Select **Open**, **Investigating** or **Closed**.
5. Save the record.

**Example note:**

```text
Simulated inspection: Bearing temperature increased.
Suggested checks: lubrication, cooling and temperature sensor validity.
Status: Investigating
```

**Storage:** Local JSON is appropriate for a single-user demonstration. It may not persist on public cloud hosting and is not a production maintenance system.

### Page 7: Live Turbine Simulator

**Say:**

> This is the most interactive part. We can deliberately change simulated sensor values and observe how the trained models and alert rules respond.

**Test A: Normal operation**

1. Select **Normal**.
2. Click **Reset**, then **Start**.
3. Observe the readings, forecasts and anomaly status.

**Test B: Bearing overheating**

1. Select **Bearing overheating**.
2. Set fault intensity to 1.0.
3. Click **Start**.
4. Observe the modified bearing temperature, forecast, severity and reasons.

**Test C: Excessive vibration**

1. Select **Excessive vibration**.
2. Increase intensity.
3. Observe the vibration value and Isolation Forest result.

**Test D: Combined fault**

1. Select **Combined fault**.
2. Observe multiple changed sensors and the resulting explanation.
3. Click **Pause**, then **Reset**.

**Important technical detail:** The live replay uses the preceding 60 readings for the LSTM forecast, injects a fault into the current simulated reading, and scores that current reading with Isolation Forest. This is a synthetic fault-injection replay, not a calibrated physical turbine model. Outcomes depend on the selected readings and model outputs.

## 3. Explain `app.py` after showing the interface

### Step 1: Import libraries

```python
from pathlib import Path
import json
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
```

- `Path`: Finds project files.
- `json`: Reads stored alerts.
- `pandas`: Handles tabular sensor readings.
- `plotly`: Creates charts.
- `streamlit`: Creates the website.

### Step 2: Configure the page

```python
st.set_page_config(
    page_title="NLC TURBINE AI | Dashboard",
    page_icon="⚙️",
    layout="wide"
)
```

This controls the browser title, icon and page width.

### Step 3: Load sensor data

Simplified example:

```python
df = pd.read_csv("data/processed/test_clean.csv")
```

The real app uses a cached loading function and supports multiple datasets. A Pandas DataFrame is like a table with rows and columns.

### Step 4: Build navigation

```python
page = st.sidebar.radio(
    "Navigation",
    [
        "Overview", "Sensor Monitoring", "AI Predictions",
        "Fault Analysis", "Model Performance",
        "Maintenance", "Simulator"
    ]
)
```

The user selects which section to display.

### Step 5: Show a selected page

```python
if page == "Overview":
    st.subheader("Turbine Overview")
elif page == "Sensor Monitoring":
    st.subheader("Sensor Monitoring")
```

The conditions determine what the user sees.

### Step 6: Load the simulator module

```python
elif page == "Simulator":
    from dashboard.live_simulator import render
    render(ROOT)
```

The simulator is in a separate file to keep `app.py` manageable.

### Step 7: Understand Streamlit reruns

When a user changes a widget, Streamlit usually reruns the script. `st.cache_data` avoids repeatedly reading unchanged data, `st.cache_resource` helps reuse loaded models, and `st.session_state` remembers Start/Pause/Reset state between reruns.

## 4. Explain the complete AI workflow

**Example: Simulated excessive vibration**

1. The simulator changes the current vibration reading.
2. The LSTM forecasts expected vibration using the previous 60 readings.
3. The app calculates the difference between forecast and actual reading.
4. Isolation Forest evaluates the current seven-sensor combination.
5. The alert engine checks thresholds, forecast residuals and anomaly status.
6. The dashboard displays severity, reasons and inspection suggestions.
7. The user can record a maintenance note.

This is how data engineering, machine learning and the web application connect.

## 5. Five things the student should remember

1. **Purpose:** Demonstrate predictive maintenance using synthetic turbine readings.
2. **LSTM:** Forecasts next-minute bearing temperature and vibration.
3. **Isolation Forest:** Flags unusual combinations of sensor readings.
4. **Streamlit:** Makes the models interactive and understandable.
5. **Simulator:** Lets a user test synthetic fault conditions and review alerts.

## 6. Ready-to-say final explanation

> NLC TURBINE AI is a complete machine learning demonstration. We generated synthetic turbine data, cleaned and analyzed it, trained LSTM for forecasting and Isolation Forest for anomaly detection, and combined the model outputs with illustrative threshold rules to produce explainable alerts. We then built a Streamlit dashboard where users can monitor sensor trends, compare predictions, inject faults and record maintenance notes. The main achievement is connecting data engineering, machine learning, software development and testing into one working application. It remains a synthetic prototype and would need real equipment data and extensive engineering validation before industrial use.

## 7. Teaching tip

Demonstrate each dashboard page **first**, then open the corresponding Python code. A beginner understands code more easily when they have already seen what it produces.

**Project repository:** https://github.com/Skannan03/NLC-Turbine-AI
