"""Tutorial SQL aus Python: SQLite (Standardbibliothek) und DuckDB; PostgreSQL als Kommentar.
Aufruf: python code/python/tutorial_sql_python.py"""
import sqlite3
from pathlib import Path
import duckdb

CSV = Path(__file__).resolve().parents[2] / "uebung" / "daten" / "antrieb_messung.csv"

# --- SQLite: parametrisierte Abfrage (nie Text verketten!)
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE messwert (zeit REAL, vib REAL, PRIMARY KEY (zeit))")
con.executemany("INSERT OR IGNORE INTO messwert VALUES (?, ?)", [(0.001 * i, (i % 7) / 7) for i in range(1000)])
grenze = 0.5
n = con.execute("SELECT count(*) FROM messwert WHERE vib > ?", (grenze,)).fetchone()[0]
print("SQLite:", n, "Zeilen über", grenze)

# --- DuckDB: CSV direkt abfragen, Fensterfunktion
sql = f"""
SELECT cast(zeit_s AS INTEGER) AS sekunde, count(*) AS n, round(sqrt(avg(vib_g * vib_g)), 3) AS rms
FROM read_csv_auto('{CSV.as_posix()}') GROUP BY 1 ORDER BY 1 LIMIT 3
"""
print("DuckDB:", duckdb.sql(sql).fetchall())

# --- PostgreSQL (psycopg 3): läuft nur mit Server, deshalb hier als Vorlage
# import psycopg
# with psycopg.connect("host=localhost port=5432 dbname=antrieb user=postgres password=...") as conn:
#     with conn.cursor() as cur:
#         cur.execute("SELECT count(*) FROM messwert WHERE wert > %s", (grenze,))   # %s statt Textverkettung
#         print(cur.fetchone())
#     # COPY für schnellen Import: with cur.copy("COPY messwert FROM STDIN (FORMAT csv)") as cp: cp.write(daten)
