"""Isolation Forest auf gesunden Daten, Schwelle aus gesunder Validierung, Auswertung mit PR-AUC (Termin 8).
Aufruf (Projektwurzel): python code/python/isolation_forest.py"""
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
X = d[["rms", "crest", "kurtosis", "huellkurve_peak"]]
y = np.where(d["zustand"] == "gesund", "gesund", "defekt")
g = d["messreihe"]
# Messreihen trennen: Training/Validierung/Test enthalten nie dieselbe Messreihe
tr, rest = next(GroupShuffleSplit(test_size=0.5, random_state=1).split(X, y, g))
va, te = next(GroupShuffleSplit(test_size=0.5, random_state=2).split(X.iloc[rest], y[rest], g.iloc[rest]))
X_train, y_train = X.iloc[tr], y[tr]
X_val_gesund = X.iloc[rest].iloc[va][y[rest][va] == "gesund"]
X_test, y_test = X.iloc[rest].iloc[te], y[rest][te]

# >>> snippet
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

gesund = X_train[y_train == "gesund"]
modell = make_pipeline(StandardScaler(),
                       IsolationForest(n_estimators=300, random_state=0))
modell.fit(gesund)                            # nur normale Daten

score = -modell.score_samples(X_val_gesund)   # höher = auffälliger
schwelle = np.quantile(score, 0.99)           # 1 % Fehlalarme
alarm = -modell.score_samples(X_test) > schwelle
# <<< snippet
print("Alarmrate im Test:", round(float(alarm.mean()), 3))

# >>> snippet2
import numpy as np
from sklearn.metrics import precision_recall_curve, average_precision_score

score = -modell.score_samples(X_test)           # höher = auffälliger
ap = average_precision_score(y_test == "defekt", score)
p, r, s = precision_recall_curve(y_test == "defekt", score)
schwelle_val = np.quantile(-modell.score_samples(X_val_gesund), 0.99)
print(ap, (score > schwelle_val).mean())        # PR-AUC, Alarmrate
# <<< snippet2
