"""1D-CNN für Vibrationsfenster: Aufbau, Training auf synthetischen Fenstern, Größe des Modells (Termin 7).
Aufruf: pip install tensorflow-cpu numpy && python code/python/cnn_keras.py"""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import numpy as np

rng = np.random.default_rng(7)
n_klassen, n = 3, 150
t = np.arange(2048) / 12800.0
X = np.empty((n, 2048, 3), dtype="float32"); y = rng.integers(0, n_klassen, n)
for i, k in enumerate(y):                               # Klasse k: Stoßfolge mit Frequenz 0 (gesund), 87 oder 135 Hz
    for a in range(3):
        X[i, :, a] = 0.3 * rng.standard_normal(2048)
        if k > 0: X[i, :, a] += 1.0 * (np.sin(2 * np.pi * (87 if k == 1 else 135) * t) > 0.98)

# >>> snippet
import tensorflow as tf
L = tf.keras.layers

modell = tf.keras.Sequential([
    L.Input(shape=(2048, 3)),                       # Fenster x Achsen
    L.Conv1D(16, 15, strides=2, activation="relu"),
    L.BatchNormalization(),
    L.Conv1D(32, 9, strides=2, activation="relu"),
    L.BatchNormalization(),
    L.GlobalAveragePooling1D(),
    L.Dense(32, activation="relu"), L.Dropout(0.3),
    L.Dense(n_klassen, activation="softmax")])
modell.compile("adam", "sparse_categorical_crossentropy",
               metrics=["accuracy"])
# <<< snippet
modell.summary()
modell.fit(X[:100], y[:100], epochs=5, batch_size=16, validation_data=(X[100:], y[100:]), verbose=2)
