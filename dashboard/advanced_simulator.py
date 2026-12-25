"""Advanced synthetic turbine simulator with trained LSTM and Isolation Forest inference."""
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
import streamlit as st
import plotly.graph_objects as go
from utils.alert_engine import SENSORS,evaluate_reading

LABELS={'bearing_temp_c':'Bearing temperature (C)','vibration_mm_s':'Vibration (mm/s)','shaft_speed_rpm':'Shaft speed (RPM)','steam_pressure_bar':'Steam pressure (bar)','oil_temp_c':'Oil temperature (C)','oil_pressure_bar':'Oil pressure (bar)','turbine_load_mw':'Turbine load (MW)'}
SCENARIOS={
    'Normal':{},
    'Bearing overheating':{'bearing_temp_c':9.0,'oil_temp_c':3.0,'vibration_mm_s':.4},
    'Excessive vibration':{'vibration_mm_s':4.0,'bearing_temp_c':1.5},
    'Lubrication issue':{'oil_pressure_bar':-1.5,'oil_temp_c':8.0,'bearing_temp_c':5.0,'vibration_mm_s':.8},
    'Pressure instability':{'steam_pressure_bar':12.0,'shaft_speed_rpm':16.0,'vibration_mm_s':.8},
    'Combined fault':{'bearing_temp_c':9.0,'vibration_mm_s':4.0,'oil_pressure_bar':-1.4,'oil_temp_c':7.0},
}

@st.cache_resource(show_spinner='Loading trained AI models...')
def models(root):
    from tensorflow.keras.models import load_model
    root=Path(root)
    return (load_model(root/'models/lstm_model.keras'),joblib.load(root/'models/isolation_forest.joblib'),joblib.load(root/'data/processed/sensor_scaler.joblib'))

@st.cache_data(show_spinner=False)
def load_base(path):
    df=pd.read_csv(path,parse_dates=['timestamp']).sort_values('timestamp').reset_index(drop=True)
    if len(df)<61:raise ValueError('At least 61 chronological sensor rows are required')
    if df[SENSORS].isna().any().any():raise ValueError('Use a cleaned Phase 2 CSV without missing sensor values')
    return df

def simulate(base,scenario,intensity,onset,manual):
    """Create a 61-reading history; score final reading using previous 60 only."""
    sample=base.copy();n=len(sample)
    ramp=np.zeros(n)
    start=max(0,n-int(onset))
    ramp[start:]=np.linspace(0,1,n-start)
    for sensor,delta in SCENARIOS[scenario].items():
        sample[sensor]=sample[sensor].to_numpy()+delta*intensity*ramp
    for sensor,delta in manual.items():
        sample[sensor]=sample[sensor].to_numpy()+delta*intensity*ramp
    return sample

def render(root=None):
    root=Path(root) if root is not None else Path(__file__).resolve().parents[1]
    st.subheader('Advanced Turbine Digital Twin Simulator')
    st.warning('SIMULATION ONLY: AI predictions and thresholds are not validated against real turbine equipment. No operational decisions.')
    data_file=root/'data/processed/test_clean.csv'
    if not data_file.exists():st.error(f'Missing cleaned dataset: {data_file}');return
    try:base=load_base(str(data_file))
    except Exception as e:st.error(str(e));return
    st.caption('Select a historical 61-minute baseline. Faults are added gradually, then both trained models analyze the resulting readings.')
    c1,c2,c3=st.columns(3)
    with c1:scenario=st.selectbox('Fault scenario',list(SCENARIOS))
    with c2:intensity=st.slider('Fault intensity multiplier',0.0,2.0,1.0,.1)
    with c3:onset=st.slider('Fault onset duration (minutes)',1,61,30)
    end=st.slider('Baseline end row',60,len(base)-1,len(base)-1)
    with st.expander('Advanced sensor adjustments (added at full intensity)'):
        manual={}
        for sensor,label in LABELS.items():
            manual[sensor]=st.number_input(f'{label}: additional change',value=0.0,step=.1,key='advanced_'+sensor)
    sample=simulate(base.iloc[end-60:end+1].copy(),scenario,intensity,onset,manual)
    try:
        lstm,forest,scaler=models(str(root))
        z=scaler.transform(sample[SENSORS])
        predicted_scaled=lstm.predict(z[:60][None,:,:].astype('float32'),verbose=0)[0]
        forecast=predicted_scaled*scaler.scale_[:2]+scaler.mean_[:2]
        anomalous=bool(forest.predict(z[-1:])[0]==-1)
        anomaly_score=float(forest.decision_function(z[-1:])[0])
        current=sample.iloc[-1].to_dict()
        alert=evaluate_reading(current,forecast=forecast,anomaly=anomalous)
    except Exception as e:
        st.error(f'Model inference failed: {e}. Verify trained models and Phase 2 scaler exist.');return
    st.markdown('### AI analysis of simulated operating condition')
    a,b,c,d=st.columns(4)
    a.metric('Bearing temperature',f"{current['bearing_temp_c']:.2f} C")
    b.metric('Predicted bearing temperature',f'{forecast[0]:.2f} C')
    c.metric('Vibration',f"{current['vibration_mm_s']:.2f} mm/s")
    d.metric('Predicted vibration',f'{forecast[1]:.2f} mm/s')
    st.write('**Alert severity:**',alert['severity'].upper())
    st.write('**Isolation Forest:**','ANOMALY' if anomalous else 'No anomaly flagged',f'(decision score {anomaly_score:.3f}; negative means anomaly)')
    for reason in alert['reasons']:st.write('• '+reason)
    st.markdown('**Suggested inspections**')
    for recommendation in alert['recommendations']:st.write('• '+recommendation)
    fig=go.Figure()
    for sensor in ['bearing_temp_c','vibration_mm_s']:
        fig.add_trace(go.Scatter(x=sample.timestamp,y=sample[sensor],name=LABELS[sensor],mode='lines'))
    fig.update_layout(title='Simulated 61-minute sensor history',template='plotly_dark',height=350)
    st.plotly_chart(fig,use_container_width=True)
    st.download_button('Download scenario CSV',sample.to_csv(index=False).encode(),file_name='simulated_turbine_scenario.csv',mime='text/csv')
    st.caption('LSTM forecasts the final minute from the preceding 60 simulated readings. Isolation Forest scores the final reading. Both models were trained on synthetic data. This is a prototype, not a validated digital twin.')

if __name__=='__main__':
    st.set_page_config(page_title='NLC TURBINE AI | Advanced Simulator',layout='wide')
    render()
