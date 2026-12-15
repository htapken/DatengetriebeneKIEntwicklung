#!/usr/bin/env bash
# Startet alle vollständigen Programme aus code/ (Python, Java, C++), wie sie auf den Folien verlinkt sind.
# Arbeitsverzeichnis: temporär (die Programme schreiben Hilfsdateien), Daten per Symlink 'uebung'.
# Ohne laufende PostgreSQL-Instanz (PGHOST/PGDATABASE gesetzt) werden Datenbankbeispiele übersprungen,
# MongoDB und MQTT-Broker werden nie benötigt (mongo_abfragen.py nur Syntaxprüfung, mqtt_replay.py im Trockenlauf).
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W=$(mktemp -d); ln -s "$ROOT/uebung" "$W/uebung"; cd "$W"
fail=0
ok()  { echo "ok    $1"; }
bad() { echo "FEHLER $1"; tail -4 /tmp/prog_err.txt; fail=1; }
for f in "$ROOT"/code/python/*.py; do
  n=$(basename "$f")
  case "$n" in
    test_*) continue;;
    mongo_abfragen.py) python3 -m py_compile "$f" && ok "$n (nur Syntax)" || bad "$n"; continue;;
    abfrage_parametrisiert.py|massenimport.py) [ -n "${PGDATABASE:-}" ] || { echo "skip  $n (keine PostgreSQL-Instanz)"; continue; };;
    mqtt_replay.py) args="--trockenlauf --anzahl 20 --schnell 1000";;
    modell_als_c_array.py) args="modell_int8.tflite modell_daten.cc";;
    latenz_onnx.py) [ -f modell.onnx ] || python3 -I "$ROOT/code/python/onnx_export.py" >/dev/null 2>&1;;
  esac
  PYTHONPATH="$ROOT/code/python" python3 "$f" ${args:-} >/dev/null 2>/tmp/prog_err.txt && ok "$n" || bad "$n"; args=""
done
python3 -m pytest -q "$ROOT/code/python/tutorial_pytest.py" >/tmp/prog_err.txt 2>&1 && ok "tutorial_pytest.py (pytest)" || bad "tutorial_pytest.py"
if command -v g++ >/dev/null; then
  for f in "$ROOT"/code/cpp/*.cpp; do
    n=$(basename "$f" .cpp)
    if [ "$n" = pg_zeitreihe ]; then
      if [ -f /usr/include/postgresql/libpq-fe.h ] || [ -f /usr/include/libpq-fe.h ]; then
        g++ -std=c++17 -O2 -Wall -I/usr/include/postgresql "$f" -o "$n" -lpq 2>/tmp/prog_err.txt && ok "$n.cpp (nur Übersetzen)" || bad "$n.cpp"
      else echo "skip  $n.cpp (libpq-dev fehlt)"; fi; continue
    fi
    if g++ -std=c++17 -O2 -Wall "$f" -o "$n" 2>/tmp/prog_err.txt && ./"$n" >/dev/null 2>>/tmp/prog_err.txt; then ok "$n.cpp"; else bad "$n.cpp"; fi
  done
else echo "g++ nicht installiert: C++-Beispiele übersprungen"; fi
rm -rf "$W"; exit $fail
