import argparse,json
from pathlib import Path
import joblib,numpy as np,pandas as pd
from sklearn.metrics import mean_absolute_error,mean_squared_error,precision_recall_fscore_support,confusion_matrix
SENSORS=['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',default='data/processed');a=p.parse_args(); root=Path(a.data)
    from tensorflow.keras.models import load_model
    model=load_model('models/lstm_model.keras'); scaler=joblib.load(root/'sensor_scaler.joblib'); forest=joblib.load('models/isolation_forest.joblib')
    report={}
    for split in ['validation','test']:
        seq=np.load(root/f'{split}_sequences.npz'); pred=model.predict(seq['X'],verbose=0)
        # StandardScaler inverse transform for target dimensions only.
        truth=seq['y']*scaler.scale_[:2]+scaler.mean_[:2]; forecast=pred*scaler.scale_[:2]+scaler.mean_[:2]
        df=pd.read_csv(root/f'{split}_clean.csv'); anomaly=(forest.predict(scaler.transform(df[SENSORS]))==-1).astype(int)
        precision,recall,f1,_=precision_recall_fscore_support(df.fault_label,anomaly,average='binary',zero_division=0)
        report[split]={'forecast':{name:{'mae':float(mean_absolute_error(truth[:,i],forecast[:,i])),'rmse':float(np.sqrt(mean_squared_error(truth[:,i],forecast[:,i])))} for i,name in enumerate(SENSORS[:2])},'anomaly':{'precision':float(precision),'recall':float(recall),'f1':float(f1),'confusion_matrix':confusion_matrix(df.fault_label,anomaly,labels=[0,1]).tolist(),'fault_rows':int(df.fault_label.sum())}}
        pd.DataFrame({'timestamp':seq['timestamps'],'actual_bearing_c':truth[:,0],'predicted_bearing_c':forecast[:,0],'actual_vibration_mm_s':truth[:,1],'predicted_vibration_mm_s':forecast[:,1]}).to_csv(f'reports/{split}_predictions.csv',index=False)
    Path('reports').mkdir(exist_ok=True);Path('reports/model_evaluation.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2));print('WARNING: Fixed fault windows create unrepresentative chronological test coverage; metrics are demonstration-only.')
if __name__=='__main__':main()
