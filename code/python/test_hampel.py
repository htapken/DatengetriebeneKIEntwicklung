import numpy as np
from hampel import hampel

def test_findet_spitzen():
    rng = np.random.default_rng(1)
    s = np.sin(np.linspace(0, 20, 500)) + 0.05 * rng.standard_normal(500)
    s[[50, 200, 333]] += 3.0
    assert set(np.flatnonzero(hampel(s))) == {50, 200, 333}

def test_ruhiges_signal_ohne_treffer():
    assert not hampel(np.ones(100)).any()          # MAD = 0: nichts melden

def test_randwerte_und_nan():
    s = np.ones(30); s[0] = 9.0; s[10] = np.nan; s[-1] = -9.0
    s += np.linspace(0, 0.01, 30)
    m = hampel(s, fenster=5)
    assert m[0] and m[-1] and not m[10]
