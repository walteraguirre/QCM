"""Contador recíproco de frecuencia con tres máquinas PIO por canal."""

from machine import Pin
from rp2 import PIO, StateMachine, asm_pio

from config import CLOCK_HZ, GATE_CYCLES

MAX_COUNT = 0xFFFFFFFF


@asm_pio(sideset_init=PIO.OUT_HIGH)
def gate():
    pull(block)
    mov(x, osr)
    wait(0, pin, 0)
    wait(1, pin, 0)

    label("gate_loop")
    jmp(x_dec, "gate_loop").side(0)
    wait(0, pin, 0)
    wait(1, pin, 0).side(1)

    # WAIT 1 consume las señales de fin de ambos contadores.
    wait(1, irq, 4)
    wait(1, irq, 5)


@asm_pio()
def clock_count():
    mov(x, osr)
    wait(1, pin, 0)
    wait(0, pin, 0)

    label("counter")
    jmp(pin, "output")
    jmp(x_dec, "counter")

    label("output")
    mov(isr, x)
    push()
    irq(block, 4)


@asm_pio(sideset_init=PIO.OUT_HIGH)
def pulse_count():
    mov(x, osr)
    wait(1, pin, 0)
    wait(0, pin, 0).side(0)

    label("counter")
    wait(0, pin, 1)
    wait(1, pin, 1)
    jmp(pin, "output")
    jmp(x_dec, "counter")

    label("output")
    mov(isr, x).side(1)
    push()
    irq(block, 5)


class FrequencyCounter:
    def __init__(self, pio_id, input_gpio, gate_gpio, pulse_end_gpio):
        self.pio_id = pio_id
        self.input_gpio = input_gpio
        self.gate_gpio = gate_gpio
        self.pulse_end_gpio = pulse_end_gpio
        self.gate_sm = None
        self.clock_sm = None
        self.pulse_sm = None

    def start(self):
        base = self.pio_id * 4
        input_pin = Pin(self.input_gpio, Pin.IN, Pin.PULL_UP)
        gate_pin = Pin(self.gate_gpio, Pin.OUT, value=1)
        pulse_end_pin = Pin(self.pulse_end_gpio, Pin.OUT, value=1)

        try:
            self.gate_sm = StateMachine(
                base, gate, freq=CLOCK_HZ,
                in_base=input_pin, sideset_base=gate_pin,
            )
            self.clock_sm = StateMachine(
                base + 1, clock_count, freq=CLOCK_HZ,
                in_base=gate_pin, jmp_pin=pulse_end_pin,
            )
            self.pulse_sm = StateMachine(
                base + 2, pulse_count, freq=CLOCK_HZ,
                in_base=gate_pin, jmp_pin=gate_pin, sideset_base=pulse_end_pin,
            )

            # Al detener una ventana pueden quedar IRQ internas pendientes.
            self.gate_sm.exec("irq(clear, 4)")
            self.gate_sm.exec("irq(clear, 5)")
            self.clock_sm.put(MAX_COUNT)
            self.clock_sm.exec("pull()")
            self.pulse_sm.put(MAX_COUNT - 1)
            self.pulse_sm.exec("pull()")
            self.clock_sm.active(1)
            self.pulse_sm.active(1)
            self.gate_sm.active(1)
        except Exception:
            self.stop()
            raise

    def stop(self):
        for sm in (self.gate_sm, self.clock_sm, self.pulse_sm):
            if sm is not None:
                sm.active(0)
        self.gate_sm = self.clock_sm = self.pulse_sm = None

    def arm(self):
        self.gate_sm.put(GATE_CYCLES)

    def ready(self):
        return self.clock_sm.rx_fifo() > 0 and self.pulse_sm.rx_fifo() > 0

    def read_hz(self):
        # El llamador comprueba ambas FIFO antes de hacer lecturas bloqueantes.
        clock_cycles = 2 * (MAX_COUNT - self.clock_sm.get() + 1)
        pulses = MAX_COUNT - self.pulse_sm.get() + 1
        return pulses * (CLOCK_HZ / clock_cycles)
