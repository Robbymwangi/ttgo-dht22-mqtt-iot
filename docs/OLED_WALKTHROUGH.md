# OLED Display Walkthrough (bonus)

Show your live temperature & humidity on the **TTGO's built-in screen** — no
extra parts needed on real hardware. This is a great bonus for marks and makes
demos look professional.

The finished code is already in this repo: **`board/main_with_oled.py`**.
This document teaches you *what it is* and *how it works*, step by step.

---

## 1. What is the OLED, in beginner terms?

**What is it?**
OLED = *Organic Light-Emitting Diode*. The TTGO LoRa32 has a tiny **128 × 64
pixel** monochrome OLED screen driven by a chip called the **SSD1306**.

**Why do we need it?**
Until now you could only see readings on a computer (Wokwi/Thonny console). The
OLED lets the device show data **on its own**, even when not plugged into a PC.

**Real-world analogy:**
It's like adding a small wristwatch face to your device — a glanceable display
that doesn't need a computer attached.

**How it applies to our lab:**
We'll print three lines: a title, the temperature, and the humidity, refreshed
every cycle alongside the MQTT publish.

---

## 2. What is I2C? (the wires behind the screen)

The OLED talks to the ESP32 over a bus called **I2C** (say "I-squared-C").

**What is it?** A 2-wire communication system used by many small chips:
- **SDA** = *Serial Data* (carries the actual data)
- **SCL** = *Serial Clock* (a ticking signal that keeps both sides in sync)

**Analogy:** SCL is a metronome ticking the beat; SDA is the musician playing
notes on each tick. Both sides agree on timing thanks to the clock.

**On the TTGO LoRa32**, the OLED is **wired internally** to:
- **SDA = GPIO21**
- **SCL = GPIO22**

> This is exactly **why we must not use GPIO21/22 for the DHT22**. They're already
> taken by the screen.

---

## 3. Wiring

### Real TTGO LoRa32 — nothing to wire!
The OLED is already soldered to GPIO21/22 on the board. You only wire the DHT22
(VCC→3V3, DATA→GPIO13, GND→GND, as before). The screen just works once the code
drives it.

### Wokwi (optional, to test in simulation)
Wokwi's plain ESP32 has no screen, but you can add one:

```
   SSD1306 OLED (Wokwi part)        ESP32 DevKit (Wokwi)
   ┌────────────────────┐          ┌────────────────────┐
   │ VCC ●──── red ──────┼──────────┼──● 3V3            │
   │ GND ●──── black ────┼──────────┼──● GND            │
   │ SDA ●──── blue ─────┼──────────┼──● GPIO21         │
   │ SCL ●──── yellow ───┼──────────┼──● GPIO22         │
   └────────────────────┘          └────────────────────┘
```

Use `wokwi/diagram_oled.json` (provided) which already has the DHT22 **and** an
SSD1306 wired this way.

---

## 4. Installing the driver

MicroPython needs a small library called **`ssd1306`** to talk to the screen.

- **Wokwi:** the `ssd1306` module is available in Wokwi's firmware — just `import` it.
- **Real TTGO (Thonny):** **Tools → Manage packages → search `ssd1306` → Install.**

---

## 5. The code, explained line by line

These are the OLED-specific parts of `board/main_with_oled.py`.

### 5.1 Imports and setup

```python
from machine import Pin, I2C     # I2C is the 2-wire bus the OLED uses
import ssd1306                    # the display driver

# Create the I2C bus on the TTGO's OLED pins:
#   I2C(0, ...) = use hardware I2C controller number 0
#   scl=Pin(22), sda=Pin(21) = the TTGO's built-in OLED pins
i2c = I2C(0, scl=Pin(22), sda=Pin(21))

# Create the display object: 128 wide, 64 tall, on that I2C bus.
oled = ssd1306.SSD1306_I2C(128, 64, i2c)
```

- `I2C(0, scl=Pin(22), sda=Pin(21))` — opens the communication bus on the correct
  pins. (On a generic ESP32 you could choose other pins; on TTGO these are fixed.)
- `SSD1306_I2C(128, 64, i2c)` — tells the driver the screen size and which bus to use.

### 5.2 A helper to draw text

```python
def show_on_oled(line1, line2="", line3=""):
    oled.fill(0)              # fill the whole screen with 0 (black) = clear it
    oled.text(line1, 0, 0)    # draw line1 at x=0, y=0  (top-left)
    oled.text(line2, 0, 20)   # draw line2 lower down (y=20 pixels)
    oled.text(line3, 0, 40)   # draw line3 even lower (y=40 pixels)
    oled.show()               # push everything to the physical screen
```

Important idea: drawing commands (`fill`, `text`) only change an **in-memory
buffer**. Nothing appears until you call **`oled.show()`**, which sends the buffer
to the actual display. Forgetting `show()` is the #1 OLED beginner mistake.

- `fill(0)` — 0 = pixel off (black). `fill(1)` would turn the whole screen white.
- `text(string, x, y)` — top-left of the text is at column `x`, row `y` (pixels).
  The built-in font is ~8 pixels tall, so spacing lines by 20 keeps them readable.

### 5.3 Using it inside the main loop

```python
sensor.measure()
temperature = sensor.temperature()
humidity = sensor.humidity()

# ... build JSON and publish over MQTT as before ...

show_on_oled(
    "DHT22 readings",
    "Temp: {} C".format(temperature),   # {} is replaced by the value
    "Hum:  {} %".format(humidity)
)
```

- `"Temp: {} C".format(temperature)` — `.format()` inserts the number into the `{}`
  placeholder, producing e.g. `"Temp: 24.5 C"`.

We also show status messages during startup, e.g. `show_on_oled("WiFi...", ssid)`
and `show_on_oled("WiFi OK", ip)`, so the screen tells you what's happening even
before any reading.

---

## 6. How to run it

### On the real TTGO
1. Wire only the DHT22 (VCC→3V3, DATA→GPIO13, GND→GND).
2. In Thonny, install `ssd1306` (Manage packages).
3. Copy `board/config.py` and `board/main_with_oled.py` onto the board, saving the
   second file **as `main.py`** (so it auto-runs).
4. Reset the board. The screen should show `WiFi...` → `WiFi OK <ip>` → then the
   live `Temp` / `Hum` lines.

### In Wokwi
1. New ESP32 MicroPython project.
2. Paste `wokwi/diagram_oled.json` into the diagram tab (DHT22 + OLED pre-wired).
3. Paste `wokwi/main_oled.py` into the `main.py` tab. This is a self-contained
   OLED version (all settings inline, no separate `config.py` needed) — just set
   your unique `MQTT_TOPIC` at the top.
4. Press Play — the simulated OLED shows the readings.

---

## 7. Troubleshooting (Problem / Cause / Fix)

| Problem | Cause | Fix |
|---------|-------|-----|
| Screen stays black | Forgot `oled.show()` | Call `show()` after drawing |
| `ImportError: ssd1306` | Driver not installed | Thonny → Manage packages → install `ssd1306` |
| `OSError` creating `SSD1306_I2C` | Wrong I2C pins | On TTGO use `scl=Pin(22), sda=Pin(21)` |
| Nothing on real board, code runs | OLED needs init / address | Most TTGO use I2C address 0x3C (the driver default); if not, scan with `i2c.scan()` |
| Text overlaps / cut off | Lines too close, or string too long | Space lines by ~16–20 px; shorten text |
| DHT22 stopped working after adding OLED | DHT22 mistakenly on pin 21/22 | Keep DHT22 on **GPIO13**; 21/22 belong to the OLED |

**Tip:** run `print(i2c.scan())` once — it lists the addresses of I2C devices
found. Seeing `[60]` (which is `0x3C`) confirms the OLED is detected.

---

## 8. What you learned

- The OLED is an **SSD1306** 128×64 screen, driven over the **I2C** 2-wire bus.
- On the TTGO it's hard-wired to **SDA=21, SCL=22** (so the DHT22 must avoid those).
- Drawing is buffered: `fill` / `text` then **`oled.show()`** to display.
- The display runs alongside MQTT publishing, so the device is now fully standalone.
```
