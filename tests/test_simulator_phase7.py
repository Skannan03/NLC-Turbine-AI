import pytest
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]

def test_six_scenarios():
    pytest.importorskip('streamlit')
    from dashboard.advanced_simulator import SCENARIOS,simulate
    assert len(SCENARIOS)==6
    df=pd.DataFrame({'timestamp':pd.date_range('2026-01-01',periods=61,freq='min'),**{k:[100.]*61 for k in ['bearing_temp_c','vibration_mm_s','shaft_speed_rpm','steam_pressure_bar','oil_temp_c','oil_pressure_bar','turbine_load_mw']}})
    for name in SCENARIOS:
        out=simulate(df,name,1.,30,{})
        assert len(out)==61
        assert out.timestamp.equals(df.timestamp)
        if name!='Normal':assert any(out[k].iloc[-1]!=df[k].iloc[-1] for k in SCENARIOS[name])
