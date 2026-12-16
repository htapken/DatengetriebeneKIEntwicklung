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
| `assets/` | `nav.js` (Navigationsleiste), `tutor.js` (KI-Tutor), `tools.css`, `loader.html`, `tutor/` (Suchindex, Konfiguration) |
| `tools/` | PDF-Erzeugung, Tests, Export, `build_tutor_index.py`, `tutor-proxy/` |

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

## Navigationsleiste und KI-Tutor

`assets/loader.html` wird über `_quarto.yml` (`include-after-body`) in jede Seite und jede Folie eingebunden und lädt `nav.js`.

- **Navigation**: auf HTML-Seiten eine feste Leiste (Start, Vorlesung, Lernskript, Praktikum, Lernpfade, Tutorials, Ablaufplan, Downloads, DE/EN, KI-Tutor; mobil als Burger-Menü). In Folien erscheinen oben rechts die Schaltflächen ☰ (Menü mit allen Links) und 🎓. In `?print-pdf` wird nichts eingeblendet.
- **KI-Tutor** (🎓, Tastenkürzel Alt+T): kennt Lernskript, Folien, Lernpfade, Praktikum und Tutorials (nie die Musterlösungen). Der Volltext des aktuellen Termins geht als Kontext mit, alle anderen Termine werden per Volltextsuche (BM25) im Browser durchsucht. Auf Folien kann er die aktuelle Folie oder eine Markierung erklären.
- **KI-Antworten** brauchen Zugang zur Anthropic-API: entweder trägt jede Person unter ⚙ ihren eigenen Schlüssel ein (bleibt im Browser, `localStorage`), oder `assets/tutor/config.json` enthält eine `proxyUrl` (Beispiel: `tools/tutor-proxy/worker.js`, Cloudflare Worker, Schlüssel als Secret, Herkunfts- und Modellliste, Token-Limit). Ohne beides läuft nur die Suche.
- **Index neu erzeugen** nach jeder inhaltlichen Änderung: `quarto render`, dann `python tools/build_tutor_index.py --site _site` (prüft die Ankerziele gegen die gerenderten Seiten und kopiert die Indexdateien), danach `assets/tutor/*.json` committen.
- Datenschutz: Fragen und Auszüge aus dem Material gehen an Anthropic; das den Studierenden mitteilen.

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
