"""Gold-Schicht abfragen: DuckDB direkt über Parquet-Dateien (Termin 5).
Das Programm erzeugt die Beispieldatei gold/fenster/fenster.parquet aus lager_merkmale.csv und fragt sie ab.
Aufruf (Projektwurzel): pip install duckdb pandas pyarrow && python code/python/duckdb_gold.py"""
from pathlib import Path
import pandas as pd

Path("gold/fenster").mkdir(parents=True, exist_ok=True)
pd.read_csv("uebung/daten/lager_merkmale.csv").to_parquet("gold/fenster/fenster.parquet", index=False)

# >>> snippet
import duckdb

con = duckdb.connect()
con.sql("""
  SELECT zustand, count(*) AS n, avg(rms) AS rms_mittel,
         quantile_cont(rms, 0.95) AS rms_p95
  FROM read_parquet('gold/fenster/*.parquet')
  GROUP BY zustand
  ORDER BY n DESC
""").show()
# <<< snippet
