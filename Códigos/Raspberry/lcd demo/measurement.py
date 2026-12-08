"""Adquisición del QCM, calibración y conversión a espesor."""

import math
import time

from config import REFERENCE_CHANNEL, SENSOR_CHANNEL
from frequency_counter import FrequencyCounter

CALIBRATION_SAMPLES = 30
QUARTZ_DENSITY = 2648.0         # kg/m³
QUARTZ_SHEAR_MODULUS = 2.947e10  # N/m²

NTC_BETA = 3950
NTC_R25 = 100_000
SERIES_RESISTOR = 100_000
ADC_MAX = 65535


def read_temperature(adc):
    total = 0
    for _ in range(10):
        total += adc.read_u16()
        time.sleep_ms(2)

    raw = max(1, min(total // 10, ADC_MAX - 1))
    # Divisor con la resistencia fija a 3V3 y el NTC a masa.
    resistance = SERIES_RESISTOR * raw / (ADC_MAX - raw)
    inverse_kelvin = 1 / 298.15 + math.log(resistance / NTC_R25) / NTC_BETA
    return 1 / inverse_kelvin - 273.15


def thickness_nm(delta_hz, baseline_hz, density):
    # Sauerbrey da masa por unidad de área. Al dividir por la densidad
    # se obtiene el espesor sin usar el área total del sensor.
    factor = math.sqrt(QUARTZ_DENSITY * QUARTZ_SHEAR_MODULUS)
    return -factor * delta_hz * 1e9 / (2 * baseline_hz**2 * density)


class Measurement:
    def __init__(self, settings, thermistor):
        self.settings = settings
        self.thermistor = thermistor
        self.sensor = FrequencyCounter(*SENSOR_CHANNEL)
        self.reference = FrequencyCounter(*REFERENCE_CHANNEL)
        self.running = False
        self._reset()

    def _reset(self):
        self.frequency_sensor = None
        self.frequency_ref = None
        self.delta_f = 0.0
        self.thickness = 0.0
        self.temperature = None
        self.baseline = None
        self.calibration_count = 0
        self.calibration_sum = 0.0
        self.calibration_finished_at = None

    def start(self):
        self.stop()
        self._reset()
        self.dual_channel = self.settings.num_crystals == 2
        try:
            self.sensor.start()
            if self.dual_channel:
                self.reference.start()
                self.reference.arm()
            self.sensor.arm()
        except Exception:
            self.stop()
            raise
        self.running = True

    def stop(self):
        self.running = False
        self.sensor.stop()
        self.reference.stop()

    def update(self):
        if not self.running or not self.sensor.ready():
            return
        if self.dual_channel and not self.reference.ready():
            return

        self.frequency_sensor = self.sensor.read_hz()
        if self.dual_channel:
            self.frequency_ref = self.reference.read_hz()
            self.reference.arm()
        self.sensor.arm()

        if self.baseline is None and not self.dual_channel:
            self._calibrate()
            return True

        if self.baseline is None:
            self.baseline = self.frequency_sensor
        if not self.dual_channel:
            self.frequency_ref = self.baseline
        self.delta_f = self.frequency_sensor - self.frequency_ref
        self.thickness = thickness_nm(
            self.delta_f, self.baseline, self.settings.density,
        )
        if self.settings.use_temperature:
            self.temperature = read_temperature(self.thermistor)

        ref_label = "f_ref" if self.dual_channel else "f0"
        print("f={:.3f} Hz | {}={:.3f} Hz | df={:.3f} Hz | d={:.4f} nm".format(
            self.frequency_sensor, ref_label, self.frequency_ref,
            self.delta_f, self.thickness,
        ))
        return True

    def _calibrate(self):
        self.calibration_sum += self.frequency_sensor
        self.calibration_count += 1
        print("CAL {}/{} | f={:.3f} Hz".format(
            self.calibration_count, CALIBRATION_SAMPLES, self.frequency_sensor,
        ))
        if self.calibration_count == CALIBRATION_SAMPLES:
            self.baseline = self.calibration_sum / CALIBRATION_SAMPLES
            self.frequency_ref = self.baseline
            self.calibration_finished_at = time.ticks_ms()
            print("CALIBRACION COMPLETA | f0={:.3f} Hz".format(self.baseline))
