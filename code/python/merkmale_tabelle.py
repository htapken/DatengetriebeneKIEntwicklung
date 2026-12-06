"""Feature-Tabelle aufbauen: Fenster, Merkmale, Labels, Parquet (Termin 6).
Aufruf (Projektwurzel): pip install pandas numpy scipy pyarrow && python code/python/merkmale_tabelle.py"""
import numpy as np
import pandas as pd
from scipy.stats import kurtosis

fs = 12800.0
x = pd.read_csv("uebung/daten/lager_signal.csv")["vib_g"].to_numpy()
signale = {"R_demo": x}                                   # {messreihe_id: Array}
labels = {"R_demo": "aussenring"}

def fenster(x, laenge, schritt):
    n = (len(x) - laenge) // schritt + 1
    idx = np.arange(laenge)[None, :] + schritt * np.arange(n)[:, None]
    return x[idx]

def features(w, fs):                                      # Zeitmerkmale eines Fensters
    rms = float(np.sqrt(np.mean(w ** 2)))
    return {"rms": rms, "crest": float(np.max(np.abs(w)) / rms), "kurt": float(kurtosis(w, fisher=False))}

# >>> snippet
import pandas as pd

zeilen = []
for mid, x in signale.items():                 # {messreihe_id: Array}
    for i, w in enumerate(fenster(x, 2048, 1024)):
        d = features(w, fs)                    # aus der Vorlesung
        d.update(messreihe_id=mid, fenster=i, zustand=labels[mid])
        zeilen.append(d)
pd.DataFrame(zeilen).to_parquet("fenster_features.parquet")
# <<< snippet
print(pd.read_parquet("fenster_features.parquet").head())
