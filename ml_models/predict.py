import argparse
from pathlib import Path
import joblib,numpy as np,pandas as pd
SENSORS=['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']
def main():
    p=argparse.ArgumentParser();p.add_argument('--input',default='data/processed/test_clean.csv');p.add_argument('--data',default='data/processed');a=p.parse_args()
    from tensorflow.keras.models import load_model
    df=pd.read_csv(a.input); scaler=joblib.load(Path(a.data)/'sensor_scaler.joblib'); forest=joblib.load('models/isolation_forest.joblib'); lstm=load_model('models/lstm_model.keras')
    if len(df)<61: raise ValueError('At least 61 readings required for a 60-step prediction')
    z=scaler.transform(df[SENSORS]); forecast=lstm.predict(z[-61:-1][None,:,:],verbose=0)[0]*scaler.scale_[:2]+scaler.mean_[:2]
    is_anomaly=forest.predict(z[-1:])[0]==-1
    print({'timestamp':df.timestamp.iloc[-1],'predicted_bearing_temp_c':round(float(forecast[0]),3),'predicted_vibration_mm_s':round(float(forecast[1]),3),'current_anomaly':bool(is_anomaly),'note':'Simulated decision support only'})
if __name__=='__main__':main()
