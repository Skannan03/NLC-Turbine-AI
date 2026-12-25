from utils.alert_engine import evaluate_reading
base={'bearing_temp_c':63,'vibration_mm_s':1.5,'shaft_speed_rpm':3000,'steam_pressure_bar':105,'oil_temp_c':43,'oil_pressure_bar':4.2,'turbine_load_mw':145}
assert evaluate_reading(base)['severity']=='normal'
assert evaluate_reading({**base,'bearing_temp_c':74})['severity']=='warning'
assert evaluate_reading({**base,'vibration_mm_s':5})['severity']=='critical'
assert evaluate_reading(base,anomaly=True)['severity']=='warning'
assert evaluate_reading({**base,'oil_pressure_bar':None})['severity']=='warning'
assert evaluate_reading(base,forecast=(58,1.5))['severity']=='warning'
print('All six alert engine checks passed')
