from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd

SENSORS = ['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']

def load_and_validate(path):
    df = pd.read_csv(path, parse_dates=['timestamp']).sort_values(['turbine_id','timestamp']).reset_index(drop=True)
    required = {'timestamp','turbine_id','fault_label','fault_type',*SENSORS}
    missing = required - set(df.columns)
    if missing: raise ValueError(f'Missing columns: {sorted(missing)}')
    if df.duplicated(['turbine_id','timestamp']).any(): raise ValueError('Duplicate turbine/timestamp records')
    for col in SENSORS: df[col] = pd.to_numeric(df[col], errors='coerce')
    return df

def clean_partition(df, medians):
    out = df.copy()
    for col in SENSORS:
        out[col+'_was_missing'] = out[col].isna().astype('int8')
        # Only interpolate within a turbine and within this partition; never cross train/validation/test boundaries.
        out[col] = out.groupby('turbine_id')[col].transform(lambda s: s.interpolate(method='linear', limit=5, limit_direction='forward'))
        out[col] = out[col].fillna(medians[col])
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input', default='data/raw/turbine_sensor_data.csv')
    p.add_argument('--output', default='data/processed')
    args=p.parse_args()
    df=load_and_validate(args.input)
    output=Path(args.output); output.mkdir(parents=True,exist_ok=True)
    # Fixed chronological split; fit statistics on training only.
    n=len(df); a=int(n*.70); b=int(n*.85)
    parts={'train':df.iloc[:a].copy(),'validation':df.iloc[a:b].copy(),'test':df.iloc[b:].copy()}
    medians=parts['train'][SENSORS].median().fillna(0).to_dict()
    stats={'rows':n,'missing_by_sensor':df[SENSORS].isna().sum().astype(int).to_dict(), 'fault_counts':df.fault_type.value_counts().to_dict(), 'split_ranges':{}}
    for name, part in parts.items():
        clean=clean_partition(part,medians)
        clean.to_csv(output/f'{name}_clean.csv',index=False)
        stats['split_ranges'][name]={'rows':len(clean),'start':str(clean.timestamp.min()),'end':str(clean.timestamp.max()),'fault_rows':int(clean.fault_label.sum())}
    (output/'data_quality_report.json').write_text(json.dumps(stats,indent=2))
    (output/'train_medians.json').write_text(json.dumps(medians,indent=2))
    print(json.dumps(stats,indent=2))
if __name__=='__main__': main()
