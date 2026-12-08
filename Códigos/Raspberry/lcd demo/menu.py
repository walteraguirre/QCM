"""Navegación con el encoder y contenido del LCD."""

from time import ticks_diff, ticks_ms

from measurement import CALIBRATION_SAMPLES

SETTINGS_OPTIONS = ("Densidad", "Area sensor", "Cristales", "Temperatura", "Volver")
CALIBRATION_NOTICE_MS = 1000


class Menu:
    def __init__(self, lcd, settings, measurement):
        self.lcd = lcd
        self.settings = settings
        self.measurement = measurement
        self.screen = "main"
        self.main_index = 0
        self.settings_index = 0
        self.measurement_page = 0
        self.calibration_notice_expired = False
        self.showing_calibration_result = False

    def rotate(self, direction):
        if self.screen == "main":
            self.main_index = (self.main_index + direction) % 2
        elif self.screen == "settings":
            self.settings_index = (self.settings_index + direction) % len(SETTINGS_OPTIONS)
        elif self.screen == "measurement":
            self.measurement_page = (self.measurement_page + direction) % 3
        else:
            self._edit_setting(direction)

    def _edit_setting(self, direction):
        settings = self.settings
        if self.settings_index == 0:
            settings.density = max(100, min(25_000, settings.density + direction * 10))
        elif self.settings_index == 1:
            settings.sensor_area = max(1e-6, min(1.0, settings.sensor_area + direction * 1e-6))
        elif self.settings_index == 2:
            settings.num_crystals = 3 - settings.num_crystals
        elif self.settings_index == 3:
            settings.use_temperature = not settings.use_temperature

    def press(self):
        if self.screen == "main":
            if self.main_index == 0:
                self.measurement.start()
                self.measurement_page = 0
                self.calibration_notice_expired = False
                self.screen = "measurement"
            else:
                self.screen = "settings"
        elif self.screen == "settings":
            self.screen = "main" if self.settings_index == len(SETTINGS_OPTIONS) - 1 else "edit"
        elif self.screen == "edit":
            self.screen = "settings"
        elif self.screen == "measurement":
            self.measurement.stop()
            self.screen = "main"

    def refresh_measurement(self, new_sample):
        if self.screen != "measurement":
            return
        if new_sample or (self.showing_calibration_result and not self._calibration_notice()):
            self.render()

    def _calibration_notice(self):
        finished = self.measurement.calibration_finished_at
        if finished is None or self.calibration_notice_expired:
            return False
        if ticks_diff(ticks_ms(), finished) >= CALIBRATION_NOTICE_MS:
            self.calibration_notice_expired = True
            return False
        return True

    def render(self):
        self.showing_calibration_result = False
        if self.screen == "main":
            if self.main_index == 0:
                self.lcd.show("> Medicion", "  Configuracion")
            else:
                self.lcd.show("  Medicion", "> Configuracion")
        elif self.screen == "settings":
            index = self.settings_index
            next_option = SETTINGS_OPTIONS[index + 1] if index + 1 < len(SETTINGS_OPTIONS) else ""
            self.lcd.show("> " + SETTINGS_OPTIONS[index], "  " + next_option)
        elif self.screen == "edit":
            self._show_setting()
        elif self.screen == "measurement":
            self._show_measurement()

    def _show_setting(self):
        settings = self.settings
        index = self.settings_index
        if index == 0:
            value = "{} kg/m3".format(settings.density)
        elif index == 1:
            value = "{:.3e} m2".format(settings.sensor_area)
        elif index == 2:
            value = "1 cristal" if settings.num_crystals == 1 else "2 cristales"
        else:
            value = "Activada" if settings.use_temperature else "Desactivada"
        self.lcd.show(SETTINGS_OPTIONS[index] + ":", "> " + value)

    def _show_measurement(self):
        measurement = self.measurement
        if measurement.baseline is None:
            if measurement.dual_channel:
                self.lcd.show("Midiendo...", "Esperando datos")
            else:
                self.lcd.show("Calibrando...", "Muestra {}/{}".format(
                    measurement.calibration_count, CALIBRATION_SAMPLES,
                ))
        elif self._calibration_notice():
            self.showing_calibration_result = True
            self.lcd.show("Calibracion OK", "f0:{:.0f} Hz".format(measurement.baseline))
        elif self.measurement_page == 0:
            self.lcd.show(
                "df: {:+.2f} Hz".format(measurement.delta_f),
                "d:  {:.3f} nm".format(measurement.thickness),
            )
        elif self.measurement_page == 1:
            if not self.settings.use_temperature:
                temperature_text = "T: desactivada"
            elif measurement.temperature is None:
                temperature_text = "T: -- C"
            else:
                temperature_text = "T: {:.1f} C".format(measurement.temperature)
            self.lcd.show("f: {:.0f} Hz".format(measurement.frequency_sensor), temperature_text)
        else:
            mode = "1 cristal" if self.settings.num_crystals == 1 else "2 cristales"
            self.lcd.show("Modo: " + mode, "rho: {} kg/m3".format(self.settings.density))
