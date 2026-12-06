"""Python-Umgebung prüfen und ersten Blick auf Messdaten werfen (Termin 1).
Einrichtung im Terminal:
    python -m venv .venv
    source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
    pip install pandas numpy scipy matplotlib scikit-learn jupyter
Aufruf: python code/python/umgebung_pruefen.py [messung.csv]   (ohne Argument wird messung_001.csv aus der Messdatei erzeugt)"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

print("Python", sys.version.split()[0], "| numpy", np.__version__, "| pandas", pd.__version__)
if len(sys.argv) > 1:
    pfad = sys.argv[1]
else:                                                     # messung_001.csv mit Zeitstempelspalte t erzeugen
    roh = pd.read_csv(Path(__file__).resolve().parents[2] / "uebung" / "daten" / "antrieb_messung.csv")
    pd.DataFrame({"t": pd.Timestamp("2026-03-04 09:00:00") + pd.to_timedelta(roh["zeit_s"], unit="s"),
                  "wert": roh["vib_g"]}).to_csv("messung_001.csv", index=False)
    pfad = "messung_001.csv"

# >>> snippet
# erster Blick auf die Daten
import pandas as pd
df = pd.read_csv("messung_001.csv", parse_dates=["t"])
df.info()                          # Typen, Fehlwerte
print(df.describe())               # Wertebereiche
print(df["t"].diff().describe())   # Abtastintervall, Lücken
# <<< snippet
