import pytest
from utils.alert_engine import evaluate_reading
BASE={'bearing_temp_c':63.,'vibration_mm_s':1.5,'shaft_speed_rpm':3000.,'steam_pressure_bar':105.,'oil_temp_c':43.,'oil_pressure_bar':4.2,'turbine_load_mw':145.}
@pytest.mark.parametrize('changes,expected',[
 ({},'normal'),({'bearing_temp_c':74},'warning'),({'bearing_temp_c':79},'critical'),
 ({'vibration_mm_s':5.2},'critical'),({'oil_pressure_bar':2.8},'critical'),
 ({'steam_pressure_bar':120},'critical'),({'oil_temp_c':53},'critical'),
 ({'bearing_temp_c':None},'warning')])
def test_thresholds(changes,expected):
    result=evaluate_reading({**BASE,**changes})
    assert result['severity']==expected
    assert result['reasons'] and result['recommendations']

def test_anomaly():
    assert evaluate_reading(BASE,anomaly=True)['severity']=='warning'

def test_residual():
    assert evaluate_reading(BASE,forecast=(58.,1.5))['severity']=='warning'

def test_no_false_critical_from_anomaly():
    assert evaluate_reading(BASE,anomaly=True)['severity']!='critical'
