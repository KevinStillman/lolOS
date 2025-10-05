##############################################
#  @filename   :   main.py                   #
#  @brief      :   2.7inch e-paper display   #
#  @author     :   Kevin Stillman            #
##############################################

import time
import sys
import signal
from datetime import datetime

import epd2in7                  # uses RPi.GPIO internally (via shim)
import lgpio                    # native GPIO for your buttons
from PIL import Image, ImageFont, ImageDraw

# --------- Globals used by your drawing code (safe defaults) ----------
totalLvl  = 0
xpGained  = 0
lvlGained = 0

# --------- GPIO chip and pins (BCM) ----------
CHIP = 0  # /dev/gpiochip0
button1_pin = 5
button2_pin = 6
button3_pin = 13
button4_pin = 19

# Debounce window in seconds (similar to bouncetime=200ms)
DEBOUNCE = 0.20

# lgpio state
h = None
_last_press_at = {}   # pin -> monotonic timestamp
_callbacks = []       # to keep refs alive


# ===================== Screen drawing =====================
def buildScreen(screen: str):
    epd = epd2in7.EPD()
    epd.init()

    image = Image.new('1', (epd2in7.EPD_WIDTH, epd2in7.EPD_HEIGHT), 255)
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf', 18)

    # Title
    draw.text((2, 0), f'Ciwa - {totalLvl}/2277', font=font, fill=0)

    # Section
    draw.text((15, 25), "24 Hour Gains", font=font, fill=0)
    draw.line((0, 40, 180, 40), fill=0)

    draw.text((50, 75), f"{str(xpGained)}", font=font, fill=0)
    draw.text((20, 100), "XP Acquired ", font=font, fill=0)

    draw.text((85, 150), f"{lvlGained}", font=font, fill=0)
    draw.text((10, 175), "Levels Gained", font=font, fill=0)

    if screen == "clear":
        image = Image.new('1', (epd2in7.EPD_WIDTH, epd2in7.EPD_HEIGHT), 255)

    epd.display_frame(epd.get_frame_buffer(image))
    print('Draw Executed via BuildScreen command')


# ===================== Button logic =====================
def _debounced(pin: int) -> bool:
    now = time.monotonic()
    last = _last_press_at.get(pin, 0.0)
    if (now - last) < DEBOUNCE:
        return False
    _last_press_at[pin] = now
    return True


def button_press(pin: int):
    if pin == button1_pin:
        print('Button 1 pressed! Refreshing..')
        buildScreen("osrs")

    elif pin == button2_pin:
        print('Button 2 pressed! no use yet!')

    elif pin == button3_pin:
        print('Button 3 pressed! Clearing screen..')
        buildScreen("clear")
        print('Button 3 pressed, clearing screen.')

    elif pin == button4_pin:
        print('Button 4 pressed! This is the quit button, goodbye!')
        cleanup_and_exit(0)


def _lgpio_cb_factory(pin: int):
    """Make a callback that fires on FALLING edge (pull-up to GND = press)."""
    def _cb(chip, gpio, level, tick):
        if level == 0 and _debounced(pin):   # FALLING
            button_press(pin)
    return _cb


# ===================== Setup / teardown =====================
def setup_buttons():
    global h, _callbacks
    h = lgpio.gpiochip_open(CHIP)

    # Inputs with internal pull-ups (equivalent to RPi.GPIO pull_up_down=PUD_UP)
    for pin in (button1_pin, button2_pin, button3_pin, button4_pin):
        lgpio.gpio_claim_input(h, pin, lgpio.SET_BIAS_PULL_UP)
        _last_press_at[pin] = 0.0

    # Register falling-edge callbacks
    _callbacks = [
        lgpio.callback(h, button1_pin, lgpio.FALLING_EDGE, _lgpio_cb_factory(button1_pin)),
        lgpio.callback(h, button2_pin, lgpio.FALLING_EDGE, _lgpio_cb_factory(button2_pin)),
        lgpio.callback(h, button3_pin, lgpio.FALLING_EDGE, _lgpio_cb_factory(button3_pin)),
        lgpio.callback(h, button4_pin, lgpio.FALLING_EDGE, _lgpio_cb_factory(button4_pin)),
    ]


def cleanup_and_exit(code=0):
    try:
        # cancel callbacks (optional)
        for cb in _callbacks:
            try:
                cb.cancel()
            except Exception:
                pass

        if h is not None:
            for pin in (button1_pin, button2_pin, button3_pin, button4_pin):
                try:
                    lgpio.gpio_free(h, pin)
                except Exception:
                    pass
            lgpio.gpiochip_close(h)
    finally:
        sys.exit(code)


def _sig_handler(signum, frame):
    print("\nSignal received, cleaning up...")
    cleanup_and_exit(0)


def main():
    signal.signal(signal.SIGINT, _sig_handler)
    signal.signal(signal.SIGTERM, _sig_handler)

    setup_buttons()

    # draw once at startup
    buildScreen("osrs")

    print("Ready. Press buttons 1–4 (GPIO 5,6,13,19). Ctrl+C to exit.")
    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
