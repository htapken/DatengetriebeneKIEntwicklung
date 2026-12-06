"""Erzeugt uebung/daten/antriebsmonitor_datenbankskripte.zip: create- und insert-Skripte für alle Datenbankbeispiele.
Aufruf (Projektwurzel): python tools/make_sqlzip.py
Die Messwerte stammen aus uebung/daten/antrieb_messung.csv und lager_merkmale.csv, die Skripte sind deterministisch."""
import csv, io, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DAT = ROOT / "uebung" / "daten"
OUT = DAT / "antriebsmonitor_datenbankskripte.zip"
N_ROWS = 5000                                   # Messwerte je Kanal (5 s bei 1 kHz): genug für Abfragen, klein im Download

def lies(name):
    with open(DAT / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

antrieb = [(1, "ASM 4-polig", 5.5), (2, "ASM 4-polig", 7.5), (3, "PMSM", 3.0)]
sensor = [(1, 1, "strom_l1", "A", 1000), (2, 1, "vibration_x", "g", 1000), (3, 1, "temperatur", "degC", 1000),
          (4, 2, "vibration_x", "g", 12800), (5, 3, "vibration_x", "g", 12800)]
mess = lies("antrieb_messung.csv")[:N_ROWS]
# Messreihen 1-3 stammen aus antrieb_messung.csv (Antrieb 1), 4-6 sind die Lagerreihen R01.. aus lager_merkmale.csv (Zustände)
rows_feat = lies("lager_merkmale.csv")
reihen_lager = sorted({(r["messreihe"], r["zustand"]) for r in rows_feat})
messreihen = [(1, 1, "2026-03-04 09:00:00+00", 1500, 12.0, "gesund"), (2, 2, "2026-03-04 09:00:00+00", 1500, 12.0, "gesund"),
              (3, 3, "2026-03-04 09:00:00+00", 1500, 12.0, "gesund")]
for k, (mr, z) in enumerate(reihen_lager, 4):
    messreihen.append((k, 4 if z != "innenring" else 5, f"2026-03-0{5 + (k % 3)} 10:00:00+00", 1500, 12.0, z))
kanal = {1: "strom_a", 2: "vib_g", 3: "temp_c"}
sekunden = lambda t: f"2026-03-04 09:00:{float(t):09.6f}+00"

def zeile(*v):
    return "(" + ", ".join("NULL" if x is None else (f"'{x}'" if isinstance(x, str) else repr(x)) for x in v) + ")"

def blocks(werte, kopf, n=500):
    s = ""
    for i in range(0, len(werte), n):
        s += kopf + "\n" + ",\n".join(werte[i:i + n]) + ";\n"
    return s

files = {}
# ------------------------------------------------------------------ PostgreSQL (getestet mit 16.15)
files["postgresql/01_create_schema.sql"] = """-- AntriebsMonitor: Schema für PostgreSQL 16 (Syntax gilt unverändert ab 14; getestet mit 16.15)
CREATE TABLE antrieb (
  antrieb_id      SERIAL PRIMARY KEY,
  typ             TEXT NOT NULL,
  nennleistung_kw NUMERIC(6,2) CHECK (nennleistung_kw > 0)
);

CREATE TABLE sensor (
  sensor_id     SERIAL PRIMARY KEY,
  antrieb_id    INT  NOT NULL REFERENCES antrieb,
  messgroesse   TEXT NOT NULL,      -- z. B. vibration_x, strom_l1
  einheit       TEXT NOT NULL,      -- z. B. m/s^2, A
  abtastrate_hz NUMERIC NOT NULL CHECK (abtastrate_hz > 0)
);

CREATE TABLE messreihe (
  messreihe_id SERIAL PRIMARY KEY,
  sensor_id    INT NOT NULL REFERENCES sensor,
  start_ts     TIMESTAMPTZ NOT NULL,
  drehzahl_rpm INT,
  last_nm      NUMERIC,
  zustand      TEXT            -- Label, z. B. gesund, aussenring, innenring
);

CREATE TABLE messwert (
  messreihe_id INT NOT NULL REFERENCES messreihe,
  ts           TIMESTAMPTZ NOT NULL,
  wert         DOUBLE PRECISION NOT NULL,
  PRIMARY KEY (messreihe_id, ts)
);

CREATE INDEX idx_messreihe_zustand ON messreihe (zustand);
"""
ins = blocks([zeile(*a) for a in antrieb], "INSERT INTO antrieb (antrieb_id, typ, nennleistung_kw) VALUES")
ins += blocks([zeile(*s) for s in sensor], "INSERT INTO sensor (sensor_id, antrieb_id, messgroesse, einheit, abtastrate_hz) VALUES")
ins += blocks([zeile(*m) for m in messreihen], "INSERT INTO messreihe (messreihe_id, sensor_id, start_ts, drehzahl_rpm, last_nm, zustand) VALUES")
ins += "SELECT setval('antrieb_antrieb_id_seq', 3), setval('sensor_sensor_id_seq', 5), setval('messreihe_messreihe_id_seq', %d);\n" % len(messreihen)
files["postgresql/02_insert_stammdaten.sql"] = "-- Stammdaten und Messreihen (nach 01_create_schema.sql ausführen)\n" + ins
mw = ""
for mid, col in kanal.items():
    vals = [zeile(mid, sekunden(r["zeit_s"]), float(r[col])) for r in mess if r[col] != ""]
    mw += blocks(vals, "INSERT INTO messwert (messreihe_id, ts, wert) VALUES")
files["postgresql/03_insert_messwerte.sql"] = f"-- {N_ROWS} Messwerte je Kanal aus antrieb_messung.csv (Fehlwerte ausgelassen)\n" + mw
files["postgresql/04_create_dwh.sql"] = """-- Sternschema für die Fenstermerkmale (Termin 5), PostgreSQL 16
CREATE TABLE dim_antrieb (antrieb_key SERIAL PRIMARY KEY, antrieb_nk TEXT NOT NULL, typ TEXT, nennleistung_kw NUMERIC);
CREATE TABLE dim_zustand (zustand_key SERIAL PRIMARY KEY, zustand TEXT, schweregrad INT);
CREATE TABLE dim_sensor (
  sensor_key SERIAL PRIMARY KEY, sensor_nk TEXT NOT NULL, typ TEXT, abtastrate_hz NUMERIC,
  gueltig_von TIMESTAMPTZ NOT NULL, gueltig_bis TIMESTAMPTZ NOT NULL, aktuell BOOLEAN NOT NULL);
CREATE TABLE dim_zeit (zeit_key INT PRIMARY KEY, tag DATE NOT NULL, monat INT, kalenderwoche INT);
CREATE TABLE fakt_fenster (
  zeit_key    INT REFERENCES dim_zeit,
  antrieb_key INT REFERENCES dim_antrieb,
  sensor_key  INT REFERENCES dim_sensor,
  zustand_key INT REFERENCES dim_zustand,
  rms DOUBLE PRECISION, kurtosis DOUBLE PRECISION,
  crest DOUBLE PRECISION, n_samples INT NOT NULL);
"""
d = "INSERT INTO dim_antrieb (antrieb_nk, typ, nennleistung_kw) VALUES\n('A-001', 'ASM 4-polig', 5.5),\n('A-002', 'ASM 4-polig', 7.5),\n('A-003', 'PMSM', 3.0);\n"
d += "INSERT INTO dim_zustand (zustand, schweregrad) VALUES ('gesund', 0), ('aussenring', 2), ('innenring', 3);\n"
d += "INSERT INTO dim_sensor (sensor_nk, typ, abtastrate_hz, gueltig_von, gueltig_bis, aktuell) VALUES\n('S-017', 'MEMS-Beschleunigung', 4000, '2026-01-01', '2026-03-05', false),\n('S-017', 'MEMS-Beschleunigung', 12800, '2026-03-05', '9999-12-31', true);\n"
d += "INSERT INTO dim_zeit (zeit_key, tag, monat, kalenderwoche) VALUES (20260305, '2026-03-05', 3, 10), (20260306, '2026-03-06', 3, 10), (20260307, '2026-03-07', 3, 10);\n"
zk = {"gesund": 1, "aussenring": 2, "innenring": 3}
vals = [f"(20260305, {1 + (i % 3)}, 2, {zk[r['zustand']]}, {r['rms']}, {r['kurtosis']}, {r['crest']}, 2048)" for i, r in enumerate(rows_feat)]
d += blocks(vals, "INSERT INTO fakt_fenster (zeit_key, antrieb_key, sensor_key, zustand_key, rms, kurtosis, crest, n_samples) VALUES")
files["postgresql/05_insert_dwh.sql"] = "-- Dimensionen und " + str(len(rows_feat)) + " Faktenzeilen aus lager_merkmale.csv (nach 04_create_dwh.sql)\n" + d
# ------------------------------------------------------------------ SQLite (getestet mit 3.45)
files["sqlite/01_create_schema.sql"] = """-- AntriebsMonitor: Schema für SQLite 3 (getestet mit 3.45); Zeitstempel als ISO-Text
PRAGMA foreign_keys = ON;
CREATE TABLE antrieb (antrieb_id INTEGER PRIMARY KEY, typ TEXT NOT NULL, nennleistung_kw REAL CHECK (nennleistung_kw > 0));
CREATE TABLE sensor (
  sensor_id INTEGER PRIMARY KEY, antrieb_id INTEGER NOT NULL REFERENCES antrieb,
  messgroesse TEXT NOT NULL, einheit TEXT NOT NULL, abtastrate_hz REAL NOT NULL CHECK (abtastrate_hz > 0));
CREATE TABLE messreihe (
  messreihe_id INTEGER PRIMARY KEY, sensor_id INTEGER NOT NULL REFERENCES sensor,
  start_ts TEXT NOT NULL, drehzahl_rpm INTEGER, last_nm REAL, zustand TEXT);
CREATE TABLE messwert (
  messreihe_id INTEGER NOT NULL REFERENCES messreihe, ts TEXT NOT NULL, wert REAL NOT NULL,
  PRIMARY KEY (messreihe_id, ts)) WITHOUT ROWID;
CREATE INDEX idx_messreihe_zustand ON messreihe (zustand);
"""
files["sqlite/02_insert_stammdaten.sql"] = files["postgresql/02_insert_stammdaten.sql"].split("SELECT setval")[0].replace("+00", "")
files["sqlite/03_insert_messwerte.sql"] = files["postgresql/03_insert_messwerte.sql"].replace("+00'", "'")
# ------------------------------------------------------------------ TimescaleDB (Erweiterung auf PostgreSQL)
files["timescaledb/01_create_hypertable.sql"] = """-- TimescaleDB 2.x (Erweiterung für PostgreSQL; Image timescale/timescaledb:latest-pg18)
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE TABLE messwert (
  ts timestamptz NOT NULL, sensor_id int, wert double precision);
SELECT create_hypertable('messwert', 'ts');     -- Chunks nach Zeit
ALTER TABLE messwert SET (
  timescaledb.compress,
  timescaledb.compress_segmentby = 'sensor_id');
"""
files["timescaledb/02_insert_messwerte.sql"] = """-- 200.000 synthetische Werte (1 Sensor, 1 kHz, ab jetzt rückwärts); keine externe Datei nötig
INSERT INTO messwert (ts, sensor_id, wert)
SELECT now() - (g * interval '1 millisecond'), 2, sin(g / 20.0) + 0.1 * random()
FROM generate_series(1, 200000) AS g;
"""
# ------------------------------------------------------------------ MongoDB
docs = []
for k, (mr, z) in enumerate(reihen_lager[:6]):
    rr = [r for r in rows_feat if r["messreihe"] == mr]
    rms = sum(float(r["rms"]) for r in rr) / len(rr)
    docs.append(f'  {{antrieb: {{id: {1 + k % 3}, typ: "ASM 4-polig", kw: 5.5}}, betriebspunkt: {{drehzahl_rpm: {1300 + 100 * (k % 3)}, last_nm: 12.0}},\n'
                f'   zustand: "{ "lagerschaden_" + z if z != "gesund" else z}", start: ISODate("2026-03-0{4 + k % 3}T09:00:00Z"),\n'
                f'   sensoren: [{{messgroesse: "vibration_x", einheit: "g", abtastrate_hz: 12800}}], kennzahlen: {{rms: {rms:.4f}}}}}')
files["mongodb/01_create_und_insert.js"] = ("// MongoDB 8.x, Ausführung: mongosh antrieb 01_create_und_insert.js\n"
    "db.messreihen.drop();\ndb.createCollection(\"messreihen\");\ndb.messreihen.createIndex({zustand: 1, \"betriebspunkt.drehzahl_rpm\": 1});\n"
    "db.messreihen.insertMany([\n" + ",\n".join(docs) + "\n]);\nprint(db.messreihen.countDocuments());\n")
# ------------------------------------------------------------------ Cassandra
cql = "-- Apache Cassandra 5.0, Ausführung: cqlsh -f 01_create_und_insert.cql\nCREATE KEYSPACE IF NOT EXISTS antrieb WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};\nUSE antrieb;\n"
cql += "CREATE TABLE IF NOT EXISTS messfenster (\n  antrieb_id int, tag date, ts timestamp, sensor text, rms double,\n  PRIMARY KEY ((antrieb_id, tag), ts, sensor)\n) WITH CLUSTERING ORDER BY (ts DESC);\n"
for i, r in enumerate(rows_feat[:60]):
    cql += f"INSERT INTO messfenster (antrieb_id, tag, ts, sensor, rms) VALUES (1, '2026-03-04', '2026-03-04 09:{i // 60:02d}:{i % 60:02d}+0000', 'vibration_x', {r['rms']});\n"
files["cassandra/01_create_und_insert.cql"] = cql
# ------------------------------------------------------------------ Neo4j
cy = "// Neo4j (Cypher 5), Ausführung: cypher-shell -f 01_create_und_insert.cypher\nMATCH (n) DETACH DELETE n;\n"
cy += "CREATE (a:Antrieb {id: 1, typ: 'ASM 4-polig'});\nCREATE (a2:Antrieb {id: 2, typ: 'ASM 4-polig'});\n"
for sid, aid, g, e, fs in sensor:
    cy += f"MATCH (a:Antrieb {{id: {aid if aid < 3 else 2}}}) CREATE (a)-[:HAT_SENSOR]->(:Sensor {{id: {sid}, messgroesse: '{g}', einheit: '{e}'}});\n"
for mid, sid, st, drz, l, z in messreihen:
    cy += f"MATCH (s:Sensor {{id: {sid}}}) CREATE (s)-[:LIEFERT]->(:Messreihe {{id: {mid}, zustand: '{z}'}});\n"
files["neo4j/01_create_und_insert.cypher"] = cy
# ------------------------------------------------------------------ InfluxDB (Line Protocol)
t0 = 1772614800
lp = "# InfluxDB Line Protocol (v2 und v3): influx write -b antrieb -f messwerte.lp   bzw.   influxdb3 write --database antrieb --file messwerte.lp\n"
for i, r in enumerate(mess[:2000]):
    ns = t0 * 10**9 + int(round(float(r["zeit_s"]) * 1e9))
    lp += f"vibration,antrieb=1,sensor=x value={r['vib_g']} {ns}\n" if r["vib_g"] != "" else ""
    lp += f"temperatur,antrieb=1 value={r['temp_c']} {ns}\n" if i % 100 == 0 and r["temp_c"] != "" else ""
files["influxdb/messwerte.lp"] = lp
files["README.txt"] = """AntriebsMonitor: create- und insert-Skripte (Modul 11M2000 Datengetriebene (KI-)Entwicklung)

Reihenfolge je Verzeichnis: 01_create... vor 02_insert..., 03_insert..., 04_create..., 05_insert...
  postgresql/   PostgreSQL 16 (getestet mit 16.15; Syntax gilt unverändert in 17 und 18)
                createdb antrieb && for f in postgresql/0*.sql; do psql -d antrieb -v ON_ERROR_STOP=1 -f $f; done
  sqlite/       SQLite 3.45 oder neuer
                for f in sqlite/0*.sql; do sqlite3 antrieb.db < $f; done
  timescaledb/  TimescaleDB 2.x auf PostgreSQL (nicht lokal getestet; Image timescale/timescaledb:latest-pg18)
  mongodb/      MongoDB 8.x, mongosh (nicht lokal getestet)
  cassandra/    Apache Cassandra 5.0, cqlsh (nicht lokal getestet)
  neo4j/        Neo4j mit Cypher 5, cypher-shell (nicht lokal getestet)
  influxdb/     Line Protocol (nicht lokal getestet)

Datenbasis: uebung/daten/antrieb_messung.csv (erste %d Zeilen je Kanal) und lager_merkmale.csv.
Zugangsdaten gehören nie in den Quelltext: Programme lesen PGHOST, PGDATABASE, PGUSER, PGPASSWORD aus der Umgebung.
""" % N_ROWS
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for name, text in sorted(files.items()):
        z.writestr("antriebsmonitor_datenbankskripte/" + name, text)
print(OUT.name, OUT.stat().st_size // 1024, "kB,", len(files), "Dateien")
