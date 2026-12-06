"""Zerlegung einer Zeitreihe in Trend, Saison und Rest mit STL (Termin 6).
Aufruf: pip install statsmodels pandas numpy && python code/python/stl_zerlegung.py"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(6)
idx = pd.date_range("2026-03-01", periods=1440 * 6, freq="min")                   # sechs Tage Minutenwerte
serie = pd.Series(20 + 0.0005 * np.arange(len(idx)) + 5 * np.sin(2 * np.pi * np.arange(len(idx)) / 1440)
                  + rng.normal(0, 0.5, len(idx)), index=idx)                      # Trend + Tageszyklus + Rauschen

# >>> snippet
from statsmodels.tsa.seasonal import STL

# Minutenwerte, Tageszyklus: period = 24 * 60
res = STL(serie, period=1440, robust=True).fit()
trend, saison, rest = res.trend, res.seasonal, res.resid
rest.abs().describe()          # Reststreuung: Basis für Anomalieschwellen
# <<< snippet
print(rest.abs().describe())
print("Reststreuung (Std):", round(float(rest.std()), 3), "| erzeugtes Rauschen: 0.5")
assert rest.std() < 1.0, "Der Rest sollte nur noch das Rauschen enthalten"
