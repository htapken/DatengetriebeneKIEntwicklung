"""Beispiel für KI-gestütztes Programmieren (Termin 11): Funktion + Tests als Leitplanke.

Aufgabe an den Assistenten: „Zähle Lücken in einer Zeitstempelreihe: Abstand größer als 1,5 Abtastperioden.“
Die Funktion unten ist die geprüfte Fassung. Die naive Fassung (Kommentar) hatte drei Fehler, die erst die Tests aufdeckten.
"""
import numpy as np

def zaehle_luecken(zeit_s, fs: float) -> int:
    zeit = np.asarray(zeit_s, dtype=float)
    if zeit.size < 2:
        return 0
    if np.any(np.diff(zeit) <= 0):
        raise ValueError("Zeitstempel müssen streng monoton wachsen (Duplikate vorher entfernen)")
    return int(np.sum(np.diff(zeit) > 1.5 / fs))

# Naive Erstfassung (so liefern Assistenten sie oft):
#   def zaehle_luecken(zeit, fs):
#       return sum(1 for i in range(1, len(zeit)) if zeit[i] - zeit[i - 1] > 1 / fs)
# Fehler 1: Schwelle 1/fs meldet wegen Rundung fast jeden Abstand als Lücke.
# Fehler 2: Duplikate (Abstand 0) und Rückwärtssprünge bleiben unbemerkt.
# Fehler 3: leere oder einelementige Reihen führen nicht zu einem klaren Ergebnis.
