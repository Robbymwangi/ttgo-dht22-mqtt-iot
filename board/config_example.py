# config_example.py
# -----------------------------------------------------------------------------
# This is a SAFE TEMPLATE that you CAN commit to GitHub.
# Copy this file to "config.py" and fill in your real values.
#   (config.py is git-ignored so your real WiFi password never leaks.)
# -----------------------------------------------------------------------------

# ---------- WiFi ----------
WIFI_SSID = "YOUR_WIFI_NAME"   # e.g. your 2.4 GHz router or phone hotspot
WIFI_PASS = "YOUR_WIFI_PASS"

# ---------- MQTT ----------
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT   = 1883
MQTT_TOPIC  = b"university/labteamX/dht22"   # change X to your group number
CLIENT_ID   = b"ttgo-dht22-teamX"            # must be unique

# ---------- Sensor ----------
DHT_PIN = 15            # 15 in Wokwi, 13 on real TTGO LoRa32
PUBLISH_INTERVAL = 5    # seconds between readings
