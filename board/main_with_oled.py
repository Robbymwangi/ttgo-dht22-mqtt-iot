# main_with_oled.py  --  BONUS version for the REAL TTGO LoRa32 board
# =============================================================================
# Same as main.py, but ALSO prints the readings on the TTGO's built-in
# 128x64 OLED screen (the SSD1306 chip).
#
# IMPORTANT:
#   * The OLED is wired INTERNALLY to I2C pins SDA=GPIO21, SCL=GPIO22.
#     That is exactly why we must NOT use pin 21/22 for the DHT22 sensor.
#   * Wokwi's plain ESP32 board has no OLED, so use this file on REAL hardware.
#     (You can add an SSD1306 part in Wokwi if you want to test it there.)
#   * Needs the "ssd1306" driver on the board:
#     Thonny -> Tools -> Manage packages -> search "ssd1306" -> Install.
# =============================================================================

from machine import Pin, I2C         # I2C = the 2-wire bus the OLED talks on
import dht
import network
import time
import json
from umqtt.simple import MQTTClient
import ssd1306                       # OLED display driver

import config

# ---- Sensor ----
sensor = dht.DHT22(Pin(config.DHT_PIN))

# ---- OLED setup ----
# I2C(channel, scl=Pin(22), sda=Pin(21)) is the standard TTGO LoRa32 wiring.
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)   # 128 wide, 64 tall pixels


def show_on_oled(line1, line2="", line3=""):
    """Clear the screen and draw up to three lines of text."""
    oled.fill(0)                 # 0 = black: clears the whole screen
    oled.text(line1, 0, 0)       # text(string, x, y) ; y=0 is the top row
    oled.text(line2, 0, 20)
    oled.text(line3, 0, 40)
    oled.show()                  # push the buffer to the actual display


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        show_on_oled("WiFi...", config.WIFI_SSID)
        wlan.connect(config.WIFI_SSID, config.WIFI_PASS)
        while not wlan.isconnected():
            time.sleep(0.5)
    ip = wlan.ifconfig()[0]
    print("WiFi connected. IP:", ip)
    show_on_oled("WiFi OK", ip)
    return wlan


def connect_mqtt():
    client = MQTTClient(config.CLIENT_ID, config.MQTT_BROKER, port=config.MQTT_PORT)
    client.connect()
    print("MQTT connected:", config.MQTT_BROKER)
    return client


def main():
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
            client.publish(config.MQTT_TOPIC, payload)
            print("Published:", payload)

            # Show the live values on the little screen.
            show_on_oled(
                "DHT22 readings",
                "Temp: {} C".format(temperature),
                "Hum:  {} %".format(humidity)
            )

        except OSError as e:
            print("Error:", e)
            show_on_oled("ERROR", str(e))

        time.sleep(config.PUBLISH_INTERVAL)


if __name__ == "__main__":
    main()
