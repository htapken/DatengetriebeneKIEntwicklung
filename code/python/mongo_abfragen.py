"""MongoDB: Abfrage und Aggregation über Messreihen-Dokumente (Termin 3).
Voraussetzung: laufender MongoDB-8.x-Server und die Daten aus mongodb/01_create_und_insert.js
(uebung/daten/antriebsmonitor_datenbankskripte.zip; Aufruf: mongosh antrieb 01_create_und_insert.js).
Zugangsdaten über die Umgebungsvariable MONGODB_URI (Standard: mongodb://localhost:27017), nie im Quelltext.
Aufruf: pip install pymongo && python code/python/mongo_abfragen.py"""
import os
from pymongo import MongoClient

db = MongoClient(os.environ.get("MONGODB_URI", "mongodb://localhost:27017"))["antrieb"]

# >>> snippet
treffer = list(db.messreihen.find(
    {"zustand": "lagerschaden_aussenring",
     "betriebspunkt.drehzahl_rpm": {"$gte": 1400}},
    {"antrieb.id": 1, "start": 1}).sort("start", -1).limit(10))

gruppen = list(db.messreihen.aggregate([
    {"$match": {"sensoren.messgroesse": "vibration_x"}},
    {"$group": {"_id": "$zustand", "n": {"$sum": 1},
                "rms_mittel": {"$avg": "$kennzahlen.rms"}}},
    {"$sort": {"n": -1}}]))
# <<< snippet
print(len(treffer), "Treffer")
for g in gruppen:
    print(g)
