import time
from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status

class Reel:
    def __init__(self, winch):
        self.winch = winch
        self.winch_down_profile = MotorConfig()
        self.winch_up_profile = MotorConfig()
        self.reel_cm = 3200
        self.action = None

    def _set_winch_down_profile(self):
        self.winch_down_profile.speed1 = 2
        self.winch_down_profile.dist1 = -self.reel_cm
        self.winch_down_profile.callback = self.winch.handler.reel.cb_reel_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedDistance

    def _set_winch_up_profile(self):
        self.winch_up_profile.accel1 = 0.05
        self.winch_up_profile.speed1 = 0.5
        self.winch_up_profile.decel1 = 0.125
        self.winch_up_profile.dist1 = self.reel_cm
        self.winch_up_profile.callback = self.winch.handler.reel.cb_reel_distance_complete
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def reel_out_start(self):
        self._set_winch_down_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)

    def reel_in_start(self):
        self._set_winch_up_profile()
        self.action = self.winch.wu_action
        self.action.start(self.winch_up_profile)

    def reel_run(self):
        status = self.action.execute()
        if status == Status.FAIL or status == Status.ERROR:
            print("REEL: Failed!")
        elif status == Status.SUCCESS or status == Status.INPROGRESS:
            return Status.INPROGRESS
        return Status.COMPLETE

    def reel_distance_set(self, distance):
        self.reel_cm = int(distance)
        print(f"REEL: Distance set = {self.reel_cm}")

    def cb_reel_distance_complete(self):
        motor = self.winch.motor_control
        buffers = (0, 0, 0)
        while buffers[1] != 0x80:
            buffers = motor.controller.ReadBuffers(motor.address)
        print("REEL: Distance reached")
        return Status.SUCCESS

    def cb_reel_home_detect(self):
        while not self.winch.is_home():
            pass
        print("REEL: Home detect")
        return Status.SUCCESS



