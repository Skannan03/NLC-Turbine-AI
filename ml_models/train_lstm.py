import argparse, json
from pathlib import Path
import numpy as np

def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',default='data/processed'); p.add_argument('--epochs',type=int,default=15); p.add_argument('--batch-size',type=int,default=128); a=p.parse_args()
    import tensorflow as tf
    from tensorflow.keras import Sequential
    from tensorflow.keras.layers import Input,LSTM,Dense,Dropout
    import matplotlib.pyplot as plt
    tf.keras.utils.set_random_seed(42)
    data=Path(a.data); Path('models').mkdir(exist_ok=True); Path('reports').mkdir(exist_ok=True)
    train=np.load(data/'train_sequences.npz'); val=np.load(data/'validation_sequences.npz')
    model=Sequential([Input(shape=train['X'].shape[1:]),LSTM(48),Dropout(.15),Dense(24,activation='relu'),Dense(2)])
    model.compile(optimizer='adam',loss='mse',metrics=['mae'])
    callbacks=[tf.keras.callbacks.EarlyStopping(monitor='val_loss',patience=4,restore_best_weights=True)]
    history=model.fit(train['X'],train['y'],validation_data=(val['X'],val['y']),epochs=a.epochs,batch_size=a.batch_size,callbacks=callbacks,verbose=2)
    model.save('models/lstm_model.keras')
    Path('reports/lstm_history.json').write_text(json.dumps({k:[float(v) for v in vals] for k,vals in history.history.items()},indent=2))
    plt.plot(history.history['loss'],label='train'); plt.plot(history.history['val_loss'],label='validation'); plt.xlabel('Epoch'); plt.ylabel('MSE (scaled)'); plt.legend(); plt.tight_layout(); plt.savefig('reports/training_loss.png',dpi=150); plt.close()
    print('Saved models/lstm_model.keras')
if __name__=='__main__': main()
