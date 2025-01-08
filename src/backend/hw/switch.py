import pigpio
import time
from service.winch_util import Status

class SwitchControl:
    def __init__(self, winch):
        self.winch = winch
        self.io = 27
        self.mode = pigpio.INPUT
        self.pud = pigpio.PUD_UP
        self.press_state = 1
        self.state_change = Status.FALSE
        self.state_level = 0
        self.state_change_time = time.time()
        self.switch = None
        self._start()

    def _start(self):
        self.switch = pigpio.pi()
        self.switch.set_mode(self.io, self.mode)
        self.switch.set_pull_up_down(self.io, self.pud)
        self.press_state = self.switch.read(self.io)
        self.switch.callback(self.io, pigpio.EITHER_EDGE, self._cb_switch_state_change)

    def _cb_switch_state_change(self, gpio, level, tick):
        self.state_change_time = time.time()
        self.state_level = level
        self.state_change = Status.TRUE

    def sitch_pressed(self):
        if self.state_change == Status.TRUE:
            time_now = time.time()
            if (time_now - self.state_change_time) > 0.05:
                self.press_state = self.state_level
                self.state_change = Status.FALSE
                if self.press_state:
                    self.winch.pos_calibrate()
        return self.press_state




