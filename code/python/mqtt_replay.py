"""Messdaten über MQTT abspielen (Replay, Termin 5). Ohne Broker: --trockenlauf gibt die Nachrichten nur aus.
Mit Broker: pip install paho-mqtt pandas, Broker starten (zum Beispiel mosquitto), dann
    python code/python/mqtt_replay.py --broker localhost --schnell 50
Aufruf (Projektwurzel): python code/python/mqtt_replay.py --trockenlauf"""
import argparse, json, time
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--broker", default="localhost")
ap.add_argument("--trockenlauf", action="store_true", help="keine Verbindung, Nachrichten nur ausgeben")
ap.add_argument("--schnell", type=float, default=1.0, help="Beschleunigungsfaktor gegenüber Echtzeit")
ap.add_argument("--anzahl", type=int, default=20, help="Anzahl der Nachrichten")
a = ap.parse_args()

fs = 1000.0
roh = pd.read_csv("uebung/daten/antrieb_messung.csv").head(a.anzahl)
df = pd.DataFrame({"t": pd.Timestamp("2026-03-04 09:00:00") + pd.to_timedelta(roh["zeit_s"], unit="s"), "wert": roh["vib_g"]})

if a.trockenlauf:
    class Ersatz:                                        # gibt aus, was der Broker erhielte
        def publish(self, thema, nutzlast): print(thema, nutzlast)
    c = Ersatz()
else:
    import paho.mqtt.client as mqtt
    # >>> snippet
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)   # paho-mqtt 2.x: Callback-Version ist Pflicht
    c.connect("localhost", 1883)
    # <<< snippet
    c.connect(a.broker, 1883)                            # die Folie zeigt localhost; hier per Argument änderbar
    c.loop_start()

# >>> snippet2
for row in df.itertuples():
    c.publish("antrieb/1/vibration_x",
              json.dumps({"t": row.t.isoformat(), "v": row.wert}))
    time.sleep(1 / fs / a.schnell)       # Echtzeit nachbilden (oder beschleunigen)
# <<< snippet2
