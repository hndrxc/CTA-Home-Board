
# SPDX-FileCopyrightText: 2023 Trevor Beaton for Adafruit Industries
#
# SPDX-License-Identifier: MIT

import time
import board
import displayio
import wifi
import socketpool
import adafruit_requests
from adafruit_matrixportal.matrixportal import MatrixPortal
from adafruit_display_text.label import Label
import terminalio

SCROLL_DELAY = 0.03
TIME_INTERVAL = 5
TEXT_COLOR = 0xFC6900  # Retro orange

# ——— Load settings from settings.toml ———
def load_settings(path="/settings.toml"):
    settings = {}
    try:
        with open(path, "r") as f:
            for line in f:
                line = line.split("#", 1)[0].strip()
                if not line or line.startswith("["):
                    continue
                if "=" in line:
                    key, val = line.split("=", 1)
                    key = key.strip()
                    val = val.strip().strip('"').strip("'")
                    settings[key] = val
    except Exception as e:
        print("Error loading settings.toml:", e)
    return settings

cfg = load_settings()

# ——— Extract credentials & API key ———
ssid             = cfg.get('CIRCUITPY_WIFI_SSID')
pw               = cfg.get('CIRCUITPY_WIFI_PASSWORD')
web_api_port     = int(cfg.get('CIRCUITPY_WEB_API_PORT', '80'))
web_api_password = cfg.get('CIRCUITPY_WEB_API_PASSWORD')
CTA_API_KEY      = cfg.get('CTA_API_KEY')

# ——— Validate required settings ———
if not ssid or not pw:
    print("Missing Wi‑Fi credentials in settings.toml")
    while True:
        pass
if not CTA_API_KEY:
    print("Missing CTA_API_KEY in settings.toml")
    while True:
        pass

# ——— Wi‑Fi connect ———
wifi.radio.connect(ssid, pw)
print(f"Connected to {ssid}")

# ——— CTA JSON endpoint ———
DATA_SOURCE = (
    "http://lapi.transitchicago.com/api/1.0/ttarrivals.aspx"
    f"?key={CTA_API_KEY}&max=5&mapid=40100&outputType=JSON"
)

# ——— Matrix display setup ———
matrixportal = MatrixPortal(status_neopixel=board.NEOPIXEL, debug=True)
disp = matrixportal.display

# panel dimensions
DISPLAY_WIDTH  = disp.width
DISPLAY_HEIGHT = disp.height

# —– background —–
splash = displayio.Group()
red = displayio.Palette(1)
red[0] = 0xC8102E
bmp = displayio.Bitmap(DISPLAY_WIDTH, DISPLAY_HEIGHT, 1)
splash.append(displayio.TileGrid(bmp, pixel_shader=red))

# —– use built‑in 5×8 terminalio font —–
font = terminalio.FONT

# —– first line —–
dest1 = Label(font, text="95th/Dan Ryan", color=0xFFFFFF)
dest1.anchor_point = (0, 0)
dest1.anchored_position = (0, 0)
mins1 = Label(font, text="N/A", color=0xFFFFFF)
mins1.anchor_point = (1, 0)
mins1.anchored_position = (DISPLAY_WIDTH - 1, 0)

# —– second line —–
dest2 = Label(font, text="Howard", color=0xFFFFFF)
dest2.anchor_point = (0, 0)
dest2.anchored_position = (0, 16)
mins2 = Label(font, text="N/A", color=0xFFFFFF)
mins2.anchor_point = (1, 0)
mins2.anchored_position = (DISPLAY_WIDTH - 1, 16)

splash.append(dest1)
splash.append(mins1)
splash.append(dest2)
splash.append(mins2)

# show splash and hold
disp.root_group = splash
disp.refresh()

# ——— HTTP session ———
pool = socketpool.SocketPool(wifi.radio)
requests = adafruit_requests.Session(pool)


def calc_arrival(eta):
    """
    Compute minutes between prdt→arrT by parsing the final "HH:MM:SS" of each.
    Wraps if arrival < prediction.
    """
    try:
        t0 = eta.get("prdt", "")[-8:]
        t1 = eta.get("arrT", "")[-8:]
        h0, m0, s0 = map(int, t0.split(':'))
        h1, m1, s1 = map(int, t1.split(':'))
        secs0 = h0*3600 + m0*60 + s0
        secs1 = h1*3600 + m1*60 + s1
        delta = secs1 - secs0
        if delta < 0:
            delta += 24*3600
        mins = delta // 60
        return f"Due ({mins} Mins)" if eta.get("isApp") == "1" else f"{mins} Mins"
    except Exception as e:
        print("Arrival parse error:", e)
        return "N/A"

# ——— Main loop ———
while True:
    try:
        print("Fetching JSON from", DATA_SOURCE)
        response = requests.get(DATA_SOURCE)
        data = response.json()
    except Exception as e:
        print("Request/JSON error:", e)
        time.sleep(TIME_INTERVAL)
        continue

    for eta in data.get("ctatt", {}).get("eta", []):
        sid = eta.get("stpId")
        text = calc_arrival(eta)
        if sid == "30021":
            dest1.text = "95th/Dan Ryan"
            mins1.text = text
            print("→ 95th/Dan Ryan:", text)
        elif sid == "30020":
            dest2.text = "Howard"
            mins2.text = text
            print("→ Howard:", text)

    time.sleep(TIME_INTERVAL)
