"""Tutorial NumPy und pandas: Messreihe laden, Zeitbasis prüfen, resamplen, gleitende Kennzahlen.
Aufruf (im Projektordner): python code/python/tutorial_numpy_pandas.py"""
from pathlib import Path
import numpy as np
import pandas as pd

DATEI = Path(__file__).resolve().parents[2] / "uebung" / "daten" / "antrieb_messung.csv"

# 1. Laden und Zeit als Index
df = pd.read_csv(DATEI)
df["zeit"] = pd.to_timedelta(df["zeit_s"], unit="s")
df = df.set_index("zeit")
print(df.shape, list(df.columns))

# 2. Zeitbasis prüfen: Median der Abstände ist robuster als der Mittelwert
dt = df["zeit_s"].diff().median()
print(f"Abtastrate: {1 / dt:.0f} Hz")

# 3. Resampling: 1000 Hz auf 10 Hz, Mittelwert je Intervall
kurz = df[["strom_a", "vib_g", "temp_c"]].resample("100ms").mean()
print(len(kurz), "Zeilen nach dem Resampling")

# 4. Gleitende Kennzahlen: RMS der Vibration über 250 ms (NumPy für die Wurzel)
rms = np.sqrt((df["vib_g"] ** 2).rolling("250ms").mean())
print("RMS-Bereich:", round(rms.min(), 3), "bis", round(rms.max(), 3))
