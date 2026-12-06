"""Minimale Agentenschleife mit Werkzeugen für Messdaten (Termin 9).

Das Sprachmodell ist austauschbar (Schnittstelle `Modell`). Offline läuft ein regelbasiertes Modell,
das die Entscheidungen eines LLM nachstellt; so ist die Schleife ohne Netz, Kosten und Zufall testbar.
Aufruf: python code/python/agent.py
"""
from __future__ import annotations
import json, math
from pathlib import Path
from dataclasses import dataclass, field
from typing import Callable, Protocol
import pandas as pd

DATEN = Path(__file__).resolve().parents[2] / "uebung" / "daten"

# ---------- Werkzeuge: kleine, klar beschriebene, nur lesende Funktionen ----------
def lade_reihe(pfad: str, kanal: str) -> dict:
    df = pd.read_csv(pfad)
    return {"n": int(len(df)), "kanal": kanal, "werte": df[kanal].dropna().to_list()[:2000]}

def rms(werte: list[float]) -> dict:
    return {"rms": math.sqrt(sum(v * v for v in werte) / len(werte))}

def pruefe_grenzwert(wert: float, grenze: float) -> dict:
    return {"ueberschritten": wert > grenze, "wert": wert, "grenze": grenze}

WERKZEUGE: dict[str, Callable[..., dict]] = {"lade_reihe": lade_reihe, "rms": rms, "pruefe_grenzwert": pruefe_grenzwert}
ERLAUBT_OHNE_FREIGABE = set(WERKZEUGE)      # alle lesend; schreibende Werkzeuge bräuchten eine menschliche Freigabe

# ---------- Modellschnittstelle ----------
class Modell(Protocol):
    def entscheide(self, verlauf: list[dict]) -> dict:
        """Gibt {"werkzeug": name, "args": {...}} oder {"antwort": text} zurück."""

class RegelModell:
    """Stellt das Verhalten eines LLM nach: erst Daten laden, dann Kennzahl, dann Grenzwert, dann Antwort."""
    def entscheide(self, verlauf: list[dict]) -> dict:
        beob = [v for v in verlauf if v["rolle"] == "beobachtung"]
        if not beob:
            return {"werkzeug": "lade_reihe", "args": {"pfad": str(DATEN / "antrieb_messung.csv"), "kanal": "strom_a"}}
        if len(beob) == 1:
            return {"werkzeug": "rms", "args": {"werte": beob[0]["inhalt"]["werte"]}}
        if len(beob) == 2:
            return {"werkzeug": "pruefe_grenzwert", "args": {"wert": beob[1]["inhalt"]["rms"], "grenze": 6.0}}
        r = beob[2]["inhalt"]
        return {"antwort": f"Effektivwert {r['wert']:.2f} A; Grenze {r['grenze']} A "
                           f"{'überschritten' if r['ueberschritten'] else 'eingehalten'}."}

# ---------- Die Schleife ----------
@dataclass
class Lauf:
    verlauf: list[dict] = field(default_factory=list)
    schritte: int = 0

def agent(aufgabe: str, modell: Modell, max_schritte: int = 8, freigabe: Callable[[str, dict], bool] = lambda n, a: False) -> Lauf:
    lauf = Lauf(verlauf=[{"rolle": "aufgabe", "inhalt": aufgabe}])
    while lauf.schritte < max_schritte:                      # harte Obergrenze gegen Endlosschleifen und Kosten
        lauf.schritte += 1
        z = modell.entscheide(lauf.verlauf)
        if "antwort" in z:
            lauf.verlauf.append({"rolle": "antwort", "inhalt": z["antwort"]})
            return lauf
        name, args = z["werkzeug"], z["args"]
        if name not in WERKZEUGE:                            # Allowlist: unbekannte Werkzeuge werden nie ausgeführt
            lauf.verlauf.append({"rolle": "fehler", "inhalt": f"Werkzeug {name} nicht erlaubt"}); continue
        if name not in ERLAUBT_OHNE_FREIGABE and not freigabe(name, args):
            lauf.verlauf.append({"rolle": "fehler", "inhalt": "Freigabe verweigert"}); continue
        try:
            ergebnis = WERKZEUGE[name](**args)
        except Exception as e:                               # Fehler als Beobachtung zurückgeben, nicht abstürzen
            ergebnis = {"fehler": str(e)}
        lauf.verlauf.append({"rolle": "beobachtung", "werkzeug": name, "inhalt": ergebnis})
    lauf.verlauf.append({"rolle": "abbruch", "inhalt": "max_schritte erreicht"})
    return lauf

if __name__ == "__main__":
    l = agent("Ist der Motorstrom im Grenzwert?", RegelModell())
    for v in l.verlauf:
        text = json.dumps(v["inhalt"], ensure_ascii=False)
        print(f"{v['rolle']:12s} {v.get('werkzeug', ''):18s} {text[:90]}")
