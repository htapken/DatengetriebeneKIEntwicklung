"""Zeitversatz zweier Messgeräte per Kreuzkorrelation bestimmen (Termin 4).
Aufruf: python code/python/zeitversatz.py"""
import numpy as np

fs = 1000.0
rng = np.random.default_rng(4)
t = np.arange(0, 2, 1 / fs)
signal = np.sin(2 * np.pi * 5 * t) * np.exp(-t) + 0.3 * np.sin(2 * np.pi * 23 * t + 1) + (t > 1.2) * 0.8   # nicht rein periodisch
a = signal + 0.05 * rng.standard_normal(len(t))
verschiebung = 37                                         # Gerät b misst 37 ms später
b = np.roll(signal, verschiebung) + 0.05 * rng.standard_normal(len(t))

# >>> snippet
from scipy.signal import correlate, correlation_lags

a = (a - a.mean()) / a.std()
b = (b - b.mean()) / b.std()
c   = correlate(a, b, mode="full")
lag = correlation_lags(len(a), len(b))[c.argmax()]
print("Versatz in Sekunden:", lag / fs)      # Vorzeichen prüfen
# <<< snippet
assert abs(lag / fs + verschiebung / fs) < 1e-9, "Vorzeichen: lag < 0 heißt, b liegt hinter a"
