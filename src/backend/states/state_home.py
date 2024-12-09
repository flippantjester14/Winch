import time
from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status

class Home:
    def __init__(self, winch):
        self.winch = winch
        self.home_profile = MotorConfig()
        self.action = None

    def _set_home_profile(self):
        self.home_profile.speed1 = 20
        self.home_profile.callback = self.winch.handler.home.cb_home_detect
        self.home_profile.motor_profile = self.winch.motor_control.motor_Forward

    def home_start(self):
        self._set_home_profile()
        self.action = self.winch.wu_action
        self.action.start(self.home_profile)

    def home_run(self):
        time.sleep(0.3)
        return self.action.execute()

    def cb_home_detect(self):
        if self.winch.is_home():
            print("HOME: Home detect")
            return Status.SUCCESS
        return Status.FAIL



