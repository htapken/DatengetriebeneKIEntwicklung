"""Datenleckage sichtbar machen: Zufallssplit gegen Gruppensplit nach Messreihe (Termin 7)."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold, KFold, cross_val_score

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
X, y, g = d[["rms", "crest", "kurtosis", "huellkurve_peak"]], d["zustand"], d["messreihe"]
modell = RandomForestClassifier(n_estimators=100, random_state=0)
zufall = cross_val_score(modell, X, y, cv=KFold(5, shuffle=True, random_state=0))
gruppe = cross_val_score(modell, X, y, cv=GroupKFold(4), groups=g)
print(f"Zufallssplit : {zufall.mean():.3f} ± {zufall.std():.3f}   (Fenster derselben Messreihe in Training und Test)")
print(f"Gruppensplit : {gruppe.mean():.3f} ± {gruppe.std():.3f}   (ganze Messreihen im Test)")
