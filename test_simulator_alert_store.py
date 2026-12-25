import tempfile
from pathlib import Path
from utils import simulator_alert_store as store

def test_save_and_dedupe():
    original = store.PATH
    with tempfile.TemporaryDirectory() as tmp:
        store.PATH = Path(tmp) / 'alerts.json'
        try:
            alert = {'severity': 'critical', 'reasons': ['demo threshold'], 'recommendations': ['inspect sensor'], 'model_anomaly': False}
            actual = {'bearing_temp_c': 84, 'vibration_mm_s': 1.5}
            a = store.save_alert('T-001', '2026-01-01 00:00:00', 'Bearing overheating', alert, actual, (63, 1.5))
            b = store.save_alert('T-001', '2026-01-01 00:00:00', 'Bearing overheating', alert, actual, (63, 1.5))
            assert a['id'] == b['id']
            assert len(store.list_alerts()) == 1
        finally:
            store.PATH = original
if __name__ == '__main__':
    test_save_and_dedupe()
    print('Simulator alert storage test passed')
