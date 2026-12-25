"""Single-user local JSON storage for synthetic simulator alerts."""
from pathlib import Path
from datetime import datetime, timezone
import json, os, tempfile, uuid

PATH = Path(__file__).resolve().parents[1] / 'data' / 'simulator_alerts.json'

def list_alerts():
    if not PATH.exists():
        return []
    rows = json.loads(PATH.read_text(encoding='utf-8'))
    if not isinstance(rows, list):
        raise ValueError('Invalid simulator alert file')
    return rows

def save_alert(turbine_id, timestamp, scenario, alert, actual, forecast):
    if alert['severity'] not in ('warning', 'critical'):
        return None
    rows = list_alerts()
    # Deduplicate repeated Streamlit reruns of the same simulated condition.
    key = f'{turbine_id}|{timestamp}|{scenario}|{alert["severity"]}|{round(float(actual["bearing_temp_c"]), 3)}|{round(float(actual["vibration_mm_s"]), 3)}'
    for row in rows:
        if row.get('event_key') == key:
            return row
    record = {
        'id': str(uuid.uuid4()), 'event_key': key,
        'created_at': datetime.now(timezone.utc).isoformat(),
        'timestamp': str(timestamp), 'turbine_id': str(turbine_id),
        'scenario': scenario, 'severity': alert['severity'],
        'reasons': alert['reasons'], 'recommendations': alert['recommendations'],
        'model_anomaly': bool(alert['model_anomaly']),
        'actual_bearing_temp_c': float(actual['bearing_temp_c']),
        'actual_vibration_mm_s': float(actual['vibration_mm_s']),
        'predicted_bearing_temp_c': float(forecast[0]),
        'predicted_vibration_mm_s': float(forecast[1]),
        'source': 'live_simulator',
    }
    rows.append(record)
    PATH.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.simulator_alerts_', dir=PATH.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(rows, f, indent=2)
        os.replace(tmp, PATH)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return record
