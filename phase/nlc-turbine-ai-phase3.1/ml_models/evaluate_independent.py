"""Evaluate trained models on independent, simulated runs and a persistence forecast baseline."""
import argparse,json
from pathlib import Path
import joblib,numpy as np,pandas as pd
from sklearn.metrics import mean_absolute_error,mean_squared_error,precision_recall_fscore_support,confusion_matrix
SENSORS=['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']
TARGETS=SENSORS[:2]

def clean(df,medians):
    df=df.sort_values('timestamp').copy()
    # Causal fill: only past observations, no look-ahead interpolation.
    for col in SENSORS: df[col]=df[col].ffill(limit=5).fillna(medians[col])
    return df

def metrics(y,p):
    return {'mae':float(mean_absolute_error(y,p)),'rmse':float(np.sqrt(mean_squared_error(y,p)))}

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',default='data/evaluation');p.add_argument('--processed',default='data/processed');p.add_argument('--output',default='reports/independent_evaluation.json');p.add_argument('--lookback',type=int,default=60);a=p.parse_args()
    from tensorflow.keras.models import load_model
    scaler=joblib.load(Path(a.processed)/'sensor_scaler.joblib');forest=joblib.load('models/isolation_forest.joblib');lstm=load_model('models/lstm_model.keras')
    medians=json.loads((Path(a.processed)/'train_medians.json').read_text())
    result={'disclaimer':'Independent synthetic scenarios; not validated against real plant faults or sensor specifications.','runs':{}}
    files=sorted(Path(a.input).glob('scenario_*.csv'))
    if not files: raise FileNotFoundError('No scenario_*.csv files. Run generate_independent_tests.py first.')
    for path in files:
        df=clean(pd.read_csv(path,parse_dates=['timestamp']),medians)
        z=scaler.transform(df[SENSORS]); n=len(df)
        if n<=a.lookback: raise ValueError('Scenario too short')
        X=np.stack([z[i-a.lookback:i] for i in range(a.lookback,n)]).astype('float32')
        predictions=lstm.predict(X,batch_size=256,verbose=0)*scaler.scale_[:2]+scaler.mean_[:2]
        actual=df[TARGETS].to_numpy()[a.lookback:];baseline=df[TARGETS].to_numpy()[a.lookback-1:-1]
        detected=(forest.predict(z)==-1).astype(int); truth=df.fault_label.to_numpy()
        prec,rec,f1,_=precision_recall_fscore_support(truth,detected,average='binary',zero_division=0)
        result['runs'][path.stem]={'rows':n,'fault_rows':int(truth.sum()),'forecast':{col:{'lstm':metrics(actual[:,i],predictions[:,i]),'persistence':metrics(actual[:,i],baseline[:,i])} for i,col in enumerate(TARGETS)},'anomaly':{'precision':float(prec),'recall':float(rec),'f1':float(f1),'confusion_matrix':confusion_matrix(truth,detected,labels=[0,1]).tolist()},'by_fault_type':{kind:{'rows':int((df.fault_type==kind).sum()),'detected':int(detected[df.fault_type==kind].sum())} for kind in df.fault_type.unique()}}
        print(path.name,'faults:',int(truth.sum()),'F1:',round(float(f1),3))
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2));print('Saved',out)
if __name__=='__main__':main()
