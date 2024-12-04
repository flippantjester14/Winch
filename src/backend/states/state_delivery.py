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
        self.delivery_cm = 200
        self.delivery_speed = 1
        self.action = None

    def _set_winch_down_profile(self):
        self.winch_down_profile.accel1 = 0.05
        self.winch_down_profile.speed1 = self.delivery_speed
        self.winch_down_profile.decel1 = 0.075
        self.winch_down_profile.dist1 = -self.delivery_cm
        self.winch_down_profile.callback = self.winch.handler.delivery.cb_delivery_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def _set_winch_up_profile(self):
        self.winch_up_profile.accel1 = 0.05
        self.winch_up_profile.speed1 = self.delivery_speed
        self.winch_up_profile.decel1 = 0.125
        self.winch_up_profile.dist1 = self.delivery_cm
        self.winch_up_profile.callback = self.winch.handler.delivery.cb_delivery_distance_complete
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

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

    def delivery_distance_set(self, distance):
        self.delivery_cm = int(distance) + 100
        print(f"DELIVERY: Distance set = {self.delivery_cm} cm")

    def delivery_speed_set(self, speed):
        self.delivery_speed = speed
        print(f"DELIVERY: Speed set = {self.delivery_speed} m/s")

    def cb_delivery_distance_complete(self):
        motor = self.winch.motor_control
        buffers = (0, 0, 0)
        while buffers[1] != 0x80:
            buffers = motor.controller.ReadBuffers(motor.address)
            if self.action == self.winch.wu_action:
                if self.winch.is_home():
                    break
        print("DELIVERY: Distance reached")
        return Status.SUCCESS

    def cb_delivery_home_detect(self):
        while not self.winch.is_home():
            pass
        print("DELIVERY: Home detect")
        return Status.SUCCESS



