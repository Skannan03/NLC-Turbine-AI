from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
import joblib
from importlib.machinery import SourceFileLoader

SENSORS=['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']

def windows(df, scaler, lookback=60, horizon=1):
    X=[]; y=[]; labels=[]; times=[]
    for _, group in df.groupby('turbine_id',sort=False):
        group=group.sort_values('timestamp')
        values=scaler.transform(group[SENSORS]); faults=group.fault_label.to_numpy()
        for end in range(lookback,len(group)-horizon+1):
            X.append(values[end-lookback:end]); y.append(values[end+horizon-1,[0,1]])
            labels.append(faults[end+horizon-1]); times.append(str(group.timestamp.iloc[end+horizon-1]))
    return np.asarray(X,dtype=np.float32),np.asarray(y,dtype=np.float32),np.asarray(labels,dtype=np.int8),np.asarray(times)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',default='data/processed'); p.add_argument('--lookback',type=int,default=60); p.add_argument('--horizon',type=int,default=1)
    args=p.parse_args()
    if args.lookback<1 or args.horizon<1: raise ValueError('lookback and horizon must be positive')
    root=Path(args.input)
    parts={name:pd.read_csv(root/f'{name}_clean.csv',parse_dates=['timestamp']) for name in ['train','validation','test']}
    scaler=StandardScaler().fit(parts['train'][SENSORS]); joblib.dump(scaler,root/'sensor_scaler.joblib')
    for name,df in parts.items():
        X,y,labels,timestamps=windows(df,scaler,args.lookback,args.horizon)
        np.savez_compressed(root/f'{name}_sequences.npz',X=X,y=y,fault_label=labels,timestamps=timestamps)
        print(name,X.shape,y.shape,'fault targets:',int(labels.sum()))
    (root/'sequence_metadata.json').write_text(json.dumps({'features':SENSORS,'targets':SENSORS[:2],'lookback':args.lookback,'horizon':args.horizon,'note':'Forecast target is standardized. Splits are independent; no windows cross boundaries. Labels are simulated.'},indent=2))
if __name__=='__main__':main()
