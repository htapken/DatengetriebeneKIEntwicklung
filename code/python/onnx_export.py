"""Export eines klassischen scikit-learn-Modells nach ONNX und Prüfung mit ONNX Runtime (Termin 10).
Aufruf (Projektwurzel): pip install scikit-learn skl2onnx onnxruntime pandas && python code/python/onnx_export.py"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
X, y, g = d[["rms", "crest", "kurtosis", "huellkurve_peak"]].to_numpy(), d["zustand"].to_numpy(), d["messreihe"]
tr, te = next(GroupShuffleSplit(test_size=0.25, random_state=0).split(X, y, g))
X_train, X_test = X[tr], X[te]
clf = RandomForestClassifier(n_estimators=50, random_state=0).fit(X_train, y[tr])

# >>> snippet
import numpy as np
from skl2onnx import to_onnx

onx = to_onnx(clf, X_train[:1].astype(np.float32))   # Eingabeform festlegen
with open("modell.onnx", "wb") as f:
    f.write(onx.SerializeToString())

import onnxruntime as ort
sess = ort.InferenceSession("modell.onnx")
pred = sess.run(None, {sess.get_inputs()[0].name:
                       X_test.astype(np.float32)})[0]
# <<< snippet
print("Übereinstimmung mit scikit-learn:", (pred == clf.predict(X_test.astype(np.float32))).mean())
