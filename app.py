"""
NLC TURBINE AI
AI-Powered Predictive Maintenance Dashboard

Synthetic turbine monitoring and fault detection prototype.
"""

from pathlib import Path
import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NLC TURBINE AI | Dashboard",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# 2. DASHBOARD STYLING
# ============================================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #0b1321;
        color: #e5edf8;
    }

    .block-container {
        padding-top: 1.6rem;
    }

    [data-testid="stMetric"] {
        background-color: #17253a;
        padding: 15px;
        border: 1px solid #29405b;
        border-radius: 12px;
    }

    h1, h2, h3 {
        color: #e9f4ff !important;
    }

    .demo-warning {
        padding: 12px 15px;
        background-color: #332d16;
        border: 1px solid #8b7428;
        border-radius: 8px;
        color: #ffe49a;
        margin-bottom: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. PROJECT CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent

SENSORS = {
    "bearing_temp_c": "Bearing Temperature (°C)",
    "vibration_mm_s": "Vibration (mm/s)",
    "shaft_speed_rpm": "Shaft Speed (RPM)",
    "steam_pressure_bar": "Steam Pressure (bar)",
    "oil_temp_c": "Oil Temperature (°C)",
    "oil_pressure_bar": "Oil Pressure (bar)",
    "turbine_load_mw": "Turbine Load (MW)",
}


# ============================================================
# 4. DATA LOADING
# ============================================================

@st.cache_data(show_spinner=False)
def load_data(path):

    df = pd.read_csv(
        path,
        parse_dates=["timestamp"]
    )

    required = [
        "timestamp",
        "turbine_id",
        *SENSORS.keys()
    ]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Dataset missing columns: {missing}"
        )

    return (
        df.sort_values("timestamp")
        .reset_index(drop=True)
    )


@st.cache_data(show_spinner=False)
def load_json(path):

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


# ============================================================
# 5. DASHBOARD HEADER
# ============================================================

st.title("⚙️ NLC TURBINE AI")

st.caption(
    "AI-Powered Predictive Maintenance "
    "and Intelligent Fault Detection System"
)




# ============================================================
# 6. AVAILABLE DATASETS
# ============================================================

sources = {
    "Test Dataset":
        ROOT / "data/processed/test_clean.csv",

    "Training Dataset":
        ROOT / "data/processed/train_clean.csv",

    "Validation Dataset":
        ROOT / "data/processed/validation_clean.csv",
}


evaluation_folder = ROOT / "data/evaluation"

if evaluation_folder.exists():

    for file in sorted(
        evaluation_folder.glob("scenario_*.csv")
    ):

        sources[file.stem] = file


available = {
    name: path
    for name, path in sources.items()
    if path.exists()
}


if not available:

    st.error(
        "No datasets found. Check data/processed/"
    )

    st.stop()


# ============================================================
# 7. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.header("⚙️ Control Panel")

    choice = st.selectbox(
        "Select Dataset",
        list(available.keys())
    )

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Sensor Monitoring",
            "AI Predictions",
            "Fault Analysis",
            "Model Performance",
            "Maintenance",
            "Simulator",
        ],
    )

    st.divider()

    st.caption(
        "NLC TURBINE AI | Industrial AI Prototype"
    )


# ============================================================
# 8. LOAD SELECTED DATA
# ============================================================

try:

    df = load_data(
        str(available[choice])
    )

except Exception as error:

    st.error(
        f"Unable to load dataset: {error}"
    )

    st.stop()


if df.empty:

    st.error("Selected dataset is empty.")

    st.stop()


index = st.sidebar.slider(
    "Timeline Position",
    min_value=0,
    max_value=len(df) - 1,
    value=len(df) - 1,
)


row = df.iloc[index]

history = df.iloc[
    max(0, index - 499):index + 1
]


# ============================================================
# 9. LOAD ALERT HISTORY
# ============================================================

alerts_path = (
    ROOT / "reports/alert_history.json"
)

alerts = []

if alerts_path.exists():

    alerts = load_json(alerts_path)


if not isinstance(alerts, list):

    alerts = []


matching = []

if choice == "Test Dataset":

    matching = [
        alert
        for alert in alerts
        if alert.get("timestamp") == str(row.timestamp)
        and alert.get("turbine_id") == str(row.turbine_id)
    ]


alert = matching[-1] if matching else None


# ============================================================
# 10. OVERVIEW PAGE
# ============================================================

if page == "Overview":

    st.subheader(
        "🏭 Turbine Operating Overview"
    )

    st.write(
        f"**Equipment:** {row.turbine_id}"
    )

    st.write(
        f"**Timestamp:** {row.timestamp}"
    )

    st.divider()

    columns = st.columns(4)

    metrics = [
        "bearing_temp_c",
        "vibration_mm_s",
        "turbine_load_mw",
        "oil_pressure_bar",
    ]

    for column, sensor in zip(columns, metrics):

        value = row[sensor]

        display_value = (
            f"{value:.2f}"
            if pd.notna(value)
            else "Missing"
        )

        column.metric(
            SENSORS[sensor],
            display_value
        )

    st.divider()

    if alert:

        severity = alert.get(
            "severity",
            "unknown"
        ).upper()

        if severity == "CRITICAL":

            st.error(
                f"🚨 Alert Severity: {severity}"
            )

        elif severity == "WARNING":

            st.warning(
                f"⚠️ Alert Severity: {severity}"
            )

        else:

            st.success(
                f"✅ Alert Severity: {severity}"
            )

    else:

        st.info(
            "No stored alert for this timestamp. "
            "This does not necessarily mean normal operation."
        )

    st.subheader(
        "📈 Temperature Trends"
    )

    fig = go.Figure()

    for sensor in [
        "bearing_temp_c",
        "oil_temp_c"
    ]:

        fig.add_trace(
            go.Scatter(
                x=history["timestamp"],
                y=history[sensor],
                mode="lines",
                name=SENSORS[sensor],
            )
        )

    fig.update_layout(
        template="plotly_dark",
        height=400,
        title="Turbine Temperature Monitoring",
        xaxis_title="Timestamp",
        yaxis_title="Temperature (°C)",
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# 11. SENSOR MONITORING PAGE
# ============================================================

elif page == "Sensor Monitoring":

    st.subheader(
        "📊 Sensor Monitoring"
    )

    selected = st.multiselect(
        "Select Sensors",
        list(SENSORS.keys()),
        default=[
            "bearing_temp_c",
            "vibration_mm_s"
        ],
        format_func=lambda sensor: SENSORS[sensor],
    )

    for sensor in selected:

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=history["timestamp"],
                y=history[sensor],
                mode="lines",
                name=SENSORS[sensor],
            )
        )

        fig.update_layout(
            title=SENSORS[sensor],
            template="plotly_dark",
            height=300,
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader(
        "Latest Sensor Readings"
    )

    st.dataframe(
        history[
            ["timestamp", *SENSORS.keys()]
        ].tail(30),
        use_container_width=True,
    )


# ============================================================
# 12. AI PREDICTIONS PAGE
# ============================================================

elif page == "AI Predictions":

    st.subheader(
        "🤖 LSTM Prediction Analysis"
    )

    st.caption(
        "Forecasts generated using the trained "
        "LSTM model on synthetic turbine data."
    )

    predictions_path = (
        ROOT / "reports/test_predictions.csv"
    )

    if predictions_path.exists():

        predictions = pd.read_csv(
            predictions_path,
            parse_dates=["timestamp"],
        )

        target = st.selectbox(
            "Prediction Target",
            [
                "Bearing Temperature",
                "Vibration"
            ]
        )

        if target == "Bearing Temperature":

            actual = "actual_bearing_c"

            predicted = "predicted_bearing_c"

            unit = "°C"

        else:

            actual = "actual_vibration_mm_s"

            predicted = "predicted_vibration_mm_s"

            unit = "mm/s"

        latest = predictions.tail(500)

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=latest["timestamp"],
                y=latest[actual],
                name="Actual",
                mode="lines",
            )
        )

        fig.add_trace(
            go.Scatter(
                x=latest["timestamp"],
                y=latest[predicted],
                name="Predicted",
                mode="lines",
            )
        )

        fig.update_layout(
            template="plotly_dark",
            height=450,
            title="Actual vs Predicted",
            yaxis_title=unit,
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.warning(
            "Prediction results not found. "
            "Run python ml_models/evaluate.py"
        )

    report_path = (
        ROOT / "reports/model_evaluation.json"
    )

    if report_path.exists():

        st.subheader(
            "Model Evaluation Results"
        )

        st.json(
            load_json(report_path)
        )


# ============================================================
# 13. FAULT ANALYSIS PAGE
# ============================================================

elif page == "Fault Analysis":

    st.subheader(
        "🚨 Fault Detection Analysis"
    )

    if "fault_type" in df.columns:

        st.subheader(
            "Fault Distribution"
        )

        distribution = (
            df["fault_type"]
            .value_counts()
        )

        st.bar_chart(distribution)

        faults = df[
            df["fault_type"] != "normal"
        ]

        st.subheader(
            "Detected Synthetic Fault Events"
        )

        st.dataframe(
            faults[
                [
                    "timestamp",
                    "fault_type",
                    "bearing_temp_c",
                    "vibration_mm_s",
                ]
            ].tail(100),
            use_container_width=True,
        )

    else:

        st.warning(
            "Fault labels are unavailable."
        )

    if alerts:

        st.subheader(
            "Stored AI Alert History"
        )

        alert_table = pd.DataFrame(
            [
                {
                    "Timestamp": item.get("timestamp"),
                    "Severity": item.get("severity"),
                    "Reasons": "; ".join(
                        item.get("reasons", [])
                    ),
                }
                for item in alerts
            ]
        )

        st.dataframe(
            alert_table.tail(100),
            use_container_width=True,
        )

    else:

        st.info(
            "Run python run_alerts.py "
            "to generate alert history."
        )
    from dashboard.simulator_alerts import render as render_simulator_alerts
    st.divider()
    render_simulator_alerts()

# ============================================================
# 14. MODEL PERFORMANCE PAGE
# ============================================================

elif page == "Model Performance":

    from dashboard.model_performance import (
        render as render_model_performance
    )

    render_model_performance(ROOT)


# ============================================================
# 15. MAINTENANCE PAGE
# ============================================================

elif page == "Maintenance":

    st.subheader(
        "🔧 Maintenance Management"
    )

    st.caption(
        "Inspection recommendations are simulated "
        "decision-support suggestions."
    )

    if alert:

        st.write(
            "**Current Alert Severity:**",
            alert.get(
                "severity",
                "unknown"
            ).upper()
        )

        st.markdown(
            "### Alert Reasons"
        )

        for reason in alert.get(
            "reasons",
            []
        ):

            st.write(
                "• " + reason
            )

        st.markdown(
            "### Suggested Inspections"
        )

        for recommendation in alert.get(
            "recommendations",
            []
        ):

            st.write(
                "• " + recommendation
            )

    elif alerts and choice == "Test Dataset":

        st.info(
            "No alert at the selected timestamp. "
            "Showing the latest stored test alert."
        )

        latest_alert = alerts[-1]

        st.write(
            "**Timestamp:**",
            latest_alert.get("timestamp")
        )

        for recommendation in latest_alert.get(
            "recommendations",
            []
        ):

            st.write(
                "• " + recommendation
            )

    else:

        st.info(
            "No matching stored alert is available."
        )

    st.divider()

    from dashboard.maintenance import (
        render as render_maintenance
    )

    render_maintenance(
        str(row.turbine_id)
    )
    from dashboard.simulator_maintenance import render as render_simulator_maintenance
    render_simulator_maintenance()
    st.divider()

# ============================================================
# 16. LIVE DIGITAL TWIN SIMULATOR
# ============================================================

elif page == "Simulator":

    from dashboard.live_simulator import (
        render as render_simulator
    )

    render_simulator(ROOT)


# ============================================================
# 17. FOOTER
# ============================================================

st.divider()

st.caption(
    "NLC TURBINE AI | AI-Powered Predictive Maintenance Prototype"
)

st.caption(
    "Synthetic data only | "
    "LSTM Forecasting | "
    "Isolation Forest | "
    "Intelligent Fault Detection"
)