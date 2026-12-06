"""Pipeline-Skelett mit Schritten als Funktionen: extrahieren, prüfen, transformieren, laden (Termin 4).
Aufruf (Projektwurzel): python code/python/pipeline.py [quelle.csv] [ziel.parquet]   (benötigt pandas und pyarrow)"""
import logging, subprocess, sys, time
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("pipeline")

# >>> snippet
def extrahieren(pfad): ...        # Rohdaten lesen, nichts ändern
def pruefen(df):       ...        # Regeln aus der Vorlesung
def transformieren(df): ...       # Mapping, Einheiten, Zeitbasis
def laden(df, ziel):    ...       # in Zieltabelle oder Parquet

def lauf(quelle, ziel):
    roh = extrahieren(quelle)
    befund = pruefen(roh)         # Befund protokollieren
    sauber = transformieren(roh)
    laden(sauber, ziel)
    return befund
# <<< snippet

# Ab hier die Auslassungen aus dem Skelett: eine lauffähige Fassung der vier Schritte
def extrahieren(pfad):
    return pd.read_csv(pfad)

def pruefen(df):
    regeln = {"zeit_monoton": df["zeit_s"].is_monotonic_increasing,
              "keine_duplikate": not df["zeit_s"].duplicated().any(),
              "strom_plausibel": bool(df["strom_a"].between(-50, 50).all()),
              "fehlquote_ok": bool(df["strom_a"].isna().mean() < 0.02)}
    return {k: bool(v) for k, v in regeln.items()}

def transformieren(df):
    d = df.drop_duplicates("zeit_s").rename(columns={"zeit_s": "ts", "strom_a": "strom_l1", "vib_g": "vibration_x", "temp_c": "temperatur"})
    d["vibration_x_ms2"] = d["vibration_x"] * 9.80665          # Einheit g -> m/s^2
    return d

def laden(df, ziel):
    df.to_parquet(ziel, index=False)

def lauf(quelle, ziel):                                         # Fassung mit Protokoll: Quelle, Zeilenzahlen, Dauer, Commit
    t0 = time.perf_counter()
    roh = extrahieren(quelle)
    befund = pruefen(roh)
    log.info("Befund: %s", befund)
    sauber = transformieren(roh)
    laden(sauber, ziel)
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() or "-"
    except FileNotFoundError:
        commit = "-"
    log.info("Quelle=%s Zeilen_roh=%d Zeilen_sauber=%d Dauer=%.2fs Commit=%s", quelle, len(roh), len(sauber), time.perf_counter() - t0, commit)
    return befund

if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "uebung/daten/antrieb_messung.csv"
    z = sys.argv[2] if len(sys.argv) > 2 else "antrieb_sauber.parquet"
    lauf(q, z)
