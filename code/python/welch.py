"""Spektrum mit Hann-Fenster und Welch-Methode (Termin 6). Aufruf (Projektwurzel): python code/python/welch.py"""
import numpy as np
import pandas as pd

x = pd.read_csv("uebung/daten/lager_signal.csv")["vib_g"].to_numpy()
fs = 12800.0

# >>> snippet
import numpy as np
from scipy.signal import welch

f, p = welch(x, fs=fs, window="hann",
             nperseg=4096, noverlap=2048)    # 50 % Überlappung
spitze = f[np.argmax(p)]                     # dominante Frequenz
band = p[(f >= 1000) & (f < 5000)].sum()     # Leistung im Band
# <<< snippet
print(f"dominante Frequenz {spitze:.1f} Hz, Auflösung {f[1] - f[0]:.2f} Hz, Bandleistung 1-5 kHz: {band:.3e}")
