"""Leckage-Experiment: Zufallssplit gegen Gruppensplit nach Messreihe (Termin 7). Aufruf (Projektwurzel): python code/python/leckage_experiment.py"""
import pandas as pd

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
X, y, g = d[["rms", "crest", "kurtosis", "huellkurve_peak"]], d["zustand"], d["messreihe"]

# >>> snippet
from sklearn.model_selection import KFold, GroupKFold, cross_val_score
from sklearn.ensemble import RandomForestClassifier

clf = RandomForestClassifier(n_estimators=300, random_state=0)
kf = KFold(5, shuffle=True, random_state=0)
zufall = cross_val_score(clf, X, y, cv=kf, scoring="f1_macro")
gruppen = cross_val_score(clf, X, y, cv=GroupKFold(5), groups=g,
                          scoring="f1_macro")
print(zufall.mean(), gruppen.mean())     # Differenz = Leckage-Effekt
# <<< snippet
