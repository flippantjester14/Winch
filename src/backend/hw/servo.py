import pigpio
import time

class ServoControl:
    def __init__(self, winch):
        self.winch = winch
        self.io = 18
        self.mode = pigpio.OUTPUT
        self.freq = 50
        self.servo = None
        self.state = 1
        self._start()

    def _start(self):
        self.servo = pigpio.pi()
        self.servo.set_mode(self.io, self.mode)
        self.servo.set_PWM_frequency(self.io, self.freq)
        self.lock_switch()

    def lock_switch(self):
        self.servo.hardware_PWM(self.io, 50, 90000)
        self.state = 1

    def open_switch(self):
        self.servo.hardware_PWM(self.io, 50, 50000)
        self.state = 0

    def switch_state(self):
        return self.state

