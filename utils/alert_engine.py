"""NLC TURBINE AI simulated decision-support alert engine; NOT plant safety logic."""
from dataclasses import dataclass, asdict
import numpy as np

SENSORS=['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']
# ILLUSTRATIVE demo-only values, not equipment protection or NLC limits.
LIMITS={
    'bearing_temp_c':(70.0,77.0,'high'),
    'vibration_mm_s':(3.0,4.5,'high'),
    'oil_temp_c':(48.0,52.0,'high'),
    'oil_pressure_bar':(3.5,3.0,'low'),
    'steam_pressure_bar':(112.0,118.0,'high'),
}
INSPECTIONS={
    'bearing_temp_c':'Check bearing lubrication and cooling; verify temperature sensor.',
    'vibration_mm_s':'Review vibration spectrum, alignment, imbalance and sensor mounting.',
    'oil_temp_c':'Check lubricant condition and oil cooler performance.',
    'oil_pressure_bar':'Verify oil-pressure instrument, pump and lubrication circuit.',
    'steam_pressure_bar':'Review steam control and pressure instrumentation.',
    'forecast_residual':'Review trend history and confirm sensor calibration before investigation.',
    'isolation_forest':'Review multivariate sensor trends and operating load; inspect only after verification.',
    'data_quality':'Check telemetry quality, missing values and sensor communication.'
}

def evaluate_reading(reading, forecast=None, anomaly=False, residual_limits=(2.5,0.45)):
    """Return explainable alert. forecast=(predicted bearing C, vibration mm/s).

    Missing/non-finite sensors are flagged, not silently treated as normal.
    """
    reasons=[]; flags=[]; severity='normal'
    def elevate(level):
        nonlocal severity
        if {'normal':0,'warning':1,'critical':2}[level]>{'normal':0,'warning':1,'critical':2}[severity]: severity=level
    for sensor in SENSORS:
        val=reading.get(sensor)
        try: good=np.isfinite(float(val))
        except (TypeError,ValueError): good=False
        if not good:
            flags.append('data_quality');reasons.append(f'{sensor}: missing or invalid reading');elevate('warning');continue
        if sensor not in LIMITS: continue
        warning,critical,direction=LIMITS[sensor];v=float(val)
        level=('critical' if v>=critical else 'warning' if v>=warning else None) if direction=='high' else ('critical' if v<=critical else 'warning' if v<=warning else None)
        if level:
            elevate(level);flags.append(sensor);reasons.append(f'{sensor}={v:.3f}: {level} illustrative {direction} threshold')
    if forecast is not None:
        for i,sensor in enumerate(SENSORS[:2]):
            try:
                residual=abs(float(reading[sensor])-float(forecast[i]))
                if np.isfinite(residual) and residual>residual_limits[i]:
                    elevate('warning');flags.append('forecast_residual');reasons.append(f'{sensor}: actual/forecast difference {residual:.3f} exceeds demo limit {residual_limits[i]}')
            except (KeyError,TypeError,ValueError,IndexError): pass
    if anomaly:
        elevate('warning');flags.append('isolation_forest');reasons.append('Isolation Forest flagged unusual multivariate conditions')
    inspections=list(dict.fromkeys(INSPECTIONS[f] for f in flags))
    if not reasons: reasons=['No demo alert conditions detected']
    return {'severity':severity,'reasons':reasons,'recommendations':inspections or ['Continue monitoring simulated trends.'],'model_anomaly':bool(anomaly),'forecast_bearing_temp_c':None if forecast is None else round(float(forecast[0]),3),'forecast_vibration_mm_s':None if forecast is None else round(float(forecast[1]),3),'disclaimer':'Simulated decision support only. Not an NLC alarm, trip or maintenance authorization.'}
