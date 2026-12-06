"""Latenzmessung mit ONNX Runtime: Aufwärmen, 500 Läufe, Median und 95. Perzentil (Termin 10).
Aufruf (Projektwurzel): pip install onnxruntime numpy && python code/python/onnx_export.py && python code/python/latenz_onnx.py"""
import numpy as np
import pandas as pd

X_test = pd.read_csv("uebung/daten/lager_merkmale.csv")[["rms", "crest", "kurtosis", "huellkurve_peak"]].to_numpy()

# >>> snippet
import time, numpy as np, onnxruntime as ort

sess = ort.InferenceSession("modell.onnx",
                            providers=["CPUExecutionProvider"])
name = sess.get_inputs()[0].name
x    = X_test[:1].astype(np.float32)

for _ in range(50):            # Aufwärmen
    sess.run(None, {name: x})
t = []
for _ in range(500):
    t0 = time.perf_counter(); sess.run(None, {name: x})
    t.append((time.perf_counter() - t0) * 1e3)
print(f"Median {np.median(t):.2f} ms, p95 {np.percentile(t, 95):.2f} ms")
# <<< snippet
