"""Lag-Features mit Gradient Boosting als starke Prognose-Baseline (Termin 9). Aufruf: python code/python/lag_boosting.py"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(9)
t = np.arange(24 * 60)
serie = pd.Series(50 + 10 * np.sin(2 * np.pi * t / 24) + rng.normal(0, 1, len(t)))   # synthetische Last mit Tagesgang
h = 24

# >>> snippet
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

def lag_frame(s, lags=(1, 2, 3, 6, 12, 24)):
    d = pd.DataFrame({f"lag{l}": s.shift(l) for l in lags})
    d["y"] = s
    return d.dropna()

d = lag_frame(serie)
train, test = d.iloc[:-h], d.iloc[-h:]            # zeitliche Trennung
modell = HistGradientBoostingRegressor(random_state=0)
modell.fit(train.drop(columns="y"), train["y"])
prognose = modell.predict(test.drop(columns="y"))   # Ein-Schritt-Prognose
# <<< snippet
fehler = np.abs(prognose - test["y"].to_numpy()).mean()
naiv = np.abs(test["y"].to_numpy() - serie.shift(24).iloc[-h:].to_numpy()).mean()
print(f"MAE Boosting {fehler:.3f} | MAE saisonnaiv {naiv:.3f}")
