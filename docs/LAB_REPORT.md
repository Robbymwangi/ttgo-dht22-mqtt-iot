# Lab Report — IoT Environmental Monitoring with TTGO, DHT22, MQTT & SQLite

> This is a ready-to-submit report. Fill in the blanks marked `____`, drop your
> screenshots into `docs/screenshots/`, and export to PDF/Word if your course
> requires it. Sections map directly to the code in this repository.

---

## Cover Page

| Field | Value |
|-------|-------|
| Project title | IoT Environmental Monitoring System (TTGO + DHT22 + MQTT + SQLite) |
| Course | `____` |
| Lab / Assignment no. | `____` |
| Group | Lab Team 7 |
| Team members | `____`, `____`, `____` |
| Lecturer | `____` |
| Date | `____` |
| Repository | `https://github.com/____/ttgo-dht22-mqtt-iot` |

---

## 1. Abstract

This project implements a complete Internet of Things (IoT) pipeline that
measures **temperature** and **humidity** using a **DHT22** sensor connected to a
**TTGO LoRa32** board (which is built around an **ESP32** microcontroller). The
board runs **MicroPython**, connects to **WiFi**, and **publishes** the readings
as **JSON** messages over the **MQTT** protocol to a public broker
(`broker.hivemq.com`). A **Python subscriber** running on a PC receives these
messages and stores each reading, with a timestamp, into an **SQLite** database.
The system was first prototyped in the **Wokwi** browser simulator and then
deployed to physical TTGO hardware. `____ (add one sentence on your results)`.

---

## 2. Objectives

The system was required to:

1. Use **MicroPython** as the firmware language.
2. Use a **TTGO** board as the target hardware.
3. Read **temperature** and **humidity** from a **DHT22** sensor.
4. Connect to a network over **WiFi**.
5. **Publish** the data through **MQTT**.
6. Send the data as **JSON** payloads.
7. **Receive** the messages on a **PC subscriber**.
8. **Store** readings into an **SQLite** database.
9. Produce **screenshots** and **documentation**.
10. Publish the **source code to GitHub**.

---

## 3. Background / Hardware Note (TTGO substitution)

The lab brief originally specified a generic **ESP32**. Our lecturer instructed:

> *"Use TTGO (same approach, but check the datasheet before flying them) and use
> WiFi for data transmission."*

We therefore treated the **TTGO LoRa32** as the target board. Two facts make this
a clean substitution:

- The TTGO LoRa32 is **built around an ESP32 chip**, so the processor, WiFi radio,
  and MicroPython behaviour are identical to a plain ESP32.
- We use **WiFi only**; the on-board **LoRa** radio is **not** used, in line with
  the lecturer's instruction.

The main practical difference is the **pin map**: on the TTGO, GPIO 21/22 drive
the on-board OLED and several pins (5, 18, 19, 23, 26, 27, 14) are wired to the
LoRa radio. We therefore connected the DHT22 DATA line to **GPIO13**, a free pin,
after consulting the board layout — directly addressing the lecturer's
"check the datasheet before flying" warning. We also confirmed the board's USB
connector (`____ USB-C / micro-USB`) and brought the matching data cable.

---

## 4. System Architecture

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
                                              │  SQLite (readings.db) │
                                              └──────────────────────┘
```

**Data flow (one reading's journey):**
1. The DHT22 measures temperature and humidity.
2. The TTGO (MicroPython) reads both values from the sensor's DATA pin.
3. The values are packed into a JSON string, e.g. `{"temperature": 24.5, "humidity": 60.0}`.
4. The board connects to WiFi and publishes the JSON to the topic
   `university/labteam7/dht22` via the MQTT broker.
5. The broker forwards the message to all subscribers of that topic.
6. The PC subscriber receives the JSON, parses it, and inserts a timestamped row
   into the SQLite database.

---

## 5. Components & Tools

| Component | Role | Notes |
|-----------|------|-------|
| TTGO LoRa32 (ESP32) | Microcontroller / "brain" | WiFi used; LoRa unused |
| DHT22 | Temperature + humidity sensor | 3 connections only |
| MicroPython | Firmware language on the board | `umqtt.simple`, `dht`, `network` |
| WiFi | Data transport | ESP32 is 2.4 GHz only |
| MQTT | Messaging protocol | publish/subscribe |
| HiveMQ broker | Message router | `broker.hivemq.com:1883` (public) |
| JSON | Payload format | `json.dumps` / `json.loads` |
| paho-mqtt | PC MQTT client library | `pip install paho-mqtt==1.6.1` |
| SQLite | Database | single file `readings.db` |
| Wokwi | ESP32 simulator | used for prototyping |
| Thonny | IDE for flashing/uploading | MicroPython (ESP32) |

---

## 6. Methodology

### 6.1 Wiring

Three wires connect the DHT22 to the board:

| DHT22 pin | Wokwi ESP32 | Real TTGO | Purpose |
|-----------|-------------|-----------|---------|
| VCC (+)   | 3V3         | 3V3       | Power (3.3 V) |
| DATA      | GPIO15      | **GPIO13**| Digital signal |
| GND (−)   | GND         | GND       | 0 V reference |

*(Full diagrams and pin justification: `docs/WIRING.md`.)*

### 6.2 Board firmware (MicroPython)

The board program (`board/main.py`) performs: WiFi connection → MQTT connection →
a loop that reads the sensor, builds a JSON payload, and publishes it every
5 seconds. Settings (WiFi, broker, topic, pin) are isolated in `board/config.py`.

Key excerpt — building and publishing the payload:

```python
payload = json.dumps({
    "temperature": temperature,
    "humidity": humidity
})
client.publish(config.MQTT_TOPIC, payload)
```

### 6.3 PC subscriber + database

`pc/init_db.py` creates an SQLite table `readings(id, temperature, humidity,
timestamp)`. `pc/subscriber.py` subscribes to the MQTT topic and, on each message,
parses the JSON and inserts a timestamped row:

```python
cursor.execute(
    "INSERT INTO readings (temperature, humidity, timestamp) VALUES (?, ?, ?)",
    (temperature, humidity, timestamp),
)
```

### 6.4 Prototyping in Wokwi, then hardware

We first validated the full pipeline in the Wokwi ESP32 simulator (using the
built-in `Wokwi-GUEST` WiFi), then migrated to the physical TTGO by changing only
the WiFi credentials and the DATA pin (GPIO15 → GPIO13). Full procedure in
`docs/LAB_GUIDE.md`.

---

## 7. Results

> Insert your screenshots from `docs/screenshots/` and describe each.

**7.1 Simulation publishing**
`![Wokwi console](screenshots/02-wokwi-console.png)`
The Wokwi console showed `WiFi connected` followed by repeated `Published: {...}`
lines. `____ (describe values)`.

**7.2 Subscriber receiving & storing**
`![Subscriber](screenshots/03-subscriber.png)`
The PC subscriber printed `Received: {...}` and `-> saved to database` for each
message.

**7.3 Stored data**
`![Database](screenshots/04-view-data.png)`
`python view_data.py` listed `____` stored readings with timestamps.

**7.4 Real hardware**
`![TTGO wiring](screenshots/06-ttgo-wiring.png)`
`![Thonny shell](screenshots/07-thonny-shell.png)`
On the physical TTGO, breathing on the sensor caused humidity to rise from `____`%
to `____`%, confirming live readings end-to-end.

Example stored rows:

```
  id      temp       hum   timestamp
   3      24.6      61.0   2026-06-08 17:05:22
   2      24.5      60.0   2026-06-08 17:05:17
   1      24.0      40.0   2026-06-08 17:05:12
```

---

## 8. Testing & Debugging

Issues encountered and how they were resolved (Problem / Cause / Fix):

| Problem | Cause | Fix | Verified by |
|---------|-------|-----|-------------|
| `____` | `____` | `____` | `____` |
| Subscriber received nothing | Topic mismatch | Made `MQTT_TOPIC` identical on board and PC | Messages appeared |
| `OSError` on sensor read | Missing GND / wrong pin | Re-seated GND, set `DHT_PIN` to match wiring | Readings printed |
| Board not detected | Missing USB driver | Installed CP2102/CH340 driver | Port appeared |

*(See the full troubleshooting table in `docs/LAB_GUIDE.md`.)*

---

## 9. Simulation vs Physical Hardware

| Aspect | Wokwi (simulation) | Real TTGO LoRa32 |
|--------|--------------------|------------------|
| Board | ESP32 DevKit | TTGO LoRa32 (ESP32 inside) |
| WiFi | `Wokwi-GUEST`, no password | Real 2.4 GHz network |
| DATA pin | GPIO15 | GPIO13 |
| Firmware | built-in | flashed with esptool |
| `umqtt.simple` | pre-installed | installed via Thonny |
| OLED display | not present | present (bonus, GPIO21/22) |
| Everything else | identical | identical |

The simulator faithfully reproduced the WiFi/MQTT/JSON logic, which is why the
migration to hardware required only two small changes.

**Simulation limitations:** Wokwi has no TTGO LoRa board model and cannot simulate
LoRa radio. Because the project uses WiFi only and the TTGO's processor is an
ESP32, the plain ESP32 simulation maps directly onto the real board.

---

## 10. Conclusion

We successfully built and demonstrated a full IoT pipeline from a physical sensor
to a stored, queryable database, satisfying all lab objectives. We learned how
microcontrollers read sensors, how WiFi and the MQTT publish/subscribe model move
data, how JSON structures a payload, and how a subscriber persists data in SQLite.
The TTGO-for-ESP32 substitution was handled by consulting the pin map and using
WiFi only, exactly as instructed.

**Future work:** display readings on the on-board OLED (implemented in
`board/main_with_oled.py`), secure the connection with TLS (MQTT port 8883),
plot the stored data, and add alerting thresholds.

---

## 11. Appendix

- **Source code:** `board/main.py`, `board/main_with_oled.py`, `board/config.py`,
  `pc/init_db.py`, `pc/subscriber.py`, `pc/view_data.py`, `wokwi/main.py`,
  `wokwi/diagram.json`.
- **Documentation:** `docs/WIRING.md`, `docs/LAB_GUIDE.md`, `docs/OLED_WALKTHROUGH.md`.
- **Repository:** `https://github.com/____/ttgo-dht22-mqtt-iot`
- **MQTT topic used:** `university/labteam7/dht22`
- **Broker:** `broker.hivemq.com:1883`
