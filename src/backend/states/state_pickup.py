from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status

class PickUp:
    def __init__(self, winch):
        self.winch = winch
        self.winch_down_profile = MotorConfig()
        self.winch_up_profile = MotorConfig()
        self.pickup_cm = 100
        self.action = None

    def _set_winch_down_profile(self):
        self.winch_down_profile.accel1 = 0.05
        self.winch_down_profile.speed1 = 0.75
        self.winch_down_profile.decel1 = 0.075
        self.winch_down_profile.dist1 = -self.pickup_cm
        self.winch_down_profile.callback = self.winch.handler.pickup.cb_pickup_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def _set_winch_up_profile(self):
        self.winch_up_profile.accel1 = 0.05
        self.winch_up_profile.speed1 = 0.5
        self.winch_up_profile.decel1 = 0.125
        self.winch_up_profile.dist1 = self.pickup_cm
        self.winch_up_profile.callback = self.winch.handler.delivery.cb_pickup_distance_complete
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def pickup_start_wd(self):
        self._set_winch_down_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)

    def pickup_start_wu(self):
        self._set_winch_up_profile()
        self.action = self.winch.wu_action
        self.action.start(self.winch_up_profile)

    def pickup_run(self):
        status = self.action.execute()
        if status == Status.FAIL or status == Status.ERROR:
            print("PICKUP: Failed!")
        elif status == Status.SUCCESS or status == Status.INPROGRESS:
            return Status.INPROGRESS
        return Status.COMPLETE

    def pickup_distance_set(self, distance):
        self.pickup_cm = int(distance)
        print(f"PICKUP: Distance set = {self.pickup_cm}")

    def cb_pickup_distance_complete(self):
        motor = self.winch.motor_control
        buffers = (0, 0, 0)
        while buffers[1] != 0x80:
            buffers = motor.controller.ReadBuffers(motor.address)
            if self.action == self.winch.wu_action:
                if self.winch.is_home():
                    break
        print("PICKUP: Distance reached")
        return Status.SUCCESS

    def cb_winch_up_home_detect(self):
        while not self.winch.is_home():
            pass
        print("PICKUP: Home detect")
        return Status.SUCCESS
