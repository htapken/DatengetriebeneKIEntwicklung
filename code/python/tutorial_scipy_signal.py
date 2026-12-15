"""Tutorial SciPy: FFT mit Fenster, Welch-Spektrum und Hüllkurvenspektrum eines synthetischen Lagersignals.
Aufruf: python code/python/tutorial_scipy_signal.py"""
import numpy as np
from scipy import signal
from scipy.fft import rfft, rfftfreq

fs = 20_000                       # Abtastrate in Hz
t = np.arange(0, 1.0, 1 / fs)     # 1 s -> Frequenzauflösung 1 Hz
rng = np.random.default_rng(0)

# Synthetisches Lagersignal: 25 Hz Drehfrequenz + Stöße mit 87 Hz auf einer 3,5-kHz-Resonanz
impulse = np.zeros(t.size)
impulse[(np.arange(0, t.size, fs / 87)).astype(int)] = 1.0           # ein Stoß alle 1/87 s
tk = np.arange(0, 0.01, 1 / fs)
kern = np.exp(-tk * 1500) * np.sin(2 * np.pi * 3500 * tk)             # abklingende Resonanz bei 3,5 kHz
stoesse = np.convolve(impulse, kern)[: t.size]
x = 1.0 * np.sin(2 * np.pi * 25 * t) + 2.0 * stoesse + 0.2 * rng.standard_normal(t.size)

# 1. FFT mit Hann-Fenster (Amplituden korrekt skaliert)
w = signal.windows.hann(x.size)
X = np.abs(rfft(x * w)) * 2 / w.sum()
f = rfftfreq(x.size, 1 / fs)
print("Stärkste Linie:", f[np.argmax(X)], "Hz")

# 2. Welch: Mittelung über Segmente senkt die Varianz, Auflösung = fs / nperseg
f_w, p_w = signal.welch(x, fs=fs, window="hann", nperseg=4096)
print(f"Welch-Auflösung: {f_w[1] - f_w[0]:.1f} Hz")

# 3. Hüllkurve: Bandpass um die Resonanz, Betrag des analytischen Signals, Spektrum davon
sos = signal.butter(4, [2500, 4500], btype="bandpass", fs=fs, output="sos")
band = signal.sosfiltfilt(sos, x)
huell = np.abs(signal.hilbert(band))
H = np.abs(rfft((huell - huell.mean()) * w))
f_h = rfftfreq(huell.size, 1 / fs)
bereich = (f_h > 40) & (f_h < 200)
print("Stärkste Linie im Hüllkurvenspektrum (40 bis 200 Hz):", f_h[bereich][np.argmax(H[bereich])], "Hz")
