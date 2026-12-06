"""Schnittstelle für den Modellvergleich: austauschbare Prognosefunktionen, gleiche Folds (Termin 9).
Aufruf: python code/python/modellvergleich.py"""
import numpy as np
from rolling_mase import rolling_origin           # Hilfsprogramm aus dem selben Verzeichnis (Termin 9)

rng = np.random.default_rng(9)
y = 50 + 10 * np.sin(2 * np.pi * np.arange(24 * 40) / 24) + rng.normal(0, 1, 24 * 40)

# >>> snippet
import numpy as np

def prognose_naive(y, h, m=24):                  # Saison-Naive
    return np.tile(y[-m:], int(np.ceil(h / m)))[:h]

def prognose_fm(y, h):
    # Hier die Schnittstelle des gewählten Foundation Models einsetzen
    # und Version, Gewichtsquelle und Lizenz im Bericht dokumentieren.
    raise NotImplementedError

for name, fn in {"naive": prognose_naive, "fm": prognose_fm}.items():
    try:
        print(name, rolling_origin(y, h=24, n_folds=10, forecast_fn=fn))
    except NotImplementedError:
        print(name, "noch nicht angeschlossen")
# <<< snippet
