"""DBSCAN mit k-Distanz-Heuristik für eps (Termin 8). Aufruf (Projektwurzel): python code/python/dbscan_kdist.py"""
import pandas as pd
from sklearn.preprocessing import StandardScaler

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
Z = StandardScaler().fit_transform(d[["rms", "crest", "kurtosis", "huellkurve_peak"]])

# >>> snippet
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.cluster import DBSCAN

k = 2 * Z.shape[1]                              # minPts
d, _ = NearestNeighbors(n_neighbors=k).fit(Z).kneighbors(Z)
kdist = np.sort(d[:, -1])                       # Knick: Kandidat für eps
eps = kdist[int(0.95 * len(kdist))]
labels = DBSCAN(eps=eps, min_samples=k).fit_predict(Z)   # -1 = Rauschen
print((labels == -1).mean())                    # Rauschanteil
# <<< snippet
print("eps =", round(float(eps), 3), "| Cluster:", sorted(set(labels) - {-1}))
