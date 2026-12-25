"""Independent synthetic scenario runs. Illustrative, not calibrated to NLC equipment."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

SENSORS=['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']
FAULTS=['bearing_overheating','excessive_vibration','lubrication_issue','pressure_instability']

def generate(rows=12000,seed=101,missing_rate=.002):
    if rows<4000: raise ValueError('rows must be >= 4000')
    rng=np.random.default_rng(seed); t=np.arange(rows); daily=12*np.sin(2*np.pi*t/1440+ rng.uniform(0,2*np.pi))
    load=np.clip(145+daily+rng.normal(0,4,rows),95,190)
    speed=3000+rng.normal(0,3,rows)
    pressure=105+.10*(load-145)+rng.normal(0,.8,rows)
    oiltemp=43+.055*(load-145)+rng.normal(0,.6,rows)
    oilpress=4.2-.002*(load-145)+rng.normal(0,.07,rows)
    bearing=63+.085*(load-145)+.10*(oiltemp-43)+rng.normal(0,.7,rows)
    vibration=1.55+.004*(load-145)+rng.normal(0,.10,rows)
    labels=np.zeros(rows,dtype=np.int8); types=np.full(rows,'normal',dtype=object)
    # Random nonoverlapping fault windows, repeated across each independent run.
    occupied=np.zeros(rows,dtype=bool); intervals=[]
    for kind in FAULTS:
        for _ in range(2):
            length=int(rng.integers(200,401))
            for attempt in range(1000):
                start=int(rng.integers(100,rows-length-100)); end=start+length
                if not occupied[max(0,start-100):min(rows,end+100)].any(): break
            else: raise RuntimeError('Could not allocate nonoverlapping fault windows')
            occupied[start:end]=True; intervals.append((start,end,kind))
    for start,end,kind in intervals:
        idx=np.arange(start,end); ramp=np.linspace(.15,1,end-start)
        labels[idx]=1; types[idx]=kind
        if kind=='bearing_overheating':
            bearing[idx]+=7*ramp+rng.normal(0,.45,len(idx));oiltemp[idx]+=2*ramp;vibration[idx]+=.35*ramp
        elif kind=='excessive_vibration':
            vibration[idx]+=3.2*ramp+rng.normal(0,.2,len(idx));bearing[idx]+=2*ramp
        elif kind=='lubrication_issue':
            oilpress[idx]-=1.15*ramp;oiltemp[idx]+=5*ramp;bearing[idx]+=3.5*ramp;vibration[idx]+=.7*ramp
        else:
            pressure[idx]+=7*np.sin(np.linspace(0,7*np.pi,len(idx)));speed[idx]+=12*np.sin(np.linspace(0,5*np.pi,len(idx)));vibration[idx]+=.8*ramp
    data=pd.DataFrame({'timestamp':pd.date_range('2026-03-01',periods=rows,freq='min'),'turbine_id':f'NLC-DEMO-EVAL-{seed}', 'bearing_temp_c':bearing,'vibration_mm_s':vibration,'shaft_speed_rpm':speed,'steam_pressure_bar':pressure,'oil_temp_c':oiltemp,'oil_pressure_bar':oilpress,'turbine_load_mw':load,'fault_label':labels,'fault_type':types})
    for col in SENSORS:
        mask=rng.random(rows)<missing_rate;data.loc[mask,col]=np.nan
    data['data_quality_flag']=np.where(data[SENSORS].isna().any(axis=1),'missing_sensor_value','ok')
    return data

def main():
    p=argparse.ArgumentParser();p.add_argument('--rows',type=int,default=12000);p.add_argument('--seeds',type=int,nargs='+',default=[101,202,303]);p.add_argument('--output',default='data/evaluation');a=p.parse_args()
    dest=Path(a.output);dest.mkdir(parents=True,exist_ok=True)
    for seed in a.seeds:
        df=generate(a.rows,seed);out=dest/f'scenario_{seed}.csv';df.to_csv(out,index=False)
        print(out,len(df),'faults:',int(df.fault_label.sum()),df.fault_type.value_counts().to_dict())
if __name__=='__main__':main()
