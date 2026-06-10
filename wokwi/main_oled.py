# wokwi/main_oled.py  --  SELF-CONTAINED OLED version for Wokwi.
# =============================================================================
# Paste this into Wokwi's main.py tab, and paste wokwi/diagram_oled.json into
# the diagram.json tab. This wires a DHT22 (data on GPIO15) AND an SSD1306 OLED
# (SDA=21, SCL=22) and shows the readings on the simulated screen.
# =============================================================================

from machine import Pin, I2C
import dht
import network
import time
import json
import ssd1306
from umqtt.simple import MQTTClient

# ---------- SETTINGS ----------
WIFI_SSID = "Wokwi-GUEST"
WIFI_PASS = ""

MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT   = 1883
MQTT_TOPIC  = b"university/labteam7/dht22"   # CHANGE to your unique topic
CLIENT_ID   = b"ttgo-dht22-team7-oled"       # CHANGE to something unique

DHT_PIN = 15
PUBLISH_INTERVAL = 5

# ---------- OBJECTS ----------
sensor = dht.DHT22(Pin(DHT_PIN))
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)


def show_on_oled(line1, line2="", line3=""):
    oled.fill(0)
    oled.text(line1, 0, 0)
    oled.text(line2, 0, 20)
    oled.text(line3, 0, 40)
    oled.show()


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        show_on_oled("WiFi...", WIFI_SSID)
        wlan.connect(WIFI_SSID, WIFI_PASS)
        while not wlan.isconnected():
            time.sleep(0.5)
    ip = wlan.ifconfig()[0]
    print("WiFi connected. IP:", ip)
    show_on_oled("WiFi OK", ip)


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

        show_on_oled(
            "DHT22 readings",
            "Temp: {} C".format(temperature),
            "Hum:  {} %".format(humidity)
        )
    except OSError as e:
        print("Error:", e)
        show_on_oled("ERROR", str(e))

    time.sleep(PUBLISH_INTERVAL)
