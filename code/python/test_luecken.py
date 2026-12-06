import numpy as np, pytest
from luecken import zaehle_luecken

def test_ohne_luecke():
    assert zaehle_luecken(np.arange(0, 1, 0.001), 1000) == 0

def test_rundungsrauschen_ist_keine_luecke():
    t = np.arange(0, 1, 0.001) + np.random.default_rng(0).uniform(-1e-5, 1e-5, 1000)
    assert zaehle_luecken(np.sort(t), 1000) == 0

def test_zwei_luecken():
    t = np.delete(np.arange(0, 1, 0.001), [100, 101, 500])
    assert zaehle_luecken(t, 1000) == 2

def test_duplikat_wird_abgelehnt():
    with pytest.raises(ValueError):
        zaehle_luecken([0.0, 0.001, 0.001, 0.002], 1000)

def test_kurze_reihen():
    assert zaehle_luecken([], 1000) == 0 and zaehle_luecken([1.0], 1000) == 0
