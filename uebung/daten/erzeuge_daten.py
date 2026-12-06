"""Erzeugt die synthetischen Übungsdaten des Szenarios AntriebsMonitor (deterministisch, Seed 11).

    python erzeuge_daten.py            # schreibt die CSV-Dateien in dieses Verzeichnis

Dateien:
  antrieb_messung.csv   20 s Messung bei 1 kHz: Zeit, Strom, Vibration, Temperatur (absichtlich mit Fehlern)
  lager_merkmale.csv    Merkmale je 0,5-s-Fenster mit Zustand (gesund, innenring, aussenring) und Messreihe
  lager_signal.csv      1 s Vibrationssignal bei 12,8 kHz mit Außenringschaden (für Hüllkurve und FFT)
Alle Daten sind synthetisch; es gibt keine realen Messwerte.
"""
import csv, os
import numpy as np
from numpy.fft import rfft, rfftfreq
from scipy.signal import butter, hilbert, sosfiltfilt

SOS = butter(4, [2000, 5000], btype='band', fs=12_800, output='sos')

HIER = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(11)


def messung():
    fs, n = 1000, 20_000
    t = np.arange(n) / fs
    strom = 5.0 + 1.2 * np.sin(2 * np.pi * 25 * t) + 0.15 * rng.standard_normal(n)
    vib = 0.8 * np.sin(2 * np.pi * 25 * t) + 0.25 * np.sin(2 * np.pi * 50 * t + 0.6) + 0.1 * rng.standard_normal(n)
    temp = 45 + 0.08 * t + 0.05 * rng.standard_normal(n)
    # absichtliche Fehler für die Qualitätsprüfung
    vib[4000:4100] = np.nan                       # Lücke von 100 ms als Fehlwerte
    for k in (2500, 9000, 15000):                 # Ausreißer
        vib[k] = 6.5
    vib[12000:12040] = 10.0                       # Sättigung (Messbereich ±10)
    zeit = [f'{x:.3f}' for x in t]
    zeit[7000] = zeit[6999]                       # doppelter Zeitstempel
    del_rows = set(range(16000, 16030))           # Zeilen fehlen komplett (Lücke im Zeitstempel)
    with open(os.path.join(HIER, 'antrieb_messung.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['zeit_s', 'strom_a', 'vib_g', 'temp_c'])
        for i in range(n):
            if i in del_rows:
                continue
            w.writerow([zeit[i], f'{strom[i]:.4f}', '' if np.isnan(vib[i]) else f'{vib[i]:.4f}', f'{temp[i]:.3f}'])


def lagersignal(fs, dauer, zustand, lauf):
    n = int(fs * dauer); t = np.arange(n) / fs
    x = 0.5 * np.sin(2 * np.pi * 25 * t) + 0.1 * rng.standard_normal(n) + 0.05 * lauf
    if zustand != 'gesund':
        f_stoss = {'aussenring': 87.0, 'innenring': 135.0}[zustand]
        amp = 0.6 if zustand == 'aussenring' else 0.5
        stoss = np.zeros(n)
        stoss[(np.arange(0, dauer, 1 / f_stoss) * fs).astype(int)] = amp
        tt = np.arange(0, 0.01, 1 / fs)
        impuls = np.exp(-tt * 900) * np.sin(2 * np.pi * 3500 * tt)
        x = x + np.convolve(stoss, impuls)[:n]
    return x


def merkmale():
    fs = 12_800
    kopf = ['messreihe', 'fenster', 'zustand', 'rms', 'crest', 'kurtosis', 'huellkurve_peak']
    with open(os.path.join(HIER, 'lager_merkmale.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(kopf)
        lauf = 0
        for z in ('gesund', 'innenring', 'aussenring'):
            for r in range(4):
                lauf += 1
                for k in range(20):
                    x = lagersignal(fs, 0.5, z, lauf)
                    rms = float(np.sqrt(np.mean(x ** 2)))
                    crest = float(np.max(np.abs(x)) / rms)
                    kurt = float(np.mean((x - x.mean()) ** 4) / np.var(x) ** 2)
                    # Hüllkurvenspektrum: Spitzenwert (60 bis 200 Hz) relativ zum Mittel (5 bis 400 Hz)
                    hk = np.abs(hilbert(sosfiltfilt(SOS, x)))
                    s = np.abs(rfft(hk - hk.mean())); fr = rfftfreq(len(hk), 1 / fs)
                    peak = float(s[(fr > 60) & (fr < 200)].max() / s[(fr > 5) & (fr < 400)].mean())
                    w.writerow([f'R{lauf:02d}', k, z, f'{rms:.4f}', f'{crest:.3f}', f'{kurt:.3f}', f'{peak:.3f}'])


def signal():
    fs = 12_800
    x = lagersignal(fs, 1.0, 'aussenring', 3)
    with open(os.path.join(HIER, 'lager_signal.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['zeit_s', 'vib_g'])
        for i, v in enumerate(x):
            w.writerow([f'{i / fs:.6f}', f'{v:.5f}'])


if __name__ == '__main__':
    messung(); merkmale(); signal()
    print('Dateien geschrieben in', HIER)
