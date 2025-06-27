import board, neopixel
pixels = neopixel.NeoPixel(board.NEOPIXEL, 1)
pixels[0] = (0, 10, 0)  # glow green
while True:
    pass
