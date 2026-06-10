# main.py  --  runs ON the TTGO / ESP32 board (MicroPython)
# =============================================================================
# WHAT THIS PROGRAM DOES (the whole board side of the project):
#   1. Reads temperature + humidity from a DHT22 sensor
#   2. Connects the board to WiFi
#   3. Connects to an MQTT broker (a message "post office")
#   4. Publishes the readings as a JSON message every few seconds
#
# A PC program (pc/subscriber.py) subscribes to the same topic and stores
# every message into an SQLite database.
#
# When a file is named exactly "main.py" on the board, MicroPython runs it
# automatically every time the board powers on. That makes the device standalone.
# =============================================================================

from machine import Pin              # 'machine' = control physical pins of the chip
import dht                           # built-in driver that talks to DHT11/DHT22 sensors
import network                       # WiFi support
import time                          # delays (sleep) and timing
import json                          # turn Python data into JSON text
from umqtt.simple import MQTTClient  # tiny MQTT client for MicroPython

import config                        # all our settings (WiFi, broker, pins...)

# -----------------------------------------------------------------------------
# Create the sensor object, bound to the GPIO pin the DATA wire is on.
# -----------------------------------------------------------------------------
sensor = dht.DHT22(Pin(config.DHT_PIN))


# -----------------------------------------------------------------------------
# connect_wifi(): join the WiFi network and wait until we actually have a link.
# -----------------------------------------------------------------------------
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)   # STA_IF = "station" = act as a client joining a router
    wlan.active(True)                     # power the WiFi radio on
    if not wlan.isconnected():            # skip if somehow already connected
        print("Connecting to WiFi:", config.WIFI_SSID)
        wlan.connect(config.WIFI_SSID, config.WIFI_PASS)
        # Block here until the board reports it is connected.
        while not wlan.isconnected():
            time.sleep(0.5)
    # ifconfig() returns (ip, subnet, gateway, dns). [0] is our IP address.
    print("WiFi connected. IP address:", wlan.ifconfig()[0])
    return wlan


# -----------------------------------------------------------------------------
# connect_mqtt(): open a connection to the MQTT broker.
# -----------------------------------------------------------------------------
def connect_mqtt():
    client = MQTTClient(
        config.CLIENT_ID,     # our unique name on the broker
        config.MQTT_BROKER,   # the broker address
        port=config.MQTT_PORT
    )
    client.connect()          # actually open the network connection
    print("Connected to MQTT broker:", config.MQTT_BROKER)
    return client


# -----------------------------------------------------------------------------
# read_sensor(): take one measurement, return (temperature_C, humidity_%).
# -----------------------------------------------------------------------------
def read_sensor():
    sensor.measure()                  # trigger a fresh reading (must call first)
    temperature = sensor.temperature()  # degrees Celsius (float)
    humidity = sensor.humidity()        # relative humidity % (float)
    return temperature, humidity


# -----------------------------------------------------------------------------
# main(): wire everything together and loop forever.
# -----------------------------------------------------------------------------
def main():
    connect_wifi()                 # step 1: get online
    client = connect_mqtt()        # step 2: connect to broker

    print("Starting publish loop. Topic:", config.MQTT_TOPIC)
    while True:                    # step 3: read + publish forever
        try:
            temperature, humidity = read_sensor()

            # Build a Python dictionary, then convert it to a JSON string.
            # Example result: {"temperature": 24.5, "humidity": 60.0}
            payload = json.dumps({
                "temperature": temperature,
                "humidity": humidity
            })

            # Send the JSON text to the broker on our topic.
            client.publish(config.MQTT_TOPIC, payload)
            print("Published:", payload)

        except OSError as e:
            # OSError covers sensor read failures AND network errors.
            # We print it and try to reconnect MQTT on the next loop if needed.
            print("Error during read/publish:", e)
            try:
                client = connect_mqtt()   # attempt to recover the connection
            except OSError as e2:
                print("Reconnect failed:", e2)

        time.sleep(config.PUBLISH_INTERVAL)


# Run main() only when this file is executed (standard Python guard).
if __name__ == "__main__":
    main()
