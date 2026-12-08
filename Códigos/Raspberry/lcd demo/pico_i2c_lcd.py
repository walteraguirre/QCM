"""LCD HD44780 de 16×2 con adaptador I²C PCF8574."""

from time import sleep_ms

REGISTER_SELECT = 0x01
ENABLE = 0x04
BACKLIGHT = 0x08
COLUMNS = 16
ROW_ADDRESSES = (0x00, 0x40)


class I2cLcd:
    def __init__(self, i2c, address):
        self.i2c = i2c
        self.address = address
        self.rows = [None, None]
        self.i2c.writeto(address, bytes([BACKLIGHT]))

        sleep_ms(50)
        for nibble, delay_ms in ((0x30, 5), (0x30, 1), (0x30, 1), (0x20, 1)):
            self._write_nibble(nibble)
            sleep_ms(delay_ms)
        self._write_byte(0x28)  # 4 bits, 2 filas, fuente de 5×8.
        self._write_byte(0x08)  # Display apagado durante el inicio.
        self._write_byte(0x01)  # Borrar DDRAM.
        sleep_ms(5)
        self._write_byte(0x06)  # Avanzar cursor después de cada carácter.
        self._write_byte(0x0C)  # Display encendido, cursor oculto.

    def _write_nibble(self, value):
        value |= BACKLIGHT
        # Establecer datos con E bajo, pulsar E y volver a bajarlo.
        self.i2c.writeto(self.address, bytes([value, value | ENABLE, value]))

    def _write_byte(self, value, mode=0):
        self._write_nibble((value & 0xF0) | mode)
        self._write_nibble(((value & 0x0F) << 4) | mode)

    def show(self, top, bottom):
        for row, text in enumerate((top, bottom)):
            text = text[:COLUMNS]
            text += " " * (COLUMNS - len(text))
            if text == self.rows[row]:
                continue
            self._write_byte(0x80 | ROW_ADDRESSES[row])
            for char in text:
                self._write_byte(ord(char), REGISTER_SELECT)
            self.rows[row] = text
