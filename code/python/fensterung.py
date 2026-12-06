"""Fensterung mit Überlappung (Termin 6). Aufruf: python code/python/fensterung.py [csv]"""
import sys
import numpy as np

pfad = sys.argv[1] if len(sys.argv) > 1 else "uebung/daten/lager_signal.csv"
x = np.loadtxt(pfad, delimiter=",", skiprows=1, usecols=1)

# >>> snippet
import numpy as np

def fenster(x, laenge, schritt):
    n   = (len(x) - laenge) // schritt + 1
    idx = np.arange(laenge)[None, :] + schritt * np.arange(n)[:, None]
    return x[idx]                       # Form (n, laenge)

W = fenster(x, laenge=2048, schritt=1024)   # 50 % Überlappung
# <<< snippet
print("Form:", W.shape, "| RMS je Fenster:", np.round(np.sqrt((W ** 2).mean(axis=1)), 3))
assert W.shape == ((len(x) - 2048) // 1024 + 1, 2048)
assert np.array_equal(W[1][:1024], W[0][1024:]), "Benachbarte Fenster überlappen zur Hälfte"
