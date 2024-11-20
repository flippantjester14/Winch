import time
from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status

class Delivery:
    def __init__(self, winch):
        self.winch = winch
        self.winch_down_profile = MotorConfig()
        self.winch_up_profile = MotorConfig()
        self.delivery_distance = 1
        self.action = None
        self.action_down = WinchDown(winch)
        self.action_up = WinchUp(winch)

    def _set_winch_down_profile(self):
        self.winch_down_profile.accel1 = 200
        self.winch_down_profile.speed1 = 3000
        self.winch_down_profile.decel1 = 300
        self.winch_down_profile.dist1 = self.delivery_distance
        self.winch_down_profile.accel2 = None
        self.winch_down_profile.speed2 = 80
        self.winch_down_profile.decel2 = None
        self.winch_down_profile.dist2 = None
        self.winch_down_profile.callback = self.winch.handler.delivery.cb_winch_down_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPositionM1_ForwardM2

    def _set_winch_up_profile(self):
        self.winch_up_profile.accel1 = None
        self.winch_up_profile.speed1 = 50
        self.winch_up_profile.decel1 = None
        self.winch_up_profile.dist1 = None
        self.winch_up_profile.accel2 = None
        self.winch_up_profile.speed2 = 80
        self.winch_up_profile.decel2 = None
        self.winch_up_profile.dist2 = None
        self.winch_up_profile.callback = self.winch.handler.delivery.cb_winch_up_home_detect
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_ForwardM1_ForwardM2

    def delivery_start_wd(self):
        self._set_winch_down_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)

    def delivery_start_wu(self):
        self._set_winch_up_profile()
        self.action = self.winch.wu_action
        self.action.start(self.winch_up_profile)

    def delivery_run(self):
        status = self.action.execute()
        if status == Status.FAIL or status == Status.ERROR:
            print("DELIVERY: Failed!")
        elif status == Status.SUCCESS or status == Status.INPROGRESS:
            return Status.INPROGRESS
        return Status.COMPLETE

    def winch_speed_set(self, speed):
        self.delivery_speed = speed
        print(f"DELIVERY: Speed set = {self.delivery_speed}")

    def winch_distance_set(self, distance):
        self.delivery_distance = distance[0] << 8 | distance
        print(f"DELIVERY: Distance set = {self.delivery_distance}")

    def cb_winch_down_distance_complete(self):
        motor = self.winch.motor_control
        buffers = (0, 0, 0)
        while buffers[1] != 0x80:
            buffers = motor.controller.ReadBuffers(motor.address)
        return Status.SUCCESS

    def cb_winch_up_home_detect(self):
        while not self.winch.is_home():
            pass
        print("Home detect")
        return Status.SUCCESS



