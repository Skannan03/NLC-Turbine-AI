"""Interactive replay of synthetic sensor rows with live model inference."""
from utils.simulator_alert_store import save_alert
from pathlib import Path
import pandas as pd
import numpy as np
import joblib
import streamlit as st
import plotly.graph_objects as go
from utils.alert_engine import SENSORS,evaluate_reading

@st.cache_resource
def get_models(root):
    from tensorflow.keras.models import load_model
    p=Path(root)
    return load_model(p/'models/lstm_model.keras'),joblib.load(p/'models/isolation_forest.joblib'),joblib.load(p/'data/processed/sensor_scaler.joblib')

@st.cache_data
def get_data(path):
    return pd.read_csv(path,parse_dates=['timestamp']).sort_values('timestamp').reset_index(drop=True)

def render(root):
    root=Path(root)
    st.subheader('Live Synthetic Turbine Simulator')
    st.caption('Synthetic demonstration only. Not plant monitoring or protection.')
    file=root/'data/processed/test_clean.csv'
    if not file.exists():st.error('Missing data/processed/test_clean.csv');return
    df=get_data(str(file))
    if len(df)<61:st.error('Need 61 or more sensor rows');return
    state=st.session_state
    if 'live_index' not in state:state.live_index=60
    if 'live_running' not in state:state.live_running=False
    if 'live_scenario' not in state:state.live_scenario='Normal'
    scenarios={'Normal':{},'Bearing overheating':{'bearing_temp_c':12,'oil_temp_c':5},'Excessive vibration':{'vibration_mm_s':4},'Lubrication issue':{'oil_pressure_bar':-1.5,'oil_temp_c':8,'bearing_temp_c':6},'Pressure instability':{'steam_pressure_bar':14},'Combined fault':{'bearing_temp_c':12,'vibration_mm_s':4,'oil_pressure_bar':-1.5}}
    a,b,c=st.columns(3)
    if a.button('Start',use_container_width=True):state.live_running=True
    if b.button('Pause',use_container_width=True):state.live_running=False
    if c.button('Reset',use_container_width=True):state.live_running=False;state.live_index=60
    state.live_scenario=st.selectbox('Inject scenario',list(scenarios),index=list(scenarios).index(state.live_scenario))
    intensity=st.slider('Fault intensity',0.0,2.0,1.0,.1)
    speed=st.slider('Seconds per step',1,10,2)
    if state.live_running:
        if state.live_index>=len(df)-1:state.live_running=False
        else:state.live_index+=1
    idx=state.live_index
    window=df.iloc[idx-60:idx+1].copy()
    # Inject fault only into current reading; forecast is strictly based on preceding 60 readings.
    for sensor,delta in scenarios[state.live_scenario].items():window.loc[window.index[-1],sensor]+=delta*intensity
    if window[SENSORS].isna().any().any():st.error('Missing sensor values; use cleaned data');return
    try:
        lstm,forest,scaler=get_models(str(root))
        z=scaler.transform(window[SENSORS])
        pred=lstm.predict(z[:60][None].astype('float32'),verbose=0)[0]*scaler.scale_[:2]+scaler.mean_[:2]
        anomaly=bool(forest.predict(z[-1:])[0]==-1)
        alert=evaluate_reading(window.iloc[-1].to_dict(),forecast=pred,anomaly=anomaly)
        if alert['severity'] in ('warning', 'critical'):
            save_alert(
        turbine_id=str(window.turbine_id.iloc[-1]),
        timestamp=str(window.timestamp.iloc[-1]),
        scenario=state.live_scenario,
        alert=alert,
        actual=window.iloc[-1].to_dict(),
        forecast=pred,
            )
    except Exception as exc:st.error(f'Model inference error: {exc}');return
    st.write(f'**Step:** {idx+1}/{len(df)} | **Timestamp:** {window.timestamp.iloc[-1]} | **Severity:** {alert["severity"].upper()}')
    cols=st.columns(4)
    cols[0].metric('Bearing °C',f'{window.bearing_temp_c.iloc[-1]:.2f}')
    cols[1].metric('Predicted °C',f'{pred[0]:.2f}')
    cols[2].metric('Vibration mm/s',f'{window.vibration_mm_s.iloc[-1]:.2f}')
    cols[3].metric('Predicted mm/s',f'{pred[1]:.2f}')
    st.write('**Isolation Forest:**','Anomaly' if anomaly else 'Not flagged')
    for reason in alert['reasons']:st.write('• '+reason)
    for rec in alert['recommendations']:st.write('Inspection suggestion: '+rec)
    fig=go.Figure()
    for key in ['bearing_temp_c','vibration_mm_s']:fig.add_trace(go.Scatter(x=window.timestamp,y=window[key],name=key))
    fig.update_layout(template='plotly_dark',height=320)
    st.plotly_chart(fig,use_container_width=True)
    if state.live_running:
        import time
        time.sleep(speed)
        st.rerun()
