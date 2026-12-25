"""Run trained-model alerts on existing cleaned data, save latest and sample alert history."""
import argparse,json
from pathlib import Path
import joblib,numpy as np,pandas as pd
from utils.alert_engine import SENSORS,evaluate_reading

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',default='data/processed/test_clean.csv');p.add_argument('--processed',default='data/processed');p.add_argument('--output',default='reports');p.add_argument('--sample-step',type=int,default=30);a=p.parse_args()
    if a.sample_step<1: raise ValueError('sample-step must be positive')
    from tensorflow.keras.models import load_model
    data=pd.read_csv(a.input)
    if len(data)<61: raise ValueError('Need at least 61 readings for 60-step history and next reading')
    if data[SENSORS].isna().any().any(): raise ValueError('Use Phase 2 cleaned CSV without NaNs')
    scaler=joblib.load(Path(a.processed)/'sensor_scaler.joblib');forest=joblib.load('models/isolation_forest.joblib');lstm=load_model('models/lstm_model.keras')
    z=scaler.transform(data[SENSORS]);indices=sorted(set(list(range(60,len(data),a.sample_step))+[len(data)-1]))
    output=[]
    for idx in indices:
        # History ends immediately BEFORE the evaluated row, avoiding forecast leakage.
        forecast=lstm.predict(z[idx-60:idx][None,:,:].astype('float32'),verbose=0)[0]*scaler.scale_[:2]+scaler.mean_[:2]
        anomaly=bool(forest.predict(z[idx:idx+1])[0]==-1)
        result=evaluate_reading(data.iloc[idx].to_dict(),forecast,anomaly)
        result.update({'timestamp':str(data.timestamp.iloc[idx]),'turbine_id':str(data.turbine_id.iloc[idx]),'bearing_temp_c':float(data.bearing_temp_c.iloc[idx]),'vibration_mm_s':float(data.vibration_mm_s.iloc[idx])})
        output.append(result)
    out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    (out/'latest_alert.json').write_text(json.dumps(output[-1],indent=2))
    (out/'alert_history.json').write_text(json.dumps(output,indent=2))
    pd.DataFrame([{'timestamp':r['timestamp'],'turbine_id':r['turbine_id'],'severity':r['severity'],'reason_count':len(r['reasons']),'model_anomaly':r['model_anomaly']} for r in output]).to_csv(out/'alert_summary.csv',index=False)
    print('Evaluated',len(output),'readings; latest alert:');print(json.dumps(output[-1],indent=2));print('Saved reports/latest_alert.json, alert_history.json, alert_summary.csv')
if __name__=='__main__':main()
