"""Massenimport mit COPY statt Einzel-INSERT (Termin 2). Importiert Vibrationswerte in messreihe 2 von PostgreSQL.
Voraussetzung: Datenbank mit postgresql/01 bis 03 aus uebung/daten/antriebsmonitor_datenbankskripte.zip.
Zugangsdaten über PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE (Standard antrieb).
Aufruf (Projektwurzel): pip install "psycopg[binary]" && python code/python/massenimport.py"""
import csv, os
from datetime import datetime, timedelta, timezone
import psycopg

BASIS = datetime(2026, 3, 4, 9, 0, 0, tzinfo=timezone.utc)
with open("uebung/daten/antrieb_messung.csv", newline="") as f:
    r = csv.DictReader(f)
    # Zeilen ab Index 5000: die ersten 5000 Werte stehen schon in 03_insert_messwerte.sql
    zeilen, gesehen = [], set()
    for i, z in enumerate(r):
        if i < 5000 or z["vib_g"] == "" or z["zeit_s"] in gesehen:     # Fehlwerte und doppelte Zeitstempel der Rohdatei auslassen
            continue                                                    # (sonst verletzt COPY den Primärschlüssel)
        gesehen.add(z["zeit_s"])
        zeilen.append((2, BASIS + timedelta(seconds=float(z["zeit_s"])), float(z["vib_g"])))

# >>> snippet
import psycopg

with psycopg.connect("dbname=antrieb") as conn, conn.cursor() as cur:
    with cur.copy(
        "COPY messwert (messreihe_id, ts, wert) FROM STDIN") as cp:
        for zeile in zeilen:               # (id, zeitstempel, wert)
            cp.write_row(zeile)
# <<< snippet
with psycopg.connect(dbname=os.environ.get("PGDATABASE", "antrieb")) as conn:
    n = conn.execute("SELECT count(*) FROM messwert WHERE messreihe_id = 2").fetchone()[0]
    print(f"{len(zeilen)} Zeilen importiert; messreihe 2 enthält jetzt {n} Werte")
