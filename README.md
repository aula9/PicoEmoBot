# PicoEmoBot 🤖

An interactive OLED robot face built with **Raspberry Pi Pico** and **MicroPython**.  
It reacts to proximity and button presses with animated expressions, sound effects, and a typewriter-style text display.

## ✨ Features

- **6 Mood States:** Normal, Happy, Angry, Sleepy, Hearts ❤️, Stars ⭐
- **Animated Eyes & Mouth:** Custom rounded-rectangle rendering, blinking, hearts, and stars
- **Proximity Reaction:** Uses HC-SR04 ultrasonic sensor (too close → angry, approach → greet, leave → hearts/thanks)
- **Non-Blocking Button Input:** IRQ-based button handling so presses are never missed while speaking
- **Idle States:** Gets bored after 10s and falls asleep (`ZZZ...`) after 20s
- **Buzzer Speech:** Typewriter text + random-tone buzzer sounds (passive buzzer)

## 🔌 Wiring

| Component | Pico Pin | Notes |
|---|---|---|
| OLED SDA | GP0 | I2C0 |
| OLED SCL | GP1 | I2C0 |
| Button | GP2 → GND | Internal pull-up, falling edge IRQ |
| Passive Buzzer | GP15 | PWM |
| HC-SR04 Trig | GP14 | 3.3V output |
| HC-SR04 Echo | GP13 | Use voltage divider (5V → 3.3V) |
| HC-SR04 VCC | VBUS (5V) | External 5V supply recommended |
| OLED VCC | 3V3 | |
| OLED GND | GND | Common ground |

## 📁 Required Files

Place both files on your Pico:
- `main.py` — main application
- `ssd1306.py` — OLED driver library (required)

## 🚀 Usage

1. Flash **MicroPython** to your Raspberry Pi Pico.
2. Upload `main.py` and `ssd1306.py`.
3. Wire the components according to the table above.
4. Reboot the Pico and enjoy!

## 🎮 Controls & Reactions

- **Press the button:** Cycles through reactions:
  - `YAY!` (Happy)
  - `I LOVE YOU` (Hearts)
  - `WOW!` (Stars)
  - `GRRR!` (Angry)
  - `SO TIRED` (Sleepy)
  - `NORMAL`
- **Approach (10–50 cm):** Greets with `HI THERE!`
- **Too close (<10 cm):** Gets angry with `TOO CLOSE!`
- **Move away after being close:** Shows hearts and says `THANKS!`
- **Idle 10 seconds:** `I'M BORED`
- **Idle 20 seconds:** Falls asleep with `ZZZ...`

## 📸 Demo
https://wokwi.com/projects/484399933651342337


## 📄 License

MIT License
