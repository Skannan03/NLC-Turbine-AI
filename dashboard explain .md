🎓 How to Explain the NLC TURBINE AI Dashboard to a College Student

The easiest approach is to open the Streamlit dashboard and explain each feature while demonstrating it.

Start with what the application does, then show how users interact with it.

1. Introduction: What Is This Dashboard?

Tell the student:

"Imagine you're an engineer working in a thermal power plant. Your job is to monitor a steam turbine and identify possible problems before they become serious.

Instead of checking sensor readings manually, we've developed a dashboard that displays turbine conditions, predicts future sensor values and identifies unusual behavior using machine learning.

Since we don't have actual power plant data, we've created simulated turbine data for this project."

Start the application

Open VS Code and run:

python -m streamlit run app.py


Open the local address displayed in the terminal, usually:

http://localhost:8501

Explain:

Python runs the application.
Streamlit creates the web interface.
app.py is the main dashboard program.
Plotly creates interactive charts.
2. Explain the Dashboard Pages
🏠 Page 1: Overview
What to show

Open Overview from the sidebar.

Explain:

"This is the main monitoring screen. It gives an engineer a quick summary of the turbine's current operating condition."

Point out:

Parameter	Explanation
Bearing Temperature	Shows how hot the turbine bearing is
Vibration	Measures mechanical vibration
Turbine Load	Shows the simulated power load
Oil Pressure	Indicates lubrication pressure
Temperature Chart	Shows how temperature changes over time
Demonstration

Move the Timeline Position slider.

Explain:

"When we move this slider, we're selecting a different historical timestamp. The displayed sensor readings and trends update accordingly."

Important: This page displays historical synthetic data, not live measurements from a real turbine.

📊 Page 2: Sensor Monitoring

Open Sensor Monitoring.

Explain:

"A turbine has several sensors. This page allows engineers to select individual sensors and study their behavior over time."

Demonstration
Select Bearing Temperature.
Select Vibration.
Observe the charts.
Select Steam Pressure.
Compare the trends.

Explain:

"Suppose bearing temperature increases gradually. An engineer can use this graph to investigate whether the increase is related to load, lubrication or another operating condition."

What the student learns
Time-series analysis
Sensor monitoring
Interactive visualization
Identifying trends
🤖 Page 3: AI Predictions

Open AI Predictions.

This is one of the most important pages.

Explain LSTM simply

"LSTM is a type of neural network that learns patterns from historical data.

In our project, it looks at the previous 60 sensor readings and predicts the next bearing temperature and vibration values."

Explain the graph

The chart contains:

Actual: The simulated sensor reading.
Predicted: The value estimated by the LSTM model.

For example:

Value	Temperature
Actual	70.5°C
Predicted	69.8°C
Difference	0.7°C

Explain:

"The difference between the actual and predicted reading is called the prediction error or residual. If the difference becomes unusually large, it may indicate abnormal behavior."

The example above is illustrative, not a specific dashboard result.

What the student learns
Machine learning forecasting
LSTM
Actual versus predicted values
Prediction errors
🚨 Page 4: Fault Analysis

Open Fault Analysis.

Explain:

"This page shows the abnormal operating conditions included in our synthetic dataset."

The simulated faults include:

Bearing overheating
Excessive vibration
Lubrication issues
Pressure instability
Sensor spikes
Demonstration

Show the fault distribution chart.

Explain:

"The chart tells us how many records belong to each simulated fault category."

Then show the alert history.

Explain:

"The alert engine uses sensor thresholds, LSTM prediction errors and Isolation Forest anomaly detection to identify conditions that may require investigation."

Important distinction: The fault labels come from the synthetic data generator. The Isolation Forest independently flags unusual sensor combinations; it does not directly classify every fault type.

📈 Page 5: Model Performance

Open Model Performance.

Explain:

"Training a machine learning model is not enough. We need to evaluate how well it performs."

Explain the metrics
Metric	Simple meaning
MAE	Average forecasting error
Precision	How often flagged anomalies correspond to labelled faults
Recall	How many labelled faults the model detects
F1-score	Balance between precision and recall
Show your actual results

Across the three synthetic evaluation scenarios:

Metric	Approximate result
Isolation Forest Precision	86.85%
Isolation Forest Recall	60.31%
Isolation Forest F1	71.17%
Bearing LSTM MAE	0.666°C
Vibration LSTM MAE	0.094 mm/s

Explain:

"Our LSTM performed better than a simple persistence forecasting baseline on these simulated datasets.

Our Isolation Forest has relatively strong precision, but its recall is around 60%. This means it still misses many simulated fault records."

This is an important limitation to explain honestly.

🔧 Page 6: Maintenance

Open Maintenance.

Explain:

"Detecting an abnormal condition is only the first step. Engineers also need to investigate and document what they find."

Demonstration
Open the Maintenance page.
Review the available alert explanation.
Read the suggested inspections.
Enter a maintenance note.
Select a status.
Click Save.

Example note:

Simulated inspection:
Bearing temperature increased.

Suggested checks:
- Bearing lubrication
- Cooling system
- Temperature sensor validity

Status: Investigating


Explain:

"Our application stores these demonstration records locally using JSON files, so we don't need a separate database server."

Local JSON storage is suitable for a single-user demonstration. It may not persist reliably on cloud hosting.

⚙️ Page 7: Live Turbine Simulator

This is the best feature to demonstrate to the student.

Explain:

"Until now, we've been looking at historical simulated data. In this section, we can deliberately introduce an abnormal condition and observe how the AI system responds."

Demonstration 1: Normal Operation
Open Simulator.
Select Normal.
Click Reset.
Click Start.
Observe the readings and predictions.

Explain:

"The simulator moves through synthetic turbine readings. At each step, the system forecasts bearing temperature and vibration and checks the current sensor combination."

Demonstration 2: Bearing Overheating
Select Bearing overheating.
Set fault intensity to 1.0.
Click Start.
Observe the temperature reading.
Review the alert severity and reasons.

Explain:

"We are artificially increasing the bearing temperature. The system compares the modified reading with the LSTM forecast, checks the illustrative temperature threshold and runs Isolation Forest."

The alert outcome depends on the selected readings and model outputs.

Demonstration 3: Excessive Vibration
Select Excessive vibration.
Increase the fault intensity.
Observe the vibration value.
Check the anomaly result.
Review the suggested inspections.

Explain:

"Higher vibration may be associated with several mechanical conditions. Our application flags the simulated abnormal reading, but it cannot determine the exact mechanical cause."

Demonstration 4: Combined Fault

Select Combined fault.

Explain:

"Real equipment can exhibit multiple abnormal signals at the same time. This scenario changes several sensor readings together, allowing us to test how the alert engine responds."

Finally, click Pause and Reset.

3. Explain How app.py Works

After demonstrating the dashboard, open app.py in VS Code.

Explain the code in this order.

Step 1: Import libraries
from pathlib import Path
import json
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


Explain:

Path: Locates project files.
json: Reads saved alert information.
pandas: Loads and processes datasets.
plotly: Creates interactive charts.
streamlit: Builds the web application.
Step 2: Configure the dashboard
st.set_page_config(
    page_title="NLC TURBINE AI | Dashboard",
    page_icon="⚙️",
    layout="wide"
)


Explain:

"This controls the browser title, icon and page layout."

Step 3: Load the dataset
df = pd.read_csv(
    "data/processed/test_clean.csv"
)


Explain:

"This loads the cleaned synthetic sensor readings into a Pandas DataFrame, which works like a table."

Your actual application uses a cached loading function and supports multiple datasets.

Step 4: Create sidebar navigation
page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Sensor Monitoring",
        "AI Predictions",
        "Fault Analysis",
        "Model Performance",
        "Maintenance",
        "Simulator"
    ]
)


Explain:

"This creates the navigation menu. When the user selects a page, Streamlit displays the corresponding section."

Step 5: Display the selected page
if page == "Overview":
    st.subheader("Turbine Overview")

elif page == "Sensor Monitoring":
    st.subheader("Sensor Monitoring")


Explain:

"These conditions determine which dashboard content appears."

Step 6: Connect the simulator
elif page == "Simulator":
    from dashboard.live_simulator import render
    render(ROOT)


Explain:

"Instead of putting all simulator code inside app.py, we've placed it in a separate Python file. This makes the project easier to maintain."

Step 7: Explain Streamlit's rerun behavior

Tell the student:

"When a user changes a slider or clicks a button, Streamlit normally reruns the application script. We use caching to avoid repeatedly loading large datasets and models, and session state to remember things like whether the simulator is running."

This is especially important for understanding the Start, Pause and Reset controls.

4. Explain the Complete AI Workflow

Use this example:

Suppose the simulated turbine develops abnormal vibration.

The simulator changes the vibration reading.
The LSTM predicts the expected reading from the previous 60 observations.
The application calculates the difference between predicted and actual vibration.
Isolation Forest evaluates the current combination of seven sensor values.
The alert engine checks illustrative thresholds and model signals.
The dashboard displays the resulting alert and explanation.
The user can record an inspection note.

This demonstrates how the project's different components work together.

5. What Should the Student Remember?

By the end of the explanation, the student should understand these five points:

Purpose: The project demonstrates predictive maintenance using simulated turbine data.
LSTM: Predicts future bearing temperature and vibration.
Isolation Forest: Detects unusual combinations of sensor readings.
Streamlit: Makes the machine learning results interactive and understandable.
Simulator: Allows users to test synthetic abnormal conditions and observe the system's response.
🎯 Final Explanation to Give the Student

"NLC TURBINE AI is a complete machine learning demonstration project.

We started by generating synthetic turbine data, then cleaned and analyzed it.

We trained two machine learning models: LSTM for forecasting and Isolation Forest for anomaly detection.

We combined their outputs with threshold rules to generate explainable alerts.

Finally, we developed a Streamlit dashboard where users can monitor sensor readings, evaluate predictions, simulate faults and record maintenance inspections.

The main achievement is that we've connected data engineering, machine learning, software development and testing into one working application.

However, the system is still a prototype using synthetic data. It would require real equipment data and extensive engineering validation before any industrial use."

Teaching tip: Demonstrate each dashboard page first, then open the corresponding Python code. This helps a beginner connect what they see on the screen with how the application works.
