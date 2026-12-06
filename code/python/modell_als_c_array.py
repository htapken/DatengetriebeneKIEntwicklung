"""Modelldatei in ein C-Array umwandeln (plattformunabhängige Fassung von `xxd -i`, Termin 10).
Aufruf: python code/python/modell_als_c_array.py [modell_int8.tflite] [modell_daten.cc]
Unter Linux und macOS erledigt dasselbe:  xxd -i modell_int8.tflite > modell_daten.cc"""
import re, sys
from pathlib import Path

quelle = Path(sys.argv[1] if len(sys.argv) > 1 else "modell_int8.tflite")
ziel = Path(sys.argv[2] if len(sys.argv) > 2 else "modell_daten.cc")
if not quelle.exists():                                  # Demo ohne Modell: kleine Platzhalterdatei
    quelle.write_bytes(bytes(range(40)))
daten = quelle.read_bytes()
name = re.sub(r"\W", "_", quelle.name)
zeilen = [", ".join(f"0x{b:02x}" for b in daten[i:i + 12]) for i in range(0, len(daten), 12)]
ziel.write_text(f"unsigned char {name}[] = {{\n  " + ",\n  ".join(zeilen) + f"\n}};\nunsigned int {name}_len = {len(daten)};\n")
print(f"{ziel}: {len(daten)} Byte als Array {name}[]")
