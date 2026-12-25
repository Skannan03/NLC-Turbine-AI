import json
from pathlib import Path
root=Path(__file__).parent
intro='Synthetic demonstration data only; not validated NLC plant telemetry or operational safety guidance.'
common="""from pathlib import Path
import pandas as pd, numpy as np, matplotlib.pyplot as plt, seaborn as sns
ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
df = pd.read_csv(ROOT/'data/raw/turbine_sensor_data.csv', parse_dates=['timestamp'])
sensors = ['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']
print(df.shape)
"""
sets=[('01_data_exploration.ipynb','Data exploration',[
('Dataset overview',"display(df.head()); display(df.dtypes.to_frame('dtype')); print('Time span:',df.timestamp.min(),df.timestamp.max())"),
('Missing-value report',"display(df[sensors].isna().sum().to_frame('missing_count').assign(pct=lambda x:100*x.missing_count/len(df)))"),
('Fault distribution',"display(df.fault_type.value_counts().to_frame('rows')); df.fault_type.value_counts().plot.bar(figsize=(10,4)); plt.tight_layout(); plt.show()")]),
('02_sensor_analysis.ipynb','Sensor analysis',[
('Temperature, vibration and pressure trends',"cols=['bearing_temp_c','vibration_mm_s','steam_pressure_bar']; fig,axes=plt.subplots(3,1,figsize=(14,9),sharex=True); sample=df.iloc[::10]; [(axes[i].plot(sample.timestamp,sample[c],linewidth=.7),axes[i].set_ylabel(c)) for i,c in enumerate(cols)]; plt.tight_layout(); plt.show()"),
('Correlation heatmap',"plt.figure(figsize=(10,7)); sns.heatmap(df[sensors].corr(),annot=True,fmt='.2f',cmap='coolwarm',center=0); plt.tight_layout(); plt.show()"),
('Sensor distributions',"df[sensors].hist(bins=40,figsize=(14,10)); plt.tight_layout(); plt.show()")]),
('03_fault_analysis.ipynb','Fault analysis',[
('Fault classes',"display(df.groupby('fault_type')[sensors].agg(['mean','std']).round(2))"),
('Normal versus abnormal',"fig,ax=plt.subplots(1,2,figsize=(12,4)); sns.boxplot(data=df,x='fault_label',y='bearing_temp_c',ax=ax[0]); sns.boxplot(data=df,x='fault_label',y='vibration_mm_s',ax=ax[1]); plt.tight_layout(); plt.show()"),
('Fault timelines',"fig,ax=plt.subplots(figsize=(14,4)); ax.plot(df.timestamp,df.bearing_temp_c,linewidth=.5); ax.scatter(df.loc[df.fault_label==1,'timestamp'],df.loc[df.fault_label==1,'bearing_temp_c'],s=2,color='red',label='Simulated fault'); ax.legend(); plt.tight_layout(); plt.show()")])]
for filename,title,sections in sets:
    cells=[{"cell_type":"markdown","metadata":{},"source":[f"# {title}\n\n{intro}"]},{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":[common]}]
    for heading,code in sections:
        cells.extend([{"cell_type":"markdown","metadata":{},"source":["## "+heading]},{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":[code]}])
    book={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}},"nbformat":4,"nbformat_minor":5}
    (root/"notebooks"/filename).write_text(json.dumps(book,indent=2))
