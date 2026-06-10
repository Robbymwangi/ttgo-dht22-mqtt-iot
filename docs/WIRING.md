# Wiring Diagrams — DHT22 to ESP32 (Wokwi) and to TTGO LoRa32 (real hardware)

This document shows **exactly what connects to what**. There are only **3 wires**.

---

## The DHT22 sensor pins

A DHT22 has either 3 or 4 pins. On a **breakout module** (small board, recommended)
the pins are usually labelled:

```
   ┌─────────────┐
   │   DHT22      │
   │  (module)    │
   │             │
   │  +   OUT  -  │      +   = VCC  (power in, 3.3 V)
   └──┬───┬───┬──┘      OUT = DATA (the signal)
      │   │   │          -   = GND  (ground, 0 V)
     VCC DATA GND
```

A **bare sensor** (4 legs, no module) is labelled, left to right, looking at the
grille: `VCC | DATA | NC | GND`  (NC = "not connected", leave it empty).
Bare sensors also need a **10 kΩ pull-up resistor** between VCC and DATA.
Most modules already include this resistor, so you do not add one.

---

## The 3 connections (this is the whole circuit)

| DHT22 pin | Wire colour (convention) | Wokwi ESP32 pin | Real TTGO LoRa32 pin | Why this wire exists |
|-----------|--------------------------|-----------------|----------------------|----------------------|
| VCC (+)   | red                      | **3V3**         | **3V3**              | Powers the sensor (3.3 V) |
| GND (−)   | black                    | **GND**         | **GND**              | 0 V reference; completes the circuit |
| DATA (OUT)| green/yellow             | **GPIO15**      | **GPIO13**           | Carries the digital reading to the chip |

> The ONLY difference between simulation and real hardware is the DATA pin
> number: **GPIO15 in Wokwi**, **GPIO13 on the real TTGO**. Power and ground
> are identical.

---

## Diagram A — Wokwi simulation (ESP32 DevKit)

```
        DHT22 (Wokwi part)                 ESP32 DevKit (Wokwi)
        ┌───────────────┐                  ┌────────────────────┐
        │               │                  │                    │
        │  VCC ●────────┼───── red ────────┼──● 3V3             │
        │               │                  │                    │
        │  SDA ●────────┼───── green ──────┼──● GPIO15 (D15)    │
        │  (DATA)       │                  │                    │
        │  GND ●────────┼───── black ──────┼──● GND             │
        │               │                  │                    │
        └───────────────┘                  └────────────────────┘
```

In Wokwi you can either click pin-to-pin to draw these wires, OR just paste
`wokwi/diagram.json` which already contains all three connections.

---

## Diagram B — Real TTGO LoRa32 V2.1 (WiFi only, no LoRa)

```
        DHT22 module                       TTGO LoRa32 board
        ┌───────────────┐                  ┌──────────────────────────┐
        │               │                  │   [USB-C port]            │
        │   +  ●────────┼───── red ────────┼──● 3V3                   │
        │               │                  │                          │
        │  OUT ●────────┼───── green ──────┼──● GPIO13                │
        │  (DATA)       │                  │                          │
        │   -  ●────────┼───── black ──────┼──● GND                   │
        │               │                  │                          │
        └───────────────┘                  │  (OLED uses 21/22 = I2C) │
                                           │  (LoRa uses 5/18/19/23/  │
                                           │   26/27/14 — DO NOT USE) │
                                           └──────────────────────────┘
```

### Why GPIO13 on the TTGO (and NOT GPIO15 or 21/22)?
On the TTGO LoRa32, several pins are already used internally:

| Pins | Used by | Safe for DHT22? |
|------|---------|-----------------|
| 21, 22 | OLED display (I2C: SDA/SCL) | ❌ No |
| 5, 18, 19, 23, 26, 27, 14 | LoRa radio (SX1276) | ❌ No |
| 0, 2, 12, 15 | "strapping"/boot pins — can cause boot issues | ⚠️ Avoid |
| **13, 25, 4** | free general-purpose pins | ✅ Yes (we use 13) |

This is precisely what your lecturer meant by **"check the datasheet before
flying them."** Always confirm against the silkscreen labels printed on YOUR
exact board, because TTGO revisions vary.

---

## Safety / sanity checklist before powering on

- [ ] VCC goes to **3V3**, NOT 5V (the DHT22 module is fine at 3.3 V; 5V can be risky on ESP32 data lines).
- [ ] GND is connected (missing ground = the #1 cause of "sensor not reading").
- [ ] DATA pin number in the wiring matches `DHT_PIN` in `config.py`.
- [ ] No wire is shorting 3V3 directly to GND.
- [ ] On real hardware: the USB cable is a **data** cable, not charge-only.
```
