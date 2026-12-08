"""Pines GP de la Pico y configuración inicial del monitor."""

LCD_SDA = 20
LCD_SCL = 21
LCD_ADDRESS = 0x27
LCD_I2C_HZ = 100_000  # Límite del PCF8574.

ENCODER_CLK = 18
ENCODER_DT = 16
ENCODER_SW = 17

# Cada canal usa (bloque PIO, entrada, compuerta, fin de pulsos).
# La entrada de frecuencia debe estar en el GP siguiente a la compuerta.
SENSOR_CHANNEL = (0, 15, 14, 13)
REFERENCE_CHANNEL = (1, 10, 9, 8)
THERMISTOR_PIN = 26
CLOCK_HZ = 125_000_000
GATE_CYCLES = CLOCK_HZ


class Settings:
    def __init__(self):
        self.density = 2700           # kg/m³
        self.sensor_area = 1.327e-4   # m²
        self.num_crystals = 1
        self.use_temperature = True
