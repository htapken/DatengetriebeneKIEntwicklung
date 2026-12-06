"""Erste Qualitätsprüfung eines Messdatensatzes (Termin 1).
Aufruf: python code/python/qualitaet.py [csv-datei] [abtastrate_hz]"""
import sys
import pandas as pd

def qualitaet(df: pd.DataFrame, kanal: str, fs: float, bereich: tuple[float, float]) -> dict:
    """Kennzahlen eines Kanals: Fehlquote, doppelte Zeitstempel, Lücken, Sättigung."""
    x = df[kanal]
    dt = df["zeit_s"].diff().dropna()
    return {
        "fehlquote": float(x.isna().mean()),
        "duplikate": float(df["zeit_s"].duplicated().mean()),
        "luecken": int((dt > 1.5 / fs).sum()),
        "saettigung": float(((x <= bereich[0]) | (x >= bereich[1])).mean()),
    }

if __name__ == "__main__":
    pfad = sys.argv[1] if len(sys.argv) > 1 else "uebung/daten/antrieb_messung.csv"
    fs = float(sys.argv[2]) if len(sys.argv) > 2 else 1000.0
    df = pd.read_csv(pfad)
    assert df["zeit_s"].is_monotonic_increasing, "Zeitstempel nicht monoton: zuerst sortieren oder klären"
    for kanal, bereich in (("strom_a", (-20, 20)), ("vib_g", (-10, 10)), ("temp_c", (-40, 150))):
        k = qualitaet(df, kanal, fs, bereich)
        print(f"{kanal:8s} " + "  ".join(f"{n}={v:.4f}" if isinstance(v, float) else f"{n}={v}" for n, v in k.items()))
