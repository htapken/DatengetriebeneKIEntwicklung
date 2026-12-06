"""Hampel-Filter: robuste Ausreißererkennung mit gleitendem Median und MAD (Termin 4)."""
import numpy as np

def hampel(x: np.ndarray, fenster: int = 21, schwelle: float = 6.0) -> np.ndarray:
    """Gibt eine Bool-Maske zurück: True = Ausreißer. fenster ungerade, Fehlwerte (NaN) werden übersprungen."""
    x = np.asarray(x, dtype=float)
    n, h = len(x), fenster // 2
    maske = np.zeros(n, dtype=bool)
    for i in range(n):
        if np.isnan(x[i]):
            continue
        w = x[max(0, i - h): i + h + 1]
        w = w[~np.isnan(w)]
        med = np.median(w)
        mad = 1.4826 * np.median(np.abs(w - med))     # Skalierung: MAD ≈ Standardabweichung bei Normalverteilung
        if mad > 0 and abs(x[i] - med) > schwelle * mad:
            maske[i] = True
    return maske

if __name__ == "__main__":
    rng = np.random.default_rng(1)
    s = np.sin(np.linspace(0, 20, 500)) + 0.05 * rng.standard_normal(500)
    s[[50, 200, 333]] += 3.0
    print("Ausreißer bei Index:", np.flatnonzero(hampel(s)))
