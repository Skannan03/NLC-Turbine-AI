import streamlit as st
from utils.simulator_alert_store import list_alerts

def render():
    st.subheader('Simulator Alerts for Maintenance Review')
    alerts = list(reversed(list_alerts()))
    if not alerts:
        st.info('No saved simulator alerts. Generate a warning or critical alert first.')
        return
    selected = st.selectbox(
        'Select simulator alert', range(len(alerts)),
        format_func=lambda i: f'{alerts[i]["timestamp"]} | {alerts[i]["severity"].upper()} | {alerts[i]["scenario"]} | {alerts[i]["id"][:8]}',
        key='maintenance_sim_alert'
    )
    a = alerts[selected]
    st.write('**Turbine:**', a['turbine_id'])
    st.write('**Severity:**', a['severity'].upper())
    st.write('**Detection reasons:**')
    for reason in a['reasons']:
        st.write('- ' + reason)
    st.write('**Suggested inspections:**')
    for suggestion in a['recommendations']:
        st.write('- ' + suggestion)
    st.caption('Use the Maintenance Log below to record an inspection note. Include alert ID ' + a['id'][:8] + ' in the note to associate it with this alert.')
