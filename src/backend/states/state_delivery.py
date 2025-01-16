import time
from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status

class Delivery:
    """
    Handles delivery operations for the winch system, including winch down (WD) and winch up (WU) actions.

    Args:
        winch: Reference to the winch system.
        cfg: Configuration object containing delivery parameters.
    """
    def __init__(self, winch, cfg):
        self.winch = winch
        self._cfg = cfg
        self.winch_down_profile = MotorConfig()
        self.winch_up_profile = MotorConfig()
        self.delivery_cm = self._cfg.wd_length_cm
        self.delivery_speed = self._cfg.wd_speed_mps
        self.action = None

    def _set_winch_down_profile(self):
        """
        Configure the winch down profile using delivery parameters.
        """
        self.winch_down_profile.accel1 = self._cfg.wd_accel_mps
        self.winch_down_profile.speed1 = self.delivery_speed
        self.winch_down_profile.decel1 = self._cfg.wd_decel_mps
        self.winch_down_profile.dist1 = -self.delivery_cm
        self.winch_down_profile.callback = self.winch.handler.delivery.cb_delivery_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def _set_winch_up_profile(self):
        """
        Configure the winch up profile using delivery parameters.
        """
        self.winch_up_profile.accel1 = self._cfg.wu_accel_mps
        self.winch_up_profile.speed1 = self.delivery_speed
        self.winch_up_profile.decel1 = self._cfg.wu_decel_mps
        self.winch_up_profile.dist1 = -self.winch.winch_pos
        self.winch_up_profile.callback = self.winch.handler.delivery.cb_delivery_distance_complete_or_home_detect
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def delivery_start_wd(self):
        """
        Start the winch down action.
        """
        self._set_winch_down_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)

    def delivery_start_wu(self):
        """
        Start the winch up action.
        """
        self._set_winch_up_profile()
        self.action = self.winch.wu_action
        self.action.start(self.winch_up_profile)

    def delivery_run(self):
        """
        Execute the current action.

        Returns:
            Status: Status of the action execution.
        """
        if self.action:
            return self.action.execute()

        return Status.FAIL

    def delivery_distance_set(self, distance):
        """
        Set the delivery distance.

        Args:
            distance (int): Distance in centimeters.
        """
        self.delivery_cm = int(distance) + self._cfg.additional_len_cm
        print(f"DELIVERY: Distance set = {self.delivery_cm} cm")

    def delivery_speed_set(self, speed):
        """
        Set the delivery speed.

        Args:
            speed (float): Speed in meters per second.
        """
        self.delivery_speed = speed
        print(f"DELIVERY: Speed set = {self.delivery_speed} m/s")

    def cb_delivery_distance_complete(self):
        """
        Callback for delivery distance completion.

        Returns:
            Status: Status.SUCCESS if complete, otherwise Status.FAIL.
        """
        if self.winch.motor_control.motor_distance_achieved() == Status.COMPLETE:
            print("DELIVERY: Distance reached")
            return Status.SUCCESS
        return Status.FAIL

    def cb_delivery_distance_complete_or_home_detect(self):
        """
        Callback for delivery distance completion or home detection.

        Returns:
            Status: Status.SUCCESS if complete or home detected, otherwise Status.FAIL.
        """
        if self.winch.motor_control.motor_distance_achieved() == Status.COMPLETE:
            print("DELIVERY: Distance reached")
            return Status.SUCCESS
        if self.winch.is_home():
            print("DELIVERY: Home detect")
            return Status.SUCCESS
        return Status.FAIL



