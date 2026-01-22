# CTA Home Board

A real-time CTA (Chicago Transit Authority) train arrival display for the Adafruit MatrixPortal S3 with a 64x32 RGB LED matrix.

## Features

- Displays live CTA "L" train arrival times
- Shows arrivals for Morse station (Red Line)
- Scrolling text display with retro orange color
- Automatic refresh every 5 seconds
- "Due" indicator when train is approaching

## Hardware Requirements

- **Adafruit MatrixPortal S3** (ESP32-S3 based)
- **64x32 RGB LED Matrix** (HUB75 interface)
- **5V Power Supply** (4A recommended for full brightness)
- USB-C cable for programming

## Software Requirements

- **CircuitPython 8.x or 9.x** installed on MatrixPortal S3
- Required libraries (included in `cta/lib/`):
  - `adafruit_matrixportal`
  - `adafruit_bitmap_font`
  - `adafruit_bus_device`
  - `adafruit_esp32spi`
  - `adafruit_io`
  - `adafruit_minimqtt`
  - `adafruit_requests`

## Installation

1. Install CircuitPython on your MatrixPortal S3
2. Copy the contents of the `cta/` folder to the CIRCUITPY drive
3. Configure `settings.toml` with your credentials (see below)
4. Reset the board - display will start automatically

## Configuration

Edit `settings.toml` with your credentials:

```toml
CIRCUITPY_WIFI_SSID = "your_wifi_network"
CIRCUITPY_WIFI_PASSWORD = "your_wifi_password"
CTA_API_KEY = "your_cta_api_key"
```

### Getting a CTA API Key

1. Visit the [CTA Developer Center](https://www.transitchicago.com/developers/)
2. Register for a free API key
3. Add the key to your `settings.toml`

## File Structure

```
cta/
├── main.py                    # Main entry point - runs on boot
├── settings.toml              # WiFi and API credentials
├── cta_transit_display.py     # Clean transit display implementation
├── cta_display_settings.py    # Settings-based display variant
├── cta_display_bitmap.py      # Bitmap font display variant
├── cta_class.py               # Object-oriented implementation
├── cta_nyt_hybrid.py          # Experimental hybrid version
├── display_mode_test.py       # Display mode testing
├── network_test.py            # Network connectivity testing
├── led_test.py                # LED/NeoPixel testing
├── boot_out.txt               # Boot diagnostic output
├── lib/                       # Adafruit CircuitPython libraries
└── sd/                        # SD card mount point
```

## Usage

Once configured and powered on, the display will:

1. Connect to your WiFi network
2. Fetch arrival data from the CTA Train Tracker API
3. Display scrolling arrival times for:
   - Trains heading to 95th/Dan Ryan (southbound)
   - Trains heading to Howard (northbound)
4. Refresh data every 5 seconds

## API Information

This project uses the [CTA Train Tracker API](https://www.transitchicago.com/developers/traintracker/):

- **Endpoint**: `http://lapi.transitchicago.com/api/1.0/ttarrivals.aspx`
- **Station**: Morse (mapid: 40100)
- **Format**: JSON
- **Rate Limit**: Check CTA developer documentation

## Customization

To display a different station, modify the `mapid` parameter in `main.py`:

```python
DATA_SOURCE = (
    "http://lapi.transitchicago.com/api/1.0/ttarrivals.aspx"
    f"?key={CTA_API_KEY}&max=5&mapid=YOUR_STATION_ID&outputType=JSON"
)
```

Find station IDs in the [CTA GTFS data](https://www.transitchicago.com/developers/gtfs/).

## License

Based on Adafruit example code - MIT License
