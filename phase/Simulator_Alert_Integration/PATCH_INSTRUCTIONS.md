# Connect Simulator Alerts to Fault Analysis and Maintenance

Copy these new files into your **main** `nlc-turbine-ai` project, preserving folders:

- `utils/simulator_alert_store.py`
- `dashboard/simulator_alerts.py`
- `dashboard/simulator_maintenance.py`

## 1. Edit `dashboard/live_simulator.py`

Add this import at the top:

```python
from utils.simulator_alert_store import save_alert
```

Locate the existing lines inside `render()`:

```python
anomaly=bool(forest.predict(z[-1:])[0]==-1)
alert=evaluate_reading(window.iloc[-1].to_dict(),forecast=pred,anomaly=anomaly)
```

Immediately after them, **inside the same try block**, add:

```python
if alert['severity'] in ('warning', 'critical'):
    save_alert(
        turbine_id=str(window.turbine_id.iloc[-1]),
        timestamp=str(window.timestamp.iloc[-1]),
        scenario=state.live_scenario,
        alert=alert,
        actual=window.iloc[-1].to_dict(),
        forecast=pred,
    )
```

## 2. Edit `app.py`: Fault Analysis

Find the existing `elif page == 'Fault Analysis':` section. Keep its existing code. **At the end of that section**, before the next `elif`, add (indented 4 spaces):

```python
    from dashboard.simulator_alerts import render as render_simulator_alerts
    st.divider()
    render_simulator_alerts()
```

## 3. Edit `app.py`: Maintenance

Find the `elif page == 'Maintenance':` section. Before its existing maintenance-log rendering, add:

```python
    from dashboard.simulator_maintenance import render as render_simulator_maintenance
    render_simulator_maintenance()
    st.divider()
```

Keep the existing `dashboard.maintenance.render(str(row.turbine_id))` call so inspection notes can still be saved. Note: notes are linked to an alert by including its short ID in the note; the underlying JSON schema has not been changed.

## 4. Run and test

```powershell
python -m streamlit run app.py
```

1. Simulator: select Bearing overheating, intensity 1.0 or greater; advance to a Warning/Critical result.
2. Fault Analysis: scroll to **Live Simulator Alert History** and confirm the new record appears.
3. Maintenance: choose that record under **Simulator Alerts for Maintenance Review**; read reasons and suggestions.
4. Add an inspection note containing the short alert ID; save it.
5. Restart the local app and confirm the saved alert remains.

Saved alerts are in `data/simulator_alerts.json`, separate from `reports/alert_history.json`. Only Warning/Critical events are saved, and identical reruns are deduplicated. This local JSON store is intended for a single-user demo; it is not reliable durable or multi-user storage on Streamlit Community Cloud. Do not store real plant data or personal information.
