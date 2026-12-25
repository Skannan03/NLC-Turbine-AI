from pathlib import Path
import pandas as pd
import pytest
ROOT = Path(__file__).resolve().parents[1]
SENSORS=['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']
@pytest.mark.parametrize('name',['train','validation','test'])
def test_clean_split(name):
    path=ROOT/'data/processed'/f'{name}_clean.csv'
    if not path.exists():pytest.skip(f'Missing {path}')
    df=pd.read_csv(path,parse_dates=['timestamp'])
    assert len(df)>60
    assert all(c in df.columns for c in SENSORS)
    assert df[SENSORS].notna().all().all()
    assert df.timestamp.is_monotonic_increasing
    assert not df.duplicated(['turbine_id','timestamp']).any()

def test_chronological_boundaries():
    paths=[ROOT/'data/processed'/f'{n}_clean.csv' for n in ['train','validation','test']]
    if not all(p.exists() for p in paths):pytest.skip('Missing clean splits')
    frames=[pd.read_csv(p,usecols=['timestamp'],parse_dates=['timestamp']) for p in paths]
    assert frames[0].timestamp.max()<frames[1].timestamp.min()<frames[2].timestamp.min()
