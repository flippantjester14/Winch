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
        self.reelout_distance = 1
        self.action = None

    def _set_winch_down_profile(self):
        self.winch_down_profile.accel1 = 500
        self.winch_down_profile.speed1 = 3000
        self.winch_down_profile.decel1 = 500
        self.winch_down_profile.dist1 = self.reelout_distance
        self.winch_down_profile.accel2 = None
        self.winch_down_profile.speed2 = 80
        self.winch_down_profile.decel2 = None
        self.winch_down_profile.dist2 = None
        self.winch_down_profile.callback = self.winch.handler.reelout.cb_reelout_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPositionM1_ForwardM2

    def reelout_start_wd(self):
        self._set_winch_down_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)

    def reelout_run(self):
        if self.action == None:
            self.reelout_start_wd()
        status = self.action.execute()
        if status == Status.FAIL or status == Status.ERROR:
            print("REELOUT: Failed!")
        elif status == Status.SUCCESS or status == Status.INPROGRESS:
            return Status.INPROGRESS
        self.action = None
        return Status.COMPLETE

    def cb_reelout_distance_complete(self):
        motor = self.winch.motor_control
        buffers = (0, 0, 0)
        while buffers[1] != 0x80:
            buffers = motor.controller.ReadBuffers(motor.address)
        print("REELOUT: distance reached")
        return Status.SUCCESS




