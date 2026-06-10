# TTGO + DHT22 + MQTT IoT Lab

A complete beginner-friendly IoT system: a **TTGO LoRa32** board (ESP32 inside)
reads temperature & humidity from a **DHT22** sensor, connects to **WiFi**, and
**publishes JSON over MQTT**. A **Python subscriber** on a PC receives the
messages and stores them in an **SQLite** database.

> **Hardware note:** The lab originally specified a plain ESP32. Our lecturer
> instructed: *"Use TTGO (same approach, but check the datasheet before flying
> them) and use WiFi for data transmission."* The TTGO LoRa32 contains an ESP32
> chip, so the approach is identical. **We use WiFi only — no LoRa.** We prototype
> in the **Wokwi** ESP32 simulator first, which maps 1:1 to the TTGO except for
> the DATA pin number (GPIO15 in sim, GPIO13 on the real board).

---

## Architecture

```
 ┌──────────┐   reads    ┌─────────────────┐  WiFi   ┌──────────────┐
 │  DHT22   │ ─────────▶ │  TTGO (ESP32)   │ ──────▶ │  MQTT Broker  │
 │ (sensor) │ temp+hum   │  MicroPython    │  JSON   │ broker.hivemq │
 └──────────┘            └─────────────────┘         └──────┬───────┘
                                                            │ delivers
                                                            ▼
                                              ┌──────────────────────┐
                                              │  PC Python subscriber │
                                              │   (paho-mqtt)         │
                                              └──────────┬───────────┘
                                                         │ INSERT
                                                         ▼
                                              ┌──────────────────────┐
                                              │   SQLite (readings.db)│
                                              └──────────────────────┘
```

---

## Repository layout

```
ttgo-dht22-mqtt-iot/
├── README.md                 <- you are here
├── .gitignore
├── board/                    <- code that runs ON the TTGO/ESP32 (MicroPython)
│   ├── main.py               <- main board program (uses config.py)
│   ├── main_with_oled.py     <- bonus: also shows readings on the TTGO OLED
│   ├── config.py             <- your settings (git-ignored; holds WiFi pass)
│   └── config_example.py     <- safe template to copy into config.py
├── pc/                       <- code that runs on your laptop (CPython)
│   ├── init_db.py            <- run once: creates readings.db
│   ├── subscriber.py         <- receives MQTT messages, saves to SQLite
│   ├── view_data.py          <- prints stored readings
│   └── requirements.txt      <- paho-mqtt
├── wokwi/                    <- the browser simulation
│   ├── diagram.json          <- the circuit (ESP32 + DHT22)
│   ├── diagram_oled.json     <- circuit variant with the OLED added
│   ├── main.py               <- self-contained code to paste into Wokwi
│   ├── main_oled.py          <- self-contained OLED version for Wokwi
│   └── wokwi.toml            <- (optional) for the Wokwi VS Code extension
└── docs/
    ├── WIRING.md             <- wiring diagrams + pin explanations
    ├── LAB_GUIDE.md          <- full step-by-step instructions
    ├── LAB_REPORT.md         <- ready-to-submit lab report (fill in blanks)
    ├── OLED_WALKTHROUGH.md   <- bonus: show readings on the TTGO screen
    └── screenshots/          <- put your report screenshots here
```

---

## Quick start (simulation)

```bash
# 1. PC side
cd pc
pip install -r requirements.txt
python init_db.py
python subscriber.py          # leave running

# 2. Wokwi: new ESP32 MicroPython project
#    - paste wokwi/diagram.json into the diagram.json tab
#    - paste wokwi/main.py     into the main.py tab
#    - press Play

# 3. Check stored data (new terminal, in pc/)
python view_data.py
```

Full instructions (simulation **and** real hardware) are in
[`docs/LAB_GUIDE.md`](docs/LAB_GUIDE.md). Wiring is in
[`docs/WIRING.md`](docs/WIRING.md).

> Remember to set the **same unique MQTT topic** in both `wokwi/main.py`
> (or `board/config.py`) and `pc/subscriber.py`.

---

## Wiring summary (3 wires)

| DHT22 | Wokwi ESP32 | Real TTGO LoRa32 |
|-------|-------------|------------------|
| VCC   | 3V3         | 3V3              |
| DATA  | GPIO15      | **GPIO13**       |
| GND   | GND         | GND              |

---

## Publishing to GitHub

`git` was not detected on the build machine. Install it from
[git-scm.com](https://git-scm.com/downloads), then:

```bash
cd ttgo-dht22-mqtt-iot
git init
git add .
git commit -m "TTGO DHT22 MQTT IoT lab: simulation + PC subscriber + SQLite"
git branch -M main
# create an empty repo on github.com, then:
git remote add origin https://github.com/<your-username>/ttgo-dht22-mqtt-iot.git
git push -u origin main
```

`board/config.py` and `pc/readings.db` are git-ignored so your WiFi password and
local data stay private.

---

## Team

- Group: **Lab Team 7** (edit me)
- Members: _add your names_
- Course / Date: _add details_
