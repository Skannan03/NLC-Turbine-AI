import argparse, json
from pathlib import Path
import joblib, pandas as pd
from sklearn.ensemble import IsolationForest
SENSORS=['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']
def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',default='data/processed'); a=p.parse_args()
    root=Path(a.data); train=pd.read_csv(root/'train_clean.csv'); normal=train[train.fault_label==0]
    scaler=joblib.load(root/'sensor_scaler.joblib')
    model=IsolationForest(n_estimators=200,contamination=.02,random_state=42,n_jobs=-1)
    model.fit(scaler.transform(normal[SENSORS]))
    Path('models').mkdir(exist_ok=True); joblib.dump(model,'models/isolation_forest.joblib')
    print('Trained Isolation Forest on',len(normal),'normal-labelled training rows')
if __name__=='__main__':main()
