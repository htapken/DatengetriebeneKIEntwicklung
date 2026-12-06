"""PCA zur Visualisierung und Diagnose der Fenstermerkmale (Termin 6). Aufruf (Projektwurzel): python code/python/pca_diagnose.py"""
import pandas as pd

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
X = d[["rms", "crest", "kurtosis", "huellkurve_peak"]].to_numpy()

# >>> snippet
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

Z = StandardScaler().fit_transform(X)
pca = PCA(n_components=2).fit(Z)
print(pca.explained_variance_ratio_)     # Anteil erklärter Varianz
P = pca.transform(Z)                     # Koordinaten für Streudiagramm
# <<< snippet
print("Form der Koordinaten:", P.shape)
