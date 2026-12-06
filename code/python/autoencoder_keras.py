"""Autoencoder für Merkmalsvektoren: Rekonstruktionsfehler gesunder Muster als Anomalie-Score (Termin 8).
Aufruf (Projektwurzel): pip install tensorflow-cpu pandas scikit-learn && python code/python/autoencoder_keras.py"""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
Z = StandardScaler().fit(d.loc[d["zustand"] == "gesund", ["rms", "crest", "kurtosis", "huellkurve_peak"]])
X = Z.transform(d[["rms", "crest", "kurtosis", "huellkurve_peak"]]).astype("float32")
gesund = (d["zustand"] == "gesund").to_numpy()
X_gesund, X_test, n_feat = X[gesund], X, X.shape[1]

# >>> snippet
import tensorflow as tf
L = tf.keras.layers

ae = tf.keras.Sequential([
    L.Input(shape=(n_feat,)),
    L.Dense(32, activation="relu"),
    L.Dense(8, activation="relu"),                 # Engpass
    L.Dense(32, activation="relu"), L.Dense(n_feat)])
ae.compile("adam", "mse")
stop = tf.keras.callbacks.EarlyStopping(patience=5)
ae.fit(X_gesund, X_gesund, epochs=50, validation_split=0.1,
       callbacks=[stop])
fehler = ((ae.predict(X_test) - X_test) ** 2).mean(axis=1)  # Score
# <<< snippet
print("mittlerer Score gesund:", fehler[gesund].mean().round(3), "| defekt:", fehler[~gesund].mean().round(3))
