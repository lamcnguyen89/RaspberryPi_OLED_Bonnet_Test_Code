#!/usr/bin/env python3
"""Interactive display and button test for the Adafruit 128x64 OLED Bonnet."""

import errno
import logging
import time

import adafruit_ssd1306
import board
import busio
from digitalio import DigitalInOut, Direction, Pull
from PIL import Image, ImageDraw, ImageFont


DISPLAY_WIDTH = 128
DISPLAY_HEIGHT = 64
DISPLAY_ADDRESS = 0x3C
POLL_INTERVAL = 0.05

BUTTON_PINS = {
    "UP": 17,
    "DOWN": 22,
    "LEFT": 27,
    "RIGHT": 23,
    "CENTER": 4,
    "A": 5,
    "B": 6,
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
LOGGER = logging.getLogger("oled-bonnet-test")


def draw_screen(display, image, draw, font, buttons, tested):
    draw.rectangle((0, 0, DISPLAY_WIDTH, DISPLAY_HEIGHT), outline=0, fill=0)
    draw.text((2, 1), "OLED BONNET TEST", font=font, fill=1)
    draw.line((0, 12, DISPLAY_WIDTH - 1, 12), fill=1)

    cells = (
        ("UP", "UP", 0, 15, 30, 16),
        ("DOWN", "DN", 32, 15, 30, 16),
        ("LEFT", "LT", 64, 15, 30, 16),
        ("RIGHT", "RT", 96, 15, 30, 16),
        ("CENTER", "JOY", 2, 35, 38, 16),
        ("A", "A", 45, 35, 35, 16),
        ("B", "B", 86, 35, 35, 16),
    )
    for name, label, x, y, width, height in cells:
        active = not buttons[name].value
        was_pressed = name in tested
        draw.rectangle(
            (x, y, x + width, y + height),
            outline=1,
            fill=1 if active else 0,
        )
        color = 0 if active else 1
        draw.text((x + 2, y + 4), label, font=font, fill=color)
        draw.text((x + width - 14, y + 4), "OK" if was_pressed else "--", font=font, fill=color)

    draw.text((2, 55), f"Tested: {len(tested)}/7", font=font, fill=1)
    draw.text(
        (65, 55),
        "ALL PASS" if len(tested) == len(BUTTON_PINS) else "Press each",
        font=font,
        fill=1,
    )
    display.image(image)
    display.show()


def main():
    i2c = busio.I2C(board.SCL, board.SDA)
    display = None
    buttons = {}
    try:
        display = adafruit_ssd1306.SSD1306_I2C(
            DISPLAY_WIDTH, DISPLAY_HEIGHT, i2c, addr=DISPLAY_ADDRESS
        )

        for name, gpio in BUTTON_PINS.items():
            try:
                button = DigitalInOut(getattr(board, f"D{gpio}"))
                buttons[name] = button
                button.direction = Direction.INPUT
                button.pull = Pull.UP
            except OSError as exc:
                if exc.errno == errno.EBUSY:
                    LOGGER.error(
                        "Cannot initialize %s button: BCM GPIO%d is busy",
                        name,
                        gpio,
                    )
                raise

        image = Image.new("1", (DISPLAY_WIDTH, DISPLAY_HEIGHT))
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default()
        tested = set()
        last_states = None
        last_tested_count = -1

        LOGGER.info("OLED initialized at I2C address 0x%02x", DISPLAY_ADDRESS)
        LOGGER.info("Press each of the seven buttons once to test it")
        while True:
            states = []
            for name, button in buttons.items():
                pressed = not button.value
                states.append(pressed)
                if pressed and name not in tested:
                    tested.add(name)
                    LOGGER.info("Button detected: %s", name)
                    if len(tested) == len(BUTTON_PINS):
                        LOGGER.info("All seven buttons have been tested")

            if states != last_states or len(tested) != last_tested_count:
                draw_screen(display, image, draw, font, buttons, tested)
                last_states = states
                last_tested_count = len(tested)
            time.sleep(POLL_INTERVAL)
    finally:
        for button in buttons.values():
            button.deinit()
        if display is not None:
            display.fill(0)
            display.show()
        i2c.deinit()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        LOGGER.info("Test stopped by user")
