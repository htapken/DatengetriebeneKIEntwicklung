"""Aliasing im Experiment: Ein 7-kHz-Signal bei 10 kHz Abtastrate erscheint bei 3 kHz (Termin 1).
Aufruf: python code/python/aliasing.py"""
# >>> snippet
import numpy as np

fs = 10_000                              # Abtastrate in Hz
t  = np.arange(0, 1, 1 / fs)
x  = np.sin(2 * np.pi * 7000 * t)        # 7 kHz liegt über fs/2
f  = np.fft.rfftfreq(len(x), 1 / fs)
X  = np.abs(np.fft.rfft(x))
print(f[X.argmax()])                     # 3000.0: Alias-Frequenz
# <<< snippet
assert f[X.argmax()] == 3000.0, "Alias-Frequenz muss |7000 - 10000| = 3000 Hz sein"
