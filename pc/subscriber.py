"""
subscriber.py  --  runs on your PC.

WHAT IT DOES:
  1. Connects to the SAME MQTT broker + topic as the board.
  2. Receives every JSON message the board publishes.
  3. Parses the JSON and stores the reading into the SQLite database.

BEFORE RUNNING:
  * pip install paho-mqtt        (one time)
  * python init_db.py            (one time, creates readings.db)

Run it with:   python subscriber.py
Stop it with:  Ctrl + C
"""

import json
import sqlite3
from datetime import datetime

import paho.mqtt.client as mqtt   # the standard Python MQTT library

# ---- These MUST match board/config.py exactly ----
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT   = 1883
MQTT_TOPIC  = "university/group1/dht22"
DB_FILE = "readings.db"


def save_reading(temperature, humidity):
    """Insert one reading (with a timestamp) into the database."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # The ? marks are placeholders. The values tuple fills them in order.
    # This is the SAFE way to insert data (prevents SQL-injection bugs).
    cursor.execute(
        "INSERT INTO readings (temperature, humidity, timestamp) VALUES (?, ?, ?)",
        (temperature, humidity, timestamp),
    )
    conn.commit()
    conn.close()
    print("   -> saved to database at {}".format(timestamp))


# Called automatically by paho when we connect to the broker.
def on_connect(client, userdata, flags, rc):
    # rc (return code) == 0 means success.
    if rc == 0:
        print("Connected to broker (code 0). Subscribing to:", MQTT_TOPIC)
        client.subscribe(MQTT_TOPIC)
    else:
        print("Connection failed, return code:", rc)


# Called automatically by paho every time a message arrives.
def on_message(client, userdata, msg):
    payload = msg.payload.decode()   # message arrives as bytes -> make it a string
    print("Received:", payload)
    try:
        data = json.loads(payload)            # JSON text -> Python dict
        temperature = data["temperature"]
        humidity = data["humidity"]
        save_reading(temperature, humidity)
    except (ValueError, KeyError) as e:
        # ValueError = not valid JSON ; KeyError = a field is missing.
        print("   !! could not parse message:", e)


def main():
    client = mqtt.Client()            # create the MQTT client
    client.on_connect = on_connect    # register our event handlers
    client.on_message = on_message

    print("Connecting to {}:{} ...".format(MQTT_BROKER, MQTT_PORT))
    client.connect(MQTT_BROKER, MQTT_PORT, 60)   # 60 = keepalive seconds

    # loop_forever() blocks here, handling network traffic and calling our
    # callbacks, until you press Ctrl+C.
    client.loop_forever()


if __name__ == "__main__":
    main()
