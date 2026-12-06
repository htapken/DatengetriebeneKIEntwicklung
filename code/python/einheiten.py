"""Mapping von Quellspalten auf ein Zielschema und Einheitenumrechnung mit Referenzwerten testen (Termin 4).
Aufruf: python code/python/einheiten.py"""
# >>> snippet
MAPPING = {
  "strom.csv":       {"t": "ts", "I_L1": ("strom_l1", "A"),
                      "I_L2": ("strom_l2", "A")},
  "vibration.json":  {"time": "ts", "ax": ("vibration_x", "g")},
}
FAKTOR = {("g", "m/s^2"): 9.80665, ("mA", "A"): 1e-3}

def umrechnen(wert, von, nach):
    return wert if von == nach else wert * FAKTOR[(von, nach)]
# <<< snippet

def abbilden(quelle: str, zeile: dict) -> dict:
    """Wendet das Mapping auf eine Quellzeile an; unbekannte Spalten werden gemeldet, nicht stillschweigend verworfen."""
    ziel, regeln = {}, MAPPING[quelle]
    for spalte, wert in zeile.items():
        if spalte not in regeln:
            raise KeyError(f"{quelle}: Spalte {spalte} fehlt im Mapping")
        r = regeln[spalte]
        if isinstance(r, tuple):
            ziel[r[0]] = wert
        else:
            ziel[r] = wert
    return ziel

if __name__ == "__main__":
    assert umrechnen(1.0, "g", "m/s^2") == 9.80665             # Referenzwert
    assert abs(umrechnen(1500, "mA", "A") - 1.5) < 1e-12
    assert umrechnen(5.0, "A", "A") == 5.0
    print(abbilden("strom.csv", {"t": 0.0, "I_L1": 5.01, "I_L2": 4.98}))
    try:
        abbilden("strom.csv", {"t": 0.0, "I_L3": 1.0})
    except KeyError as e:
        print("Erwartete Meldung:", e)
    print("Tests bestanden")
