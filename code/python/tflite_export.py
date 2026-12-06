"""Vollständig quantisierter TFLite-Export (int8) eines kleinen Keras-Modells (Termin 10).
Aufruf: pip install tensorflow-cpu numpy && python code/python/tflite_export.py   (schreibt modell_int8.tflite)"""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import numpy as np
import tensorflow as tf

rng = np.random.default_rng(10)
X_cal = rng.normal(size=(300, 8)).astype("float32")               # repräsentative Merkmalsvektoren (hier synthetisch)
y = (X_cal[:, 0] + 0.5 * X_cal[:, 1] > 0).astype("int32")
model = tf.keras.Sequential([tf.keras.layers.Input(shape=(8,)), tf.keras.layers.Dense(16, activation="relu"),
                             tf.keras.layers.Dense(2, activation="softmax")])
model.compile("adam", "sparse_categorical_crossentropy", metrics=["accuracy"])
model.fit(X_cal, y, epochs=20, verbose=0)

# >>> snippet
import tensorflow as tf

conv = tf.lite.TFLiteConverter.from_keras_model(model)
conv.optimizations = [tf.lite.Optimize.DEFAULT]
conv.representative_dataset = lambda: (
    [x[None].astype("float32")] for x in X_cal[:200])
conv.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
conv.inference_input_type  = tf.int8
conv.inference_output_type = tf.int8

tflite_modell = conv.convert()                       # erst konvertieren, dann schreiben
open("modell_int8.tflite", "wb").write(tflite_modell)
# <<< snippet
print("modell_int8.tflite:", os.path.getsize("modell_int8.tflite"), "Byte")
