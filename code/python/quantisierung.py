"""Post-Training-Quantisierung auf int8 von Hand: Skalierung, Rundung, Fehler (Termin 10)."""
import numpy as np

def quantisiere(w: np.ndarray):
    """Symmetrisch, pro Tensor: w ≈ s * q mit q in [-127, 127]."""
    s = np.max(np.abs(w)) / 127.0
    return np.clip(np.round(w / s), -127, 127).astype(np.int8), s

def dequantisiere(q: np.ndarray, s: float) -> np.ndarray:
    return q.astype(np.float32) * s

if __name__ == "__main__":
    rng = np.random.default_rng(3)
    w = rng.normal(0, 0.2, size=(64, 32)).astype(np.float32)
    q, s = quantisiere(w)
    fehler = np.abs(w - dequantisiere(q, s))
    print(f"Skala {s:.5f}; Speicher {w.nbytes} B -> {q.nbytes} B; max. Fehler {fehler.max():.5f} (<= s/2 = {s / 2:.5f})")
    x = rng.normal(size=32).astype(np.float32)
    print("Ausgabe-Abweichung (float vs. int8):", float(np.max(np.abs(w @ x - dequantisiere(q, s) @ x))))
