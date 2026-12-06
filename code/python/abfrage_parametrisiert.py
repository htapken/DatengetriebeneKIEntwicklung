"""Parametrisierte Abfrage auf PostgreSQL (Termin 2): Werte werden gebunden, nie in den SQL-Text geschrieben.
Voraussetzung: Datenbank mit den Skripten aus uebung/daten/antriebsmonitor_datenbankskripte.zip (postgresql/01 bis 03).
Zugangsdaten nur über Umgebungsvariablen: PGHOST, PGPORT, PGDATABASE (Standard antrieb), PGUSER, PGPASSWORD.
Aufruf: pip install "psycopg[binary]" pandas && python code/python/abfrage_parametrisiert.py"""
import os
import psycopg

conn = psycopg.connect(dbname=os.environ.get("PGDATABASE", "antrieb"))     # übrige Angaben liest libpq aus PG*-Variablen

# >>> snippet
import pandas as pd

with conn.cursor() as cur:
    cur.execute(
        "SELECT ts, wert FROM messwert "
        "WHERE messreihe_id = %s AND ts >= %s ORDER BY ts",
        (2, "2026-03-04"))
    df = pd.DataFrame(cur.fetchall(), columns=["ts", "wert"])
# <<< snippet
print(len(df), "Zeilen für messreihe_id = 2")
# Gegenprobe: Ein Angriffsstring bleibt ein Wert; der Treiber lehnt ihn als Zahl ab, statt fremde Zeilen zu liefern
try:
    with conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM messwert WHERE messreihe_id = %s", ("1 OR 1=1",))
except psycopg.errors.Error as e:
    conn.rollback()
    print("Angriffsstring abgelehnt:", type(e).__name__)
conn.close()
