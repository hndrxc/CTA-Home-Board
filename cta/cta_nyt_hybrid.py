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


SCROLL_DELAY = 0.03
time_interval = 5

text_color = 0xFC6900  # e.g., Retro Orange

BASE_URL = "https://api.nytimes.com/svc/topstories/v2/"
CATEGORY = "arts"  # Change this to whatever category you want

date_format = "%Y%m%d %H:%M:%S"

# The following values are allowed:
# arts, automobiles, books/review, business, fashion, food, health, home, insider, magazine, movies,
# nyregion, obituaries, opinion, politics, realestate, science, sports, sundayreview, technology,
# theater, t-magazine, travel, upshot, us, world

# --- Wi-Fi setup ---
wifi.radio.connect(os.getenv("CIRCUITPY_WIFI_SSID"), os.getenv("CIRCUITPY_WIFI_PASSWORD"))
print(f"Connected to {os.getenv('CIRCUITPY_WIFI_SSID')}")

# --- Display setup ---
matrixportal = MatrixPortal(status_neopixel=board.NEOPIXEL, debug=True)

matrixportal.add_text(
    text_font=terminalio.FONT,
    text_position=(0, (matrixportal.graphics.display.height // 2) - 1),
    scrolling=True,
)

NYT_header_text_area = matrixportal.add_text(
    text_font=terminalio.FONT,
    text_position=(0, (matrixportal.graphics.display.height // 6) - 1),
)

matrixportal.set_text("MORSE:", NYT_header_text_area)

# --- Networking setup ---
pool = socketpool.SocketPool(wifi.radio)
requests = adafruit_requests.Session(pool)

CTA_API_KEY = os.getenv("CTA_API_KEY")
# DATA_SOURCE = BASE_URL + CATEGORY + ".json?api-key=" + NYT_API_KEY
DATA_SOURCE = "http://lapi.transitchicago.com/api/1.0/ttarrivals.aspx?key="+CTA_API_KEY+"&max=5&mapid=40100&outputType=JSON"
def calc_arrival(eta):
        """
        Calculate the arrival time difference in minutes.
        Returns "Due" if the 'isApp' flag is set, otherwise returns the minutes remaining.
        """
        try:
            prdt = eta.get("prdt")
            arrT = eta.get("arrT")
            # parse into struct_time
            prdt_st = time.strptime(prdt, DATE_FORMAT)
            arrT_st = time.strptime(arrT, DATE_FORMAT)
            # convert to seconds since epoch
            prdt_secs = time.mktime(prdt_st)
            arrT_secs = time.mktime(arrT_st)
            mins = int((arrT_secs - prdt_secs) / 60)
            if eta.get("isApp") == "1":
                return f"Due ({mins} Mins) trainID:{eta.get('rn')}"
            return f"{mins} Mins trainID:{eta.get('rn')}"
        except Exception as e:
            print("Arrival parse error:", e)
            return "N/A"





# --- Main Loop ---
while True:
    print("Fetching json from", DATA_SOURCE)
    response = requests.get(DATA_SOURCE)
    # titles = [result["title"] for result in response.json()["results"-]]\
    data = response.json()
    
    eta_list = []  # reset list
    eta_list = data.get("ctatt", {}).get("eta", [])
    for eta in eta_list:
        stop_id = eta.get("stpId")
        if stop_id == "30021":
            print("Service toward 95th/Dan Ryan")
            calculated_eta = calc_arrival(eta)
            print(calculated_eta)
            matrixportal.set_text(calculated_eta)
            matrixportal.set_text_color(text_color)
            matrixportal.scroll_text(SCROLL_DELAY)
        elif stop_id == "30020":
            print("Service toward Howard")
            calculated_eta = calc_arrival(eta)
            print(calculated_eta)
            matrixportal.set_text(calculated_eta)
            matrixportal.set_text_color(text_color)
            matrixportal.scroll_text(SCROLL_DELAY)
    # for title in titles:
    #     matrixportal.set_text(title)
    #     matrixportal.set_text_color(text_color)
    #     matrixportal.scroll_text(SCROLL_DELAY)

    time.sleep(time_interval)
