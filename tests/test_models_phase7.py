from pathlib import Path
import numpy as np
import pytest
ROOT = Path(__file__).resolve().parents[1]
def test_model_files():
    files=['models/lstm_model.keras','models/isolation_forest.joblib','data/processed/sensor_scaler.joblib']
    missing=[f for f in files if not (ROOT/f).exists()]
    if missing:pytest.skip('Missing model artifacts: '+', '.join(missing))
    for f in files:assert (ROOT/f).stat().st_size>0

def test_lstm_prediction_shape():
    tf=pytest.importorskip('tensorflow')
    path=ROOT/'models/lstm_model.keras'
    if not path.exists():pytest.skip('LSTM not trained')
    model=tf.keras.models.load_model(path)
    x=np.zeros((1,60,7),dtype='float32')
    y=model.predict(x,verbose=0)
    assert y.shape==(1,2)
    assert np.isfinite(y).all()

def test_isolation_forest_predicts():
    joblib=pytest.importorskip('joblib')
    p=ROOT/'models/isolation_forest.joblib'
    if not p.exists():pytest.skip('Isolation Forest not trained')
    forest=joblib.load(p) # only load your own trusted artifact
    assert forest.predict(np.zeros((1,7))).shape==(1,)
