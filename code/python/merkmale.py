"""Merkmale aus einem Vibrationssignal: RMS, Crest-Faktor, Kurtosis, Spektrum, Hüllkurve (Termin 6)."""
import numpy as np
import pandas as pd
from scipy.signal import butter, hilbert, sosfiltfilt

def zeitmerkmale(x: np.ndarray) -> dict:
    x = np.asarray(x, float)
    rms = float(np.sqrt(np.mean(x ** 2)))
    return {"rms": rms, "crest": float(np.max(np.abs(x)) / rms),
            "kurtosis": float(np.mean((x - x.mean()) ** 4) / np.var(x) ** 2)}

def spektrum(x: np.ndarray, fs: float, fenster: bool = True):
    x = np.asarray(x, float) - np.mean(x)
    w = np.hanning(len(x)) if fenster else np.ones(len(x))
    amp = np.abs(np.fft.rfft(x * w)) * 2 / w.sum()          # Amplitude korrekt zum Fenster skaliert
    return np.fft.rfftfreq(len(x), 1 / fs), amp

def huellkurvenspektrum(x: np.ndarray, fs: float, band=(2000.0, 5000.0)):
    sos = butter(4, band, btype="band", fs=fs, output="sos")
    huelle = np.abs(hilbert(sosfiltfilt(sos, x)))
    return spektrum(huelle, fs)

if __name__ == "__main__":
    d = pd.read_csv("uebung/daten/lager_signal.csv")
    x, fs = d["vib_g"].to_numpy(), 12_800
    print({k: round(v, 3) for k, v in zeitmerkmale(x).items()})
    f, a = huellkurvenspektrum(x, fs)
    m = (f > 30) & (f < 400)
    print(f"Hüllkurve: stärkste Linie bei {f[m][np.argmax(a[m])]:.1f} Hz (erwartet: Stoßfrequenz 87 Hz und Vielfache)")
