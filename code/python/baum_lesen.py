"""Baumstruktur lesen: flacher Entscheidungsbaum auf den Fenstermerkmalen (Termin 7). Aufruf (Projektwurzel): python code/python/baum_lesen.py"""
import pandas as pd

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
X, y = d[["rms", "crest", "kurtosis", "huellkurve_peak"]], d["zustand"]

# >>> snippet
from sklearn.tree import DecisionTreeClassifier, export_text

baum = DecisionTreeClassifier(max_depth=3, random_state=0).fit(X, y)
print(export_text(baum, feature_names=list(X.columns)))
# |--- kurt <= 4.21
# |   |--- band_1_5k <= 0.02 ... class: gesund
# <<< snippet
