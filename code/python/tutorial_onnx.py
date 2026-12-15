"""Tutorial ONNX: scikit-learn-Modell exportieren, Vorhersagen vergleichen, Latenz messen.
Aufruf: python code/python/tutorial_onnx.py"""
import time
from pathlib import Path
import numpy as np
import onnxruntime as ort
import pandas as pd
from skl2onnx import to_onnx
from sklearn.ensemble import RandomForestClassifier

m = pd.read_csv(Path(__file__).resolve().parents[2] / "uebung" / "daten" / "lager_merkmale.csv")
F = ["rms", "crest", "kurtosis", "huellkurve_peak"]
X = m[F].to_numpy(dtype=np.float32)
y = m["zustand"].astype("category").cat.codes.to_numpy()

modell = RandomForestClassifier(n_estimators=50, max_depth=6, random_state=0).fit(X, y)

# 1. Export; options zipmap=False liefert Wahrscheinlichkeiten als Array
onx = to_onnx(modell, X[:1], options={"zipmap": False})
Path("/tmp/lager_rf.onnx").write_bytes(onx.SerializeToString())
print("Modellgröße:", len(onx.SerializeToString()) // 1024, "KB")

# 2. Gleiche Vorhersagen wie scikit-learn prüfen (Golden-Dataset-Idee)
sess = ort.InferenceSession("/tmp/lager_rf.onnx", providers=["CPUExecutionProvider"])
name = sess.get_inputs()[0].name
pred_onnx = sess.run(None, {name: X})[0]
assert (pred_onnx == modell.predict(X)).all()
print("Vorhersagen stimmen überein")

# 3. Latenz: Aufwärmen verwerfen, viele Läufe, Median und 95. Perzentil; Eingabe wie im Betrieb (ein Fenster)
ein = X[:1]
for _ in range(50): sess.run(None, {name: ein})
zeiten = []
for _ in range(500):
    t0 = time.perf_counter(); sess.run(None, {name: ein}); zeiten.append((time.perf_counter() - t0) * 1e3)
print(f"Latenz Median {np.median(zeiten):.3f} ms, p95 {np.percentile(zeiten, 95):.3f} ms (Laptop, keine Zielhardware)")
