"""Dynamic Time Warping mit Sakoe-Chiba-Band (Termin 8). Aufruf: python code/python/dtw.py"""
import numpy as np

# >>> snippet
import numpy as np

def dtw(a, b, band=50):
    n, m = len(a), len(b)
    D = np.full((n + 1, m + 1), np.inf); D[0, 0] = 0.0
    for i in range(1, n + 1):
        for j in range(max(1, i - band), min(m, i + band) + 1):
            c = abs(a[i - 1] - b[j - 1])
            D[i, j] = c + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
    return D[n, m]
# <<< snippet

if __name__ == "__main__":
    t = np.linspace(0, 2 * np.pi, 120)
    a, b = np.sin(t), np.sin(t - 0.4)                       # zeitlich verschobene Kopie
    d_dtw, d_eukl = dtw(a, b, band=20), float(np.abs(a - b).sum())
    print(f"DTW = {d_dtw:.3f}   Summe der Beträge (starr) = {d_eukl:.3f}")
    assert dtw(a, a) == 0.0
    assert d_dtw < d_eukl, "DTW gleicht die Verschiebung aus"
    print("Tests bestanden")
