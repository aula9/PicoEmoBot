from machine import Pin, I2C, PWM, time_pulse_us
import ssd1306, time, random

# ===== القطع =====
i2c = I2C(0, scl=Pin(1), sda=Pin(0), freq=400000)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

button = Pin(2, Pin.IN, Pin.PULL_UP)
clicked = False
last_irq = 0

def on_click(pin):
    global clicked, last_irq
    now = time.ticks_ms()
    if time.ticks_diff(now, last_irq) > 200:   # منع الارتداد
        clicked = True
        last_irq = now

button.irq(trigger=Pin.IRQ_FALLING, handler=on_click)

buz = PWM(Pin(15))
buz.duty_u16(0)
trig = Pin(14, Pin.OUT)
echo = Pin(13, Pin.IN)

# ===== أشكال العيون =====
HEART = (
    "..####....####..",
    ".######..######.",
    "################",
    "################",
    "################",
    "################",
    ".##############.",
    "..############..",
    "...##########...",
    "....########....",
    ".....######.....",
    "......####......",
    ".......##.......",
)

STAR = (
    ".......##.......",
    ".......##.......",
    "......####......",
    "......####......",
    "################",
    ".##############.",
    "...##########...",
    "....########....",
    "....########....",
    "...##########...",
    "...####..####...",
    "..###......###..",
    "..#..........#..",
)

# ===== الوجه =====
mood = 0    # 0 عادي، 1 سعيد، 2 غاضب، 3 نعسان، 4 قلوب، 5 نجوم
talking = False

def rrect(x, y, w, h, r, c=1):
    r = min(r, w // 2, h // 2)
    for i in range(h):
        d = r - i if i < r else max(0, i - (h - 1 - r))
        cut = r - int((r*r - d*d) ** 0.5)
        oled.hline(x + cut, y + i, w - 2*cut, c)

def draw_shape(x, shape):     # كل نقطة تكبر إلى 2×2
    top = 27 - len(shape)
    for r, row in enumerate(shape):
        for c, ch in enumerate(row):
            if ch == "#":
                oled.fill_rect(x + c*2, top + r*2, 2, 2, 1)

def draw_eye(x, h, left):
    if mood >= 4:
        if h < 10:            # رمشة
            oled.fill_rect(x, 25, 32, 4, 1)
        else:
            draw_shape(x, HEART if mood == 4 else STAR)
        return

    y = 27 - h // 2
    rrect(x, y, 32, h, 8)
    if mood == 1:
        rrect(x - 2, y + h//2 + 2, 36, h, 12, 0)
    elif mood == 2:
        for col in range(32):
            depth = col if left else 31 - col
            oled.vline(x + col, y, depth * h // 40, 0)
    elif mood == 3:
        oled.fill_rect(x, y, 32, h * 6 // 10, 0)

def draw_mouth():
    if talking:
        h = random.randint(3, 14)
        rrect(52, 54 - h//2, 24, h, 6)
    elif mood in (1, 4, 5):   # ابتسامة
        rrect(48, 46, 32, 14, 7)
        oled.fill_rect(48, 46, 32, 6, 0)
    else:
        oled.fill_rect(54, 54, 20, 3, 1)

def face(h=30, text=""):
    oled.fill(0)
    draw_eye(24, h, True)
    draw_eye(72, h, False)
    draw_mouth()
    oled.text(text, (128 - 8*len(text)) // 2, 0)
    oled.show()

# ===== الكلام =====
def say(text):
    global talking
    talking = True
    for i in range(len(text)):
        if text[i] != " ":
            buz.freq(random.randint(300, 900))
            buz.duty_u16(20000)
        face(30, text[:i+1])
        time.sleep_ms(60)
        buz.duty_u16(0)
    talking = False
    face(30, text)
    time.sleep_ms(800)

# ===== حساس المسافة =====
def distance():
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)
    t = time_pulse_us(echo, 1, 30000)
    return t / 58 if t > 0 else 400

# ===== البرنامج الرئيسي =====
say("HELLO!")
last_touch = time.ticks_ms()
last_zone = 0
stage = 0            # 0 صاحٍ، 1 ملل، 2 نائم
presses = 0
REACTIONS = ((1, "YAY!"), (4, "I LOVE YOU"), (5, "WOW!"),
             (2, "GRRR!"), (3, "SO TIRED"), (0, "NORMAL"))

while True:
    d = distance()
    zone = 2 if d < 10 else 1 if d < 50 else 0

    pressed = clicked
    clicked = False

    if zone == 2 and last_zone != 2:
        mood = 2
        say("TOO CLOSE!")
    elif (zone == 1 and last_zone == 0) or pressed:
        if stage == 2:
            mood = 2
            say("LET ME SLEEP!")
        elif pressed:
            mood, words = REACTIONS[presses % len(REACTIONS)]
            presses += 1
            say(words)
        else:
            mood = 1
            say("HI THERE!")
    elif zone == 1 and last_zone == 2:
        mood = 4             # قلوب عند الابتعاد قليلاً
        say("THANKS!")

    if zone or pressed:
        stage = 0
        last_touch = time.ticks_ms()

    idle = time.ticks_diff(time.ticks_ms(), last_touch)
    if idle > 20000 and stage < 2:
        stage, mood = 2, 3
        say("ZZZ...")
    elif idle > 10000 and stage < 1:
        stage, mood = 1, 0
        say("I'M BORED")

    last_zone = zone
    face(4 if random.randint(0, 20) == 0 else 30)
    time.sleep_ms(100)
