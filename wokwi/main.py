# wokwi/main.py  --  SELF-CONTAINED version to paste into Wokwi's main.py tab.
# =============================================================================
# This is the SAME logic as board/main.py, but with all settings inside this
# one file so you can copy-paste it straight into Wokwi without extra files.
#
# HOW TO USE IN WOKWI:
#   1. wokwi.com -> New Project -> ESP32 -> MicroPython template
#   2. Open the "diagram.json" tab and paste the contents of wokwi/diagram.json
#   3. Open the "main.py" tab and paste THIS file
#   4. Press the green Play button
# =============================================================================

from machine import Pin
import dht
import network
import time
import json
from umqtt.simple import MQTTClient

# ---------- SETTINGS ----------
WIFI_SSID = "Wokwi-GUEST"    # Wokwi's built-in test WiFi
WIFI_PASS = ""               # no password in Wokwi

MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT   = 1883
MQTT_TOPIC  = b"university/group1/dht22"
#todo : we might need to change the team here?
CLIENT_ID   = b"ttgo-dht22-team7-wokwi"      # CHANGE to something unique

DHT_PIN = 15                 # GPIO15 in the simulation
PUBLISH_INTERVAL = 5         # seconds between readings

# ---------- OBJECTS ----------
sensor = dht.DHT22(Pin(DHT_PIN))


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to WiFi...")
        wlan.connect(WIFI_SSID, WIFI_PASS)
        while not wlan.isconnected():
            time.sleep(0.5)
    print("WiFi connected. IP:", wlan.ifconfig()[0])


def connect_mqtt():
    client = MQTTClient(CLIENT_ID, MQTT_BROKER, port=MQTT_PORT)
    client.connect()
    print("Connected to MQTT broker:", MQTT_BROKER)
    return client


connect_wifi()
client = connect_mqtt()

while True:
    try:
        sensor.measure()
        temperature = sensor.temperature()
        humidity = sensor.humidity()

        payload = json.dumps({
            "temperature": temperature,
            "humidity": humidity
        })
        client.publish(MQTT_TOPIC, payload)
        print("Published:", payload)

    except OSError as e:
        print("Error:", e)

    time.sleep(PUBLISH_INTERVAL)
