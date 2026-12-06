# AGENTS.md (Auszug, Semesterprojekt AntriebsMonitor)
## Build und Tests
- Python: python -m pytest -q   (Python 3.12+, numpy, pandas, scikit-learn)
- Java:   java -ea code/java/Luecken.java   (Java 21+)
## Konventionen
- Zeitstempel in Sekunden (float) oder ISO 8601 in UTC; Abtastrate immer als Parameter fs
- Kein Zufall ohne Seed; Datensplit immer nach Messreihe, nie nach Fenster
- Datenbankzugriff nur mit Parametern (keine String-Verkettung), Zugangsdaten aus Umgebungsvariablen
## Grenzen
- Keine neuen Abhängigkeiten ohne Rückfrage; keine Änderungen unter uebung/daten/
