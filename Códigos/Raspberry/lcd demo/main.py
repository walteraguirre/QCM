"""Punto de entrada del monitor QCM en la Raspberry Pi Pico."""

from time import sleep_ms

from machine import ADC, I2C, Pin

import config
from encoder import RotaryEncoder
from measurement import Measurement
from menu import Menu
from pico_i2c_lcd import I2cLcd


def main():
    settings = config.Settings()
    i2c = I2C(
        0, sda=Pin(config.LCD_SDA), scl=Pin(config.LCD_SCL),
        freq=config.LCD_I2C_HZ,
    )
    lcd = I2cLcd(i2c, config.LCD_ADDRESS)
    measurement = Measurement(settings, ADC(config.THERMISTOR_PIN))
    menu = Menu(lcd, settings, measurement)

    lcd.show("  QCM MONITOR", "  Iniciando...")
    sleep_ms(1500)
    encoder = RotaryEncoder(
        Pin(config.ENCODER_CLK, Pin.IN, Pin.PULL_UP),
        Pin(config.ENCODER_DT, Pin.IN, Pin.PULL_UP),
        Pin(config.ENCODER_SW, Pin.IN, Pin.PULL_UP),
    )
    menu.render()

    try:
        while True:
            direction, pressed = encoder.poll()
            if direction:
                menu.rotate(direction)
            if pressed:
                menu.press()
            if direction or pressed:
                menu.render()

            menu.refresh_measurement(measurement.update())
            sleep_ms(1)
    finally:
        measurement.stop()


if __name__ == "__main__":
    main()
