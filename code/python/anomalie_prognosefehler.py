"""Anomalie über Prognosefehler: modifizierter z-Score mit MAD (Termin 9). Aufruf: python code/python/anomalie_prognosefehler.py"""
import numpy as np

rng = np.random.default_rng(3)
y_true = rng.normal(50, 1, 500); y_true[[100, 250]] += 8       # zwei echte Ausreißer
prognose_median = np.full(500, 50.0)

# >>> snippet
import numpy as np

resid = y_true - prognose_median
med   = np.median(resid)
mad   = np.median(np.abs(resid - med))
z     = 0.6745 * (resid - med) / mad     # modifizierter z-Score
alarm = np.abs(z) > 3.5                  # Schwelle: gesunde Validierung
# <<< snippet
print("Alarme bei Index:", np.flatnonzero(alarm))
assert {100, 250} <= set(np.flatnonzero(alarm))
