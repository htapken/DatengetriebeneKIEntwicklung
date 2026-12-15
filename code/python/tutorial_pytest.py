"""Tutorial pytest: eine Datenfunktion mit Randfalltests. Aufruf: pytest -q code/python/tutorial_pytest.py"""
import math
import pytest


def luecken(zeiten, fs):
    """Index-Paare (i, i+1), zwischen denen mehr als 1,5 Abtastperioden liegen."""
    if fs <= 0:
        raise ValueError("fs muss positiv sein")
    grenze = 1.5 / fs
    return [(i, i + 1) for i in range(len(zeiten) - 1) if zeiten[i + 1] - zeiten[i] > grenze]


def test_keine_luecke():
    assert luecken([0.0, 0.001, 0.002], 1000) == []


def test_eine_luecke():
    assert luecken([0.0, 0.001, 0.010], 1000) == [(1, 2)]


@pytest.mark.parametrize("zeiten", [[], [0.0]])
def test_leere_und_einzelne_reihe(zeiten):
    assert luecken(zeiten, 1000) == []


def test_duplikat_ist_keine_luecke():
    assert luecken([0.0, 0.0, 0.001], 1000) == []


def test_ungueltige_rate():
    with pytest.raises(ValueError):
        luecken([0.0, 1.0], 0)


def test_nan_wird_nicht_als_luecke_gemeldet():
    # NaN-Vergleiche sind immer False: bewusst dokumentiertes Verhalten
    assert luecken([0.0, math.nan, 0.002], 1000) == []
