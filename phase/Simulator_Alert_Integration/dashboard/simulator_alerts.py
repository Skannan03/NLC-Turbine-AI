import pandas as pd
import streamlit as st
from utils.simulator_alert_store import list_alerts

def render():
    st.subheader('Live Simulator Alert History')
    rows = list_alerts()
    if not rows:
        st.info('No simulator warnings or critical alerts saved yet. Inject a fault in Simulator.')
        return
    table = pd.DataFrame([{
        'Alert ID': r['id'][:8], 'Timestamp': r['timestamp'],
        'Scenario': r['scenario'], 'Severity': r['severity'].upper(),
        'Reasons': '; '.join(r['reasons']),
    } for r in reversed(rows)])
    st.dataframe(table, use_container_width=True, hide_index=True)
    st.caption(f'{len(rows)} saved simulator alerts. Local demonstration storage only.')
