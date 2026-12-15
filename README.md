# Datengetriebene (KI-)Entwicklung (11M2000)

Quarto-Projekt (reveal.js) mit Folien, Lernskripten, Übungen und Beispielcode für das Mastermodul **11M2000 Datengetriebene (KI-)Entwicklung**, Hochschule Osnabrück. Layout und Aufbau folgen dem Projekt *Datenbanken* (`htapken/Datenbanken`).

## Struktur

| Ordner | Inhalt |
|---|---|
| `vorlesung/` | Folien `vl01`–`vl11` (reveal.js); Inhalte in `_vlNN-inhalt.qmd`; Downloads (PDF, PPTX) |
| `skript/` | Lernskript: 11 ausformulierte Kapitel `vl01`–`vl11` (Fließtext, Abbildungen, Selbsttest); `folien-vlNN` = alle Folien als Anhangsseite |
| `praktikum/` | Praktikum (Pflicht, mit Abgabe): Übersicht, Blatt 1–5 (Versuche), Projektbericht, Abgabebogen |
| `uebung/` | **Lernpfade** `ub01`–`ub11` (freiwillig, mit Ergebniskontrolle), Daten (`uebung/daten`), Word-Downloads |
| `tutorials/` | Tutorials zu Bibliotheken (NumPy/pandas, SciPy, scikit-learn, SQL, ONNX, pytest); Programme `code/python/tutorial_*.py` |
| `code/python`, `code/java`, `code/cpp` | Vollständige, lauffähige Programme zu den Code-Folien (Python für alle; Java und C++ parallel bei algorithmischen Beispielen) |
| `loesungen/` | Musterlösungen (**nur im privaten Repo**) |
| `tools/` | PDF-Erzeugung, Tests, Export |

## Lokal arbeiten

```bash
pip install -r requirements.txt
quarto preview                 # öffentliche Sicht
quarto render --profile lehre  # mit Musterlösungen -> _site-lehre
bash tools/test_loesungen.sh   # alle Lösungen und Beispiele testen (privat)
java -Dstdout.encoding=UTF-8 -ea code/java/Qualitaet.java   # Java ab 21
g++ -std=c++17 -O2 -Wall code/cpp/qualitaet.cpp -o qualitaet && ./qualitaet
bash tools/test_programme.sh   # alle Programme starten
python tools/make_sqlzip.py    # create-/insert-Skripte aller DBMS als ZIP (uebung/daten)
```

## Zwei Repositories

`sync_repos.sh` verteilt das vollständige Paket (ZIP): das **private** Repo `DatengetriebeneKIEntwicklung-intern` erhält alles, das **öffentliche** Repo `DatengetriebeneKIEntwicklung` alles außer Musterlösungen und Testwerkzeugen, mit Leak-Check vor dem Push.

```bash
./sync_repos.sh --dry-run   # nur zeigen
./sync_repos.sh -m "Update Termin 9"
```

Voraussetzungen: `git`, `unzip`, `tar`; optional `gh` (prüft die Sichtbarkeit der Repos). Die Pipelines (`.github/workflows`) bauen die Website per GitHub Pages (öffentlich), testen den Beispielcode (öffentlich) und die Musterlösungen sowie das Lehrpaket (nur privat).

## Lizenz

CC BY 4.0 (siehe LICENSE), © 2026 Prof. Dr. Heiko Tapken.

## English version

The English materials live under `en/` (slides, study script, exercises, schedule, downloads; switch via the "English"/"Deutsch" button on the landing pages). They are generated from the German sources with `CONV_LANG=en` (dictionary translation in `tr/en.json`), see the generator scripts. Downloadable code keeps German identifiers and comments; the English model solutions (`en/loesungen/`) are, like the German ones, only part of the private repository.
