import pigpio
import time

class SwitchControl:
    def __init__(self, winch):
        self.winch = winch
        # self.io = 17
        # All Nimbi system are configured to GPIO 27 as switch
        self.io = 27
        self.mode = pigpio.INPUT
        self.pud = pigpio.PUD_DOWN
        self.press_state = 1
        self.switch = None
        self._start()

    def _start(self):
        self.switch = pigpio.pi()
        self.switch.set_mode(self.io, self.mode)
        self.switch.set_pull_up_down(self.io, self.pud)

    def sitch_pressed(self):
        return self.switch.read(self.io) == self.press_state




