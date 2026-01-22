# SPDX-FileCopyrightText: 2023 Trevor Beaton for Adafruit Industries
#
# SPDX-License-Identifier: MIT

import os
import time
import wifi
import board
import terminalio
import socketpool
from adafruit_matrixportal.matrixportal import MatrixPortal
import adafruit_requests
import displayio
from adafruit_bitmap_font import bitmap_font
from adafruit_display_text.label import Label


SCROLL_DELAY = 0.03
TIME_INTERVAL = 5
TEXT_COLOR = 0xFC6900  # Retro orange

# ——— CTA JSON endpoint ———
CTA_API_KEY = os.getenv("CTA_API_KEY")
DATA_SOURCE = (
    "http://lapi.transitchicago.com/api/1.0/ttarrivals.aspx"
    f"?key={CTA_API_KEY}&max=5&mapid=40100&outputType=JSON"
)

# incoming timestamps look like "20250627 15:30:45"
DATE_FORMAT = "%Y%m%d %H:%M:%S"

# ——— Wi‑Fi connect ———
ssid = os.getenv("CIRCUITPY_WIFI_SSID")
pw = os.getenv("CIRCUITPY_WIFI_PASSWORD")
wifi.radio.connect(ssid, pw)
print(f"Connected to {ssid}")

# ——— Matrix display setup ———
matrixportal = MatrixPortal(status_neopixel=board.NEOPIXEL, debug=True)



DISPLAY_WIDTH  = 64
DISPLAY_HEIGHT = 32

# —– background —–
splash = displayio.Group()
red = displayio.Palette(1)
red[0] = 0xC8102E
bmp = displayio.Bitmap(DISPLAY_WIDTH, DISPLAY_HEIGHT, 1)
splash.append(displayio.TileGrid(bmp, pixel_shader=red))
# —– load a 16 px tall font —–
big_font = bitmap_font.load_font("/fonts/Arial-16.bdf") 
# —– first line —–
dest1 = Label(big_font, text="95th/Dan Ryan", color=0xFFFFFF)
dest1.anchor_point = (0, 0)
dest1.anchored_position = (0, 0)
mins1 = Label(big_font, text="N/a", color=0xFFFFFF)
mins1.anchor_point = (1, 0)
mins1.anchored_position = (DISPLAY_WIDTH - 1, 0)

# —– second line —–
dest2 = Label(big_font, text="Howard", color=0xFFFFFF)
dest2.anchor_point = (0, 0)
dest2.anchored_position = (0, 16)
mins2 = Label(big_font, text="N/a", color=0xFFFFFF)
mins2.anchor_point = (1, 0)
mins2.anchored_position = (DISPLAY_WIDTH - 1, 16)

splash.append(dest1)
splash.append(mins1)
splash.append(dest2)
splash.append(mins2)

matrixportal.display.root_group = splash
matrixportal.display.refresh()

# ——— HTTP session ———
pool = socketpool.SocketPool(wifi.radio)
requests = adafruit_requests.Session(pool)

def calc_arrival(eta):
    """
    Compute minutes between prdt→arrT by parsing the final "HH:MM:SS" of each.
    Wraps if arrival < prediction (past midnight).
    """
    try:
        def seconds_of(ts: str):
            # take e.g. "20250627 15:30:45" or "2025-06-27T15:30:45"
            t = ts[-8:]            # "15:30:45"
            h, m, s = t.split(":")
            return int(h) * 3600 + int(m) * 60 + int(s)

        t0 = seconds_of(eta.get("prdt", ""))
        t1 = seconds_of(eta.get("arrT", ""))

        delta = t1 - t0
        if delta < 0:
            delta += 24 * 3600    # across midnight

        mins = delta // 60
        if eta.get("isApp") == "1":
            return f"Due ({mins} Mins)"
            # return f"Due ({mins} Mins) trainID:{eta.get('rn')}"
        # return f"{mins} Mins trainID:{eta.get('rn')}"
        return f"{mins} Mins"

    except Exception as e:
        print("Arrival parse error:", e)
        return "N/A"


# ——— Main loop ———
while True:
    print("Fetching JSON from", DATA_SOURCE)
    response = requests.get(DATA_SOURCE)
    data = response.json()  # ← now a Python dict

    # drill down: top‑level “ctatt” → list of “eta”
    for eta in data.get("ctatt", {}).get("eta", []):
        sid = eta.get("stpId")
        text = calc_arrival(eta)

        if sid == "30021":  # 95th/Dan Ryan bound
            # matrixportal.set_text("→ 95th/Dan Ryan: "+text)
            dest1.text = "95th/Dan Ryan"
            mins1.text = text
            print("→ 95th/Dan Ryan:", text)
        elif sid == "30020":  # Howard boun
            dest2.text = "Howard"
            mins2.text = text
            print("→ Howard:", text)
        else:
            continue

    time.sleep(TIME_INTERVAL)
