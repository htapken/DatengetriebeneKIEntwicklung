"""Validierungsregeln als Code: Die Pipeline bricht bei einem Verstoß ab (Termin 4).
Aufruf: python code/python/regeln.py [csv]"""
import sys
import pandas as pd

pfad = sys.argv[1] if len(sys.argv) > 1 else "uebung/daten/antrieb_messung.csv"
df = pd.read_csv(pfad).rename(columns={"zeit_s": "ts", "strom_a": "strom_l1"})
roh = len(df)
df = df.drop_duplicates("ts")             # Die Rohdatei enthält doppelte Zeitstempel; ohne diese Zeile bricht die Prüfung ab (Übung 4)
print(f"{roh - len(df)} doppelte Zeitstempel vorab entfernt")

# >>> snippet
regeln = {
  "zeit_monoton":    lambda d: d["ts"].is_monotonic_increasing,
  "keine_duplikate": lambda d: not d["ts"].duplicated().any(),
  "strom_plausibel": lambda d: d["strom_l1"].between(-50, 50).all(),
  "fehlquote_ok":    lambda d: d["strom_l1"].isna().mean() < 0.02,
}
befund = {name: bool(f(df)) for name, f in regeln.items()}
assert all(befund.values()), befund        # Pipeline bricht bei Verstoß ab
# <<< snippet
print(befund)
