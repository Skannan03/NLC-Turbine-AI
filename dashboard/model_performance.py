from pathlib import Path
import json
import pandas as pd
import streamlit as st
def render(root):
    st.subheader('Model Performance')
    st.caption('Synthetic evaluation only; not evidence of real plant reliability.')
    p=Path(root)/'reports/independent_evaluation.json'
    if not p.exists():st.warning('Missing reports/independent_evaluation.json');return
    runs=json.loads(p.read_text()).get('runs',{})
    rows=[]
    for name,run in runs.items():
        entry={'Scenario':name,'F1':run['anomaly']['f1'],'Precision':run['anomaly']['precision'],'Recall':run['anomaly']['recall']}
        for sensor,v in run['forecast'].items():
            entry[sensor+' LSTM MAE']=v['lstm']['mae'];entry[sensor+' baseline MAE']=v['persistence']['mae']
        rows.append(entry)
    st.dataframe(pd.DataFrame(rows),use_container_width=True)
    st.caption('Compare LSTM against persistence baseline before claiming an improvement.')
