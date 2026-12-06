"""Messskelett für den Systemvergleich (Termin 3): gleiche Referenzabfrage in mehreren Systemen, Median und p95.
Läuft ohne Server mit SQLite (eingebaut) und DuckDB (pip install duckdb); weitere Systeme als Closure ergänzen.
Aufruf (Projektwurzel): python code/python/messskelett.py"""
import sqlite3
import pandas as pd

# >>> snippet
import time, statistics as st

def bench(fn, n=20):
    ts = []
    for _ in range(n):
        t0 = time.perf_counter(); fn()
        ts.append(time.perf_counter() - t0)
    ts.sort()
    return {"median_ms": 1e3 * st.median(ts),
            "p95_ms": 1e3 * ts[int(0.95 * n) - 1]}

# fn: Closure, die eine Referenzabfrage im jeweiligen System ausführt
# <<< snippet

df = pd.read_csv("uebung/daten/antrieb_messung.csv")
lite = sqlite3.connect(":memory:")
df.to_sql("messung", lite, index=False)
lite.execute("CREATE INDEX idx_zeit ON messung (zeit_s)")
ABFRAGE = "SELECT avg(vib_g), max(vib_g) FROM messung WHERE zeit_s BETWEEN 5 AND 15"
systeme = {"sqlite": lambda: lite.execute(ABFRAGE).fetchall()}
try:
    import duckdb
    duck = duckdb.connect()
    duck.register("messung", df)
    systeme["duckdb"] = lambda: duck.execute(ABFRAGE).fetchall()
except ImportError:
    print("DuckDB nicht installiert: nur SQLite wird gemessen")
for name, fn in systeme.items():
    fn()                                                  # Aufwärmen, nicht mitzählen
    print(f"{name:8s}", {k: round(v, 3) for k, v in bench(fn).items()})
