"""Bootstrap-Konfidenzintervall des Medians (Termin 6). Aufruf: python code/python/bootstrap.py"""
import numpy as np

rms_defekt = np.random.default_rng(1).normal(0.9, 0.12, 40)     # 40 RMS-Werte defekter Fenster (synthetisch)

# >>> snippet
import numpy as np

rng = np.random.default_rng(0)
x   = np.asarray(rms_defekt)
med = [np.median(rng.choice(x, size=len(x), replace=True))
       for _ in range(2000)]
print(np.percentile(med, [2.5, 97.5]))          # 95-%-Intervall des Medians
# <<< snippet
lo, hi = np.percentile(med, [2.5, 97.5])
assert lo < np.median(x) < hi
