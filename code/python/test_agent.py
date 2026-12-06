from agent import agent, RegelModell, Modell

def test_regelmodell_erreicht_antwort():
    l = agent("Grenzwert?", RegelModell())
    assert l.verlauf[-1]["rolle"] == "antwort" and l.schritte == 4

class Endlos:
    def entscheide(self, verlauf): return {"werkzeug": "rms", "args": {"werte": [1.0]}}

def test_obergrenze_stoppt_endlosschleife():
    l = agent("x", Endlos(), max_schritte=3)
    assert l.verlauf[-1]["rolle"] == "abbruch" and l.schritte == 3

class Boese:
    def entscheide(self, verlauf):
        return {"werkzeug": "loesche_alles", "args": {}} if len(verlauf) < 2 else {"antwort": "ok"}

def test_unbekanntes_werkzeug_wird_nicht_ausgefuehrt():
    l = agent("x", Boese())
    assert any(v["rolle"] == "fehler" for v in l.verlauf)
