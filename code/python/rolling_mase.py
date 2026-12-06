"""Evaluationsprotokoll: Rolling Origin und MASE (Termin 9). Aufruf: python code/python/rolling_mase.py"""
import numpy as np

# >>> snippet
import numpy as np

def mase(y_true, y_pred, y_train, m=1):
    skala = np.mean(np.abs(y_train[m:] - y_train[:-m]))  # Naive-Fehler
    return np.mean(np.abs(y_true - y_pred)) / skala

def rolling_origin(y, h, n_folds, forecast_fn):
    scores = []
    for k in range(n_folds, 0, -1):
        cut  = len(y) - k * h
        pred = forecast_fn(y[:cut], h)   # nur Vergangenheit sichtbar
        scores.append(mase(y[cut:cut + h], pred, y[:cut]))
    return float(np.mean(scores))
# <<< snippet

def naiv(vergangenheit, h):
    return np.repeat(vergangenheit[-1], h)

def saison_naiv(vergangenheit, h, periode=24):
    return np.resize(vergangenheit[-periode:], h)

if __name__ == "__main__":
    rng = np.random.default_rng(9)
    t = np.arange(24 * 40)
    last = 50 + 10 * np.sin(2 * np.pi * t / 24) + rng.normal(0, 1, len(t))      # synthetische Last mit Tagesgang
    m_naiv = rolling_origin(last, h=24, n_folds=10, forecast_fn=naiv)
    m_saison = rolling_origin(last, h=24, n_folds=10, forecast_fn=saison_naiv)
    print(f"MASE naiv = {m_naiv:.3f}   MASE saisonnaiv = {m_saison:.3f}")
    assert m_saison < m_naiv, "Bei starkem Tagesgang schlägt die saisonnaive Prognose die naive"
