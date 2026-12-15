"""Tutorial scikit-learn: Pipeline, GroupKFold, Metriken, Kalibrierung.
Aufruf: python code/python/tutorial_sklearn.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

m = pd.read_csv(Path(__file__).resolve().parents[2] / "uebung" / "daten" / "lager_merkmale.csv")
X, y, gruppen = m[["rms", "crest", "kurtosis", "huellkurve_peak"]], m["zustand"], m["messreihe"]

# 1. Pipeline: Skalierung wird in jedem Fold nur auf den Trainingsdaten gelernt
modelle = {
    "logistische Regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=0),
}

# 2. Gruppen-Kreuzvalidierung: keine Messreihe liegt in Training und Test
cv = GroupKFold(n_splits=4)
for name, modell in modelle.items():
    pred = cross_val_predict(modell, X, y, cv=cv, groups=gruppen)
    print(f"{name}: macro-F1 {f1_score(y, pred, average='macro'):.2f}")

# 3. Bericht je Klasse für das bessere Modell
print(classification_report(y, cross_val_predict(modelle["Random Forest"], X, y, cv=cv, groups=gruppen), digits=2))

# 4. Kalibrierung: Wahrscheinlichkeiten per Platt-Skalierung korrigieren (ebenfalls mit Gruppen-Folds)
folds = list(GroupKFold(n_splits=3).split(X, y, gruppen))     # fertige Gruppen-Folds als Liste übergeben
kal = CalibratedClassifierCV(RandomForestClassifier(n_estimators=200, random_state=0), method="sigmoid", cv=folds)
kal.fit(X, y)
print("Kalibriertes Modell, Klassen:", list(kal.classes_))
