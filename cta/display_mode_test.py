# SPDX-License-Identifier: MIT

import board
import displayio
from adafruit_bitmap_font.bitmap_font import BitmapFont
from adafruit_display_text.label import Label

# 1) Build the red background
splash = displayio.Group()
pal = displayio.Palette(1)
pal[0] = 0xC8102E  # CTA red
bmp = displayio.Bitmap(64, 32, 1)
tile = displayio.TileGrid(bmp, pixel_shader=pal)
splash.append(tile)

# 2) Load a .bdf font you’ve verified exists in /fonts
font = BitmapFont("/fonts/Arial-16.bdf")

# 3) Create your two labels
dest1 = Label(font, text="95th/Dan Ryan", color=0xFFFFFF)
dest1.anchor_point = (0, 0)
dest1.anchored_position = (0, 0)
mins1 = Label(font, text="N/A", color=0xFFFFFF)
mins1.anchor_point = (1, 0)
mins1.anchored_position = (63, 0)

splash.append(dest1)
splash.append(mins1)

# 4) Show the splash on the *real* display
board.DISPLAY.root_group = splash

# 5) Hang forever so we never drop back to REPL
while True:
    pass
