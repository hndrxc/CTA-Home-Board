import xml.etree.ElementTree as ET
from datetime import datetime
import os
import time
import ssl
import wifi
import board
import terminalio
import socketpool
from adafruit_matrixportal.matrixportal import MatrixPortal
import adafruit_requests


class TransitArrival:
    def __init__(self, api_url):
        self.api_url = api_url
        self.eta_list = []
        self.date_format = "%Y%m%d %H:%M:%S"
        

    def fetch_data(self):
        """Fetch the transit arrival data from the API."""
        try:
            
            requests = adafruit_requests.Session(pool, context)

            response = requests.get(self.api_url)
            if response.status_code == 200:
                return response.content
            else:
                print("Error: API request failed with status code", response.status_code)
                return None
        except Exception as e:
            print("Error fetching data:", e)
            return None

    def parse_data(self, xml_data):
        """Parse the XML data and populate the eta_list with dictionaries."""
        try:
            root = ET.fromstring(xml_data)
            self.eta_list = []  # reset list
            for eta in root.findall('eta'):
                eta_dict = {child.tag: (child.text if child.text is not None else "") for child in eta}
                self.eta_list.append(eta_dict)
        except Exception as e:
            print("Error parsing XML data:", e)

    def calc_arrival(self, eta):
        """
        Calculate the arrival time difference in minutes.
        Returns "Due" if the 'isApp' flag is set, otherwise returns the minutes remaining.
        """
        try:
            prdt = eta.get('prdt')
            arrT = eta.get('arrT')
            prdt_dt = datetime.strptime(prdt, self.date_format)
            arrT_dt = datetime.strptime(arrT, self.date_format)
            arrival_minutes = int((arrT_dt.timestamp() - prdt_dt.timestamp()) / 60)
            if int(eta.get('isApp', "0")):
                return f"Due ({arrival_minutes} Mins)  trainID: {eta.get('rn')}"
            else:
                return f"{arrival_minutes} Mins  trainID: {eta.get('rn')}"
        except Exception as e:
            print("Error calculating arrival time:", e)
            return "N/A"

    def display_arrivals(self):
        """Display the arrival information for selected stops."""
        for eta in self.eta_list:
            stop_id = eta.get('stpId')
            if stop_id == "30021":
                print("Service toward 95th/Dan Ryan")
                calculated_eta = self.calc_arrival(eta)
                print(calculated_eta)
                matrixportal.set_text(calculated_eta)
                matrixportal.set_text_color(text_color)
                matrixportal.scroll_text(SCROLL_DELAY)
            elif stop_id == "30020":
                print("Service toward Howard")
                calculated_eta = self.calc_arrival(eta)
                print(calculated_eta)
                matrixportal.set_text(calculated_eta)
                matrixportal.set_text_color(text_color)
                matrixportal.scroll_text(SCROLL_DELAY)


    def run(self):
        """Main method to run the transit arrival lookup."""
        xml_data = self.fetch_data()
        if xml_data:
            self.parse_data(xml_data)
            self.display_arrivals()


if __name__ == "__main__":
    
    SCROLL_DELAY = 0.03
    time_interval = 5

    text_color = 0xFC6900  # e.g., Retro Orange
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


    matrixportal.set_text("Morse:", NYT_header_text_area)
    
    context = ssl.create_default_context()
    pool = socketpool.SocketPool(wifi.radio)

    api_key = os.getenv("CTA_API_KEY")
    api_url = "https://lapi.transitchicago.com/api/1.0/ttarrivals.aspx?key="+api_key+"&max=5&mapid=40100"
    transit_arrival = TransitArrival(api_url,context,pool)
    

    try:
        while True:
            print("\nFetching transit arrivals at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            transit_arrival.run()
            time.sleep(30)
    except KeyboardInterrupt:
        print("\nProgram terminated by user.")
