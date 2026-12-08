"""Lectura por flancos de la perilla y su pulsador."""

from time import ticks_add, ticks_diff, ticks_ms

ROTATION_DEBOUNCE_MS = 5
PRESS_DEBOUNCE_MS = 250


class RotaryEncoder:
    def __init__(self, clk, dt, switch):
        self.clk = clk
        self.dt = dt
        self.switch = switch
        self.previous_clk = clk.value()
        self.previous_switch = switch.value()
        now = ticks_ms()
        self.last_rotation = ticks_add(now, -ROTATION_DEBOUNCE_MS)
        self.last_press = ticks_add(now, -PRESS_DEBOUNCE_MS)

    def poll(self):
        now = ticks_ms()
        clk = self.clk.value()
        switch = self.switch.value()
        direction = 0
        pressed = False

        if self.previous_clk and not clk:
            if ticks_diff(now, self.last_rotation) >= ROTATION_DEBOUNCE_MS:
                direction = 1 if self.dt.value() else -1
                self.last_rotation = now

        if self.previous_switch and not switch:
            if ticks_diff(now, self.last_press) >= PRESS_DEBOUNCE_MS:
                pressed = True
                self.last_press = now

        self.previous_clk = clk
        self.previous_switch = switch
        return direction, pressed
