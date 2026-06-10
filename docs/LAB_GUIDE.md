# Step-by-Step Lab Guide

Follow this guide top to bottom. **Part 1** does the whole project in the
**Wokwi simulator** (no hardware). **Part 2** moves it to the **real TTGO board**.

Everything here matches the code in this repository.

---

## What you need

**For Part 1 (simulation):**
- A laptop with internet and a web browser
- Python installed on the laptop ([python.org](https://www.python.org/downloads/) — tick "Add to PATH" on Windows)
- A free [wokwi.com](https://wokwi.com) account (optional but handy to save work)

**For Part 2 (real hardware), bring to the lab:**
- The **TTGO LoRa32** board
- A **DHT22** sensor (module version is easiest)
- **3 jumper wires** (female–female if using a sensor module)
- The correct **USB data cable** for the board: most TTGO LoRa32 use **USB-C**;
  older ones use **micro-USB**. Look at the port. The laptop end is USB-A or USB-C.
  (It is **not** a printer-style USB-B.) Make sure it is a *data* cable.

---

# PART 1 — Build it in Wokwi (simulation)

### Step 1 — Prepare the PC side first
1. Open a terminal (PowerShell on Windows, Terminal on Mac/Linux).
2. Go into the `pc` folder of this project:
   ```bash
   cd pc
   ```
3. Install the MQTT library:
   ```bash
   pip install -r requirements.txt
   ```
4. Create the database (run once):
   ```bash
   python init_db.py
   ```
   You should see: `OK: database 'readings.db' is ready with table 'readings'.`

### Step 2 — Pick your unique MQTT topic
The broker is public, so choose a topic nobody else is using.
- In `pc/subscriber.py`, the line `MQTT_TOPIC = "university/labteam7/dht22"`
- In `wokwi/main.py`, the line `MQTT_TOPIC = b"university/labteam7/dht22"`

**These two MUST be identical** (ignore the `b` — that just means "bytes").
Change `labteam7` to your group, e.g. `university/labteam12/dht22`, in **both** files.

### Step 3 — Create the Wokwi project
1. Go to [wokwi.com](https://wokwi.com) → **New Project**.
2. Choose **ESP32**, then the **MicroPython** template (NOT Arduino/C++).
3. You now have a `main.py` tab and a `diagram.json` tab.

### Step 4 — Build the circuit
1. Click the **`diagram.json`** tab.
2. Delete what's there and paste the contents of this repo's `wokwi/diagram.json`.
3. Go back to the canvas — you should see an **ESP32** with a **DHT22** wired by
   3 coloured wires (red=3V3, black=GND, green=GPIO15).
   *(Wiring details and the diagram are in `docs/WIRING.md`.)*

### Step 5 — Add the code
1. Click the **`main.py`** tab.
2. Delete what's there and paste the contents of this repo's `wokwi/main.py`.
3. Make sure the topic matches what you chose in Step 2.

### Step 6 — Run the subscriber on your PC
In your terminal (still in the `pc` folder):
```bash
python subscriber.py
```
Wait until you see:
```
Connecting to broker.hivemq.com:1883 ...
Connected to broker (code 0). Subscribing to: university/labteam7/dht22
```
Leave this window running.

### Step 7 — Run the simulation
1. In Wokwi, press the green **Play** ▶ button.
2. Watch the Wokwi console (bottom). After a few seconds you should see:
   ```
   Connecting to WiFi...
   WiFi connected. IP: 10.13.37.2
   Connected to MQTT broker: broker.hivemq.com
   Published: {"temperature": 24.0, "humidity": 40.0}
   ```
3. Switch to your PC terminal — the subscriber should print:
   ```
   Received: {"temperature": 24.0, "humidity": 40.0}
      -> saved to database at 2026-06-08 17:05:12
   ```

### Step 8 — Change the values (prove it's live)
1. In Wokwi, click the **DHT22** part.
2. Drag the **temperature** and **humidity** sliders.
3. Watch the new numbers flow all the way to the subscriber and into the database.

### Step 9 — Check the database
Open a **second** terminal in the `pc` folder (leave the subscriber running):
```bash
python view_data.py
```
You'll see a table of your stored readings with timestamps. 🎉

### Step 10 — (Optional) See it on a web MQTT client
Open the [HiveMQ web client](http://www.hivemq.com/demos/websocket-client/),
connect to `broker.hivemq.com`, subscribe to your topic, and watch the JSON
arrive. This is a great extra screenshot.

> ✅ **Part 1 complete:** simulated board → WiFi → MQTT → PC subscriber → SQLite.
> Take screenshots now (see the checklist at the end).

---

# PART 2 — Move it to the real TTGO board (in the lab)

> Do Part 1 first. The code is ~95% the same; only WiFi credentials and the
> DATA pin change.

### Step 1 — Inspect the board and connect the cable
1. Look at the USB port on the TTGO and grab the matching cable.
2. Plug the TTGO into your laptop. A small LED on the board should light up.

### Step 2 — Install the USB driver (if the board isn't detected)
TTGO boards use a USB-serial chip (CP2102 or CH340).
- **Windows:** open *Device Manager* → *Ports (COM & LPT)*. If you see something
  like `Silicon Labs CP210x (COM5)`, you're good. If there's a yellow warning,
  install the **CP2102** or **CH340** driver, then replug.
- **Mac/Linux:** run `ls /dev/tty.*` (Mac) or `ls /dev/ttyUSB*` (Linux) before
  and after plugging in; the new entry is your board.

**Write down the port name** (e.g. `COM5` or `/dev/ttyUSB0`) — you'll need it.

### Step 3 — Flash MicroPython firmware onto the board (once per board)
A new TTGO has no MicroPython on it. Install it:
1. Install the flash tool:
   ```bash
   pip install esptool
   ```
2. Download the ESP32 firmware `.bin` from
   [micropython.org/download/esp32](https://micropython.org/download/esp32/)
   (pick the latest stable "Generic ESP32" build).
3. Erase the board, then write the firmware (replace `COM5` and the filename):
   ```bash
   esptool.py --port COM5 erase_flash
   esptool.py --port COM5 --baud 460800 write_flash -z 0x1000 ESP32_GENERIC-xxxx.bin
   ```
   *Tip:* if flashing fails, hold the **BOOT** button on the board while it starts,
   or lower the baud to `115200`.

### Step 4 — Install Thonny (beginner IDE for the board)
1. Download and install **Thonny** from [thonny.org](https://thonny.org).
2. Open Thonny → **Tools → Options → Interpreter**.
3. Set interpreter to **MicroPython (ESP32)** and select your **port** (COM5 / ttyUSB0).
4. At the bottom you should now see a **MicroPython shell** (`>>>`). That means
   Thonny is talking to the board. 

### Step 5 — Install the MQTT library on the board
1. In Thonny: **Tools → Manage packages**.
2. Search **`umqtt.simple`** → Install. (If you'll use the OLED version, also
   install **`ssd1306`**.)

### Step 6 — Wire the DHT22 to the TTGO (POWER OFF first!)
**Unplug the board** before wiring to be safe. Then connect 3 wires:

| DHT22 pin | TTGO pin |
|-----------|----------|
| VCC (+)   | **3V3**  |
| DATA (OUT)| **GPIO13** |
| GND (−)   | **GND**  |

See `docs/WIRING.md` Diagram B for the picture and the explanation of why
GPIO13 (pins 21/22 = OLED, and 5/18/19/23/26/27/14 = LoRa — do not use those).
Double-check VCC is on **3V3**, not 5V. Then plug the USB back in.

### Step 7 — Configure your code
1. In this repo's `board/` folder, copy `config_example.py` to `config.py`.
2. Edit `config.py`:
   ```python
   WIFI_SSID = "your_real_wifi_or_hotspot"   # must be 2.4 GHz
   WIFI_PASS = "your_real_password"
   MQTT_TOPIC = b"university/labteam7/dht22"  # same topic as before
   CLIENT_ID  = b"ttgo-dht22-team7-real"      # unique
   DHT_PIN    = 13                            # <-- 13 on real TTGO
   ```
   > Note: ESP32 only supports **2.4 GHz** WiFi, not 5 GHz. A phone hotspot
   > set to 2.4 GHz works great in a lab.

### Step 8 — Upload the code to the board
1. In Thonny, open `board/config.py` and `board/main.py`
   (or `board/main_with_oled.py` if you wired the OLED and installed `ssd1306`).
2. Save BOTH files **onto the board** as `config.py` and `main.py`:
   **File → Save as → MicroPython device →** type the filename.
   - The file that runs on power-up MUST be named exactly **`main.py`**.

### Step 9 — Run and watch
1. With the subscriber running on your PC (`python subscriber.py`, same as Part 1
   Step 6), press the **Stop/Restart** (or the Run ▶) in Thonny, or just press the
   board's **EN/RST** button.
2. In Thonny's shell you should see WiFi connecting, then `Published: {...}`.
3. Your PC subscriber prints `Received:` and `-> saved to database`.
4. Run `python view_data.py` to confirm real readings are stored.
5. Breathe on the sensor or hold it — temperature/humidity should change. 🎉

### Step 10 — Make it standalone
Because the file is named `main.py`, you can now **unplug from Thonny and power
the board from any USB charger** — it will auto-run, connect to WiFi, and publish.

> ✅ **Part 2 complete:** real TTGO → WiFi → MQTT → PC subscriber → SQLite.

---

## Troubleshooting (Problem / Cause / Fix)

| Problem | Likely cause | Fix |
|--------|--------------|-----|
| Subscriber prints nothing | Topic mismatch between board and PC | Make `MQTT_TOPIC` identical in both files |
| Wokwi stuck "Connecting to WiFi..." | Wrong SSID | In Wokwi use `Wokwi-GUEST` / empty password |
| Real board stuck on WiFi | 5 GHz network, or wrong password | Use a 2.4 GHz network; re-check credentials |
| `Failed to read sensor` / OSError | Missing GND, or wrong DATA pin | Check all 3 wires; `DHT_PIN` must match wiring (15 sim / 13 real) |
| Board not detected by PC | Missing USB driver or charge-only cable | Install CP2102/CH340 driver; use a data cable |
| `umqtt` import error on board | Library not installed | Thonny → Manage packages → install `umqtt.simple` |
| Two boards keep disconnecting | Duplicate `CLIENT_ID` | Give each device a unique `CLIENT_ID` |
| Random readings appear | Someone else uses your public topic | Choose a more unique topic name |
| paho callback error on PC | paho-mqtt 2.x installed | `pip install paho-mqtt==1.6.1` |

---

## Screenshots to capture (for the lab report)

1. Wokwi circuit (ESP32 + DHT22 wired)
2. Wokwi console showing `WiFi connected` + `Published: {...}`
3. PC subscriber terminal showing `Received` + `saved to database`
4. `python view_data.py` output (the stored table)
5. HiveMQ web client showing your topic (optional)
6. Real TTGO wired to the DHT22 (Part 2)
7. Thonny shell showing the real board publishing
```
