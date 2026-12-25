"""NLC TURBINE AI: interactive demonstration dashboard using synthetic data only."""
from pathlib import Path
import json
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title='NLC TURBINE AI | Demo',page_icon='⚙️',layout='wide')
st.markdown('''<style>
.stApp{background:#0b1321;color:#e5edf8}.block-container{padding-top:1.6rem}
[data-testid="stMetric"]{background:#17253a;padding:14px;border:1px solid #29405b;border-radius:12px}
h1,h2,h3{color:#e9f4ff!important} .demo{padding:10px 14px;background:#332d16;border:1px solid #8b7428;border-radius:8px;color:#ffe49a}
</style>''',unsafe_allow_html=True)
ROOT=Path(__file__).resolve().parent
SENSORS={'bearing_temp_c':'Bearing temperature (°C)','vibration_mm_s':'Vibration (mm/s)','shaft_speed_rpm':'Shaft speed (RPM)','steam_pressure_bar':'Steam pressure (bar)','oil_temp_c':'Oil temperature (°C)','oil_pressure_bar':'Oil pressure (bar)','turbine_load_mw':'Turbine load (MW)'}

@st.cache_data(show_spinner=False)
def load_data(path):
    df=pd.read_csv(path,parse_dates=['timestamp'])
    required=['timestamp','turbine_id',*SENSORS]
    if any(c not in df.columns for c in required):raise ValueError('Dataset missing required columns')
    return df.sort_values('timestamp').reset_index(drop=True)

@st.cache_data(show_spinner=False)
def load_json(path):
    return json.loads(path.read_text())

st.title('⚙️ NLC TURBINE AI')
st.caption('Predictive maintenance and intelligent fault detection | Industrial AI prototype')
st.markdown('<div class="demo">SIMULATED DEMONSTRATION DATA ONLY. Not actual NLC plant telemetry, validated turbine limits, or a plant protection system.</div>',unsafe_allow_html=True)

sources={'Test dataset':ROOT/'data/processed/test_clean.csv','Training dataset':ROOT/'data/processed/train_clean.csv','Validation dataset':ROOT/'data/processed/validation_clean.csv'}
for f in sorted((ROOT/'data/evaluation').glob('scenario_*.csv')) if (ROOT/'data/evaluation').exists() else []:sources[f.stem]=f
available={k:v for k,v in sources.items() if v.exists()}
if not available:st.error('No datasets found. Copy app.py to your main project root containing data/processed/*.csv.');st.stop()
with st.sidebar:
    st.header('Control panel')
    choice=st.selectbox('Dataset',list(available))
    page=st.radio('Navigation',['Overview','Sensor Monitoring','AI Predictions','Fault Analysis','Maintenance','Simulator'])
    st.caption('All sensor limits and scenario effects are illustrative.')
try:df=load_data(str(available[choice]))
except Exception as e:st.error(f'Unable to read dataset: {e}');st.stop()
index=st.sidebar.slider('Timeline position',min_value=0,max_value=len(df)-1,value=len(df)-1)
row=df.iloc[index];history=df.iloc[max(0,index-499):index+1]
alerts_path=ROOT/'reports/alert_history.json'; latest_path=ROOT/'reports/latest_alert.json'
alerts=load_json(alerts_path) if alerts_path.exists() else []
if not isinstance(alerts,list):alerts=[]
matching=[a for a in alerts if a.get('timestamp')==str(row.timestamp)] if choice=='Test dataset' else []
alert=matching[-1] if matching else None

if page=='Overview':
    st.subheader('Turbine operating overview')
    st.write(f"**Equipment:** {row.turbine_id}　 |　 **Timestamp:** {row.timestamp}")
    cols=st.columns(4)
    for col,key in zip(cols,['bearing_temp_c','vibration_mm_s','turbine_load_mw','oil_pressure_bar']):
        val=row[key];col.metric(SENSORS[key],f'{val:.2f}' if pd.notna(val) else 'Missing')
    if alert:st.info('Alert severity: '+alert.get('severity','unknown').upper())
    else:st.caption('No stored alert for this exact timestamp. Run `python run_alerts.py` for sampled test alerts; absence is not a Normal classification.')
    fig=go.Figure()
    for key in ['bearing_temp_c','oil_temp_c']:fig.add_trace(go.Scatter(x=history.timestamp,y=history[key],mode='lines',name=SENSORS[key]))
    fig.update_layout(title='Temperature trends',template='plotly_dark',height=350)
    st.plotly_chart(fig,use_container_width=True)

elif page=='Sensor Monitoring':
    st.subheader('Sensor monitoring')
    selected=st.multiselect('Select sensors',list(SENSORS),default=['bearing_temp_c','vibration_mm_s'],format_func=lambda k:SENSORS[k])
    for key in selected:
        fig=go.Figure(go.Scatter(x=history.timestamp,y=history[key],mode='lines',name=SENSORS[key]))
        fig.update_layout(title=SENSORS[key],template='plotly_dark',height=260,margin=dict(t=45,b=20))
        st.plotly_chart(fig,use_container_width=True)
    st.dataframe(history[['timestamp',*SENSORS]].tail(30),use_container_width=True)

elif page=='AI Predictions':
    st.subheader('LSTM forecast performance')
    st.caption('These are saved predictions from Phase 3, not new model inference inside Streamlit.')
    predictions=ROOT/'reports/test_predictions.csv'
    if predictions.exists():
        pred=load_data_predictions=str(predictions)
        p=pd.read_csv(pred,parse_dates=['timestamp'])
        key=st.selectbox('Forecast target',['bearing','vibration'])
        actual,predicted=('actual_bearing_c','predicted_bearing_c') if key=='bearing' else ('actual_vibration_mm_s','predicted_vibration_mm_s')
        last=p.tail(500)
        fig=go.Figure();fig.add_trace(go.Scatter(x=last.timestamp,y=last[actual],name='Actual'));fig.add_trace(go.Scatter(x=last.timestamp,y=last[predicted],name='Predicted'))
        fig.update_layout(template='plotly_dark',height=420,title='Actual vs predicted')
        st.plotly_chart(fig,use_container_width=True)
    else:st.warning('Run `python ml_models/evaluate.py` to generate reports/test_predictions.csv.')
    report=ROOT/'reports/model_evaluation.json'
    if report.exists():st.json(load_json(report))

elif page=='Fault Analysis':
    st.subheader('Simulated fault analysis')
    if 'fault_type' in df.columns:
        st.bar_chart(df.fault_type.value_counts())
        faults=df[df.fault_type!='normal']
        st.dataframe(faults[['timestamp','fault_type',*list(SENSORS)[:2]]].tail(100),use_container_width=True)
    else:st.warning('No fault labels in selected dataset.')
    if alerts:
        st.markdown('#### Stored alert history (test dataset only)')
        st.dataframe(pd.DataFrame([{'timestamp':a.get('timestamp'),'severity':a.get('severity'),'reasons':'; '.join(a.get('reasons',[]))} for a in alerts]).tail(100),use_container_width=True)
    else:st.info('Run `python run_alerts.py` to create alert history.')

elif page=='Maintenance':
    st.subheader('Maintenance recommendations')
    st.caption('Recommendations are inspection suggestions, not verified fault diagnoses or maintenance authorization.')
    if alert:
        st.write('**Severity:**',alert.get('severity','unknown').upper())
        st.write('**Reasons:**');[st.write('• '+r) for r in alert.get('reasons',[])]
        st.write('**Suggested inspections:**');[st.write('• '+r) for r in alert.get('recommendations',[])]
    elif alerts:
        st.info('No alert at the selected timestamp. Showing the latest stored alert instead.')
        a=alerts[-1];st.write('**Timestamp:**',a.get('timestamp'));st.write('**Severity:**',a.get('severity'))
        for rec in a.get('recommendations',[]):st.write('• '+rec)
    else:st.warning('No stored alerts. Run `python run_alerts.py` from the project root.')
    st.markdown('#### Inspection log (local session only)')
    if 'inspections' not in st.session_state:st.session_state.inspections=[]
    with st.form('inspection'):
        note=st.text_input('Inspection note');status=st.selectbox('Status',['Open','Investigating','Closed'])
        if st.form_submit_button('Add record'):
            if note.strip():st.session_state.inspections.append({'timestamp':str(row.timestamp),'status':status,'note':note.strip()})
            else:st.warning('Enter a note.')
    st.dataframe(pd.DataFrame(st.session_state.inspections),use_container_width=True)
    st.caption('Session-only entries are not persisted. Database integration comes later.')

elif page=='Simulator':
    st.subheader('Interactive turbine scenario simulator')
    st.caption('Adjust simulated readings to explore the Phase 4 rule engine. This page does not run LSTM or Isolation Forest inference.')
    from utils.alert_engine import evaluate_reading
    scenario=st.selectbox('Scenario',['Normal','Bearing overheating','Excessive vibration','Lubrication issue','Pressure instability'])
    demo={'bearing_temp_c':63.0,'vibration_mm_s':1.55,'shaft_speed_rpm':3000.0,'steam_pressure_bar':105.0,'oil_temp_c':43.0,'oil_pressure_bar':4.2,'turbine_load_mw':145.0}
    changes={'Normal':{},'Bearing overheating':{'bearing_temp_c':79,'oil_temp_c':49},'Excessive vibration':{'vibration_mm_s':5.2},'Lubrication issue':{'oil_pressure_bar':2.8,'oil_temp_c':53},'Pressure instability':{'steam_pressure_bar':120}}
    demo.update(changes[scenario])
    a,b=st.columns(2)
    for i,(key,label) in enumerate(SENSORS.items()):
        with (a if i%2==0 else b):demo[key]=st.number_input(label,value=float(demo[key]),step=.1,key='sim_'+key+'_'+scenario)
    result=evaluate_reading(demo)
    st.markdown('### Rule-based scenario result')
    st.write('**Severity:**',result['severity'].upper())
    for reason in result['reasons']:st.write('• '+reason)
    st.markdown('**Suggested inspections**')
    for rec in result['recommendations']:st.write('• '+rec)
    st.caption(result['disclaimer'])
