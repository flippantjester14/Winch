from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status

class PickUp:
    """
    Handles pickup operations for the winch system, including winch down (WD) and winch up (WU) actions.

    Args:
        winch: Reference to the winch system.
        cfg: Configuration object containing pickup parameters.
    """
    def __init__(self, winch, cfg):
        self.winch = winch
        self._cfg = cfg
        self.winch_down_profile = MotorConfig()
        self.winch_up_profile = MotorConfig()
        self.pickup_cm = self._cfg.wd_length_cm
        self.action = None

    def _set_winch_down_profile(self):
        """
        Configure the winch down profile for pickup.
        """
        self.winch_down_profile.accel1 = self._cfg.wd_accel_mps
        self.winch_down_profile.speed1 = self._cfg.wd_speed_mps
        self.winch_down_profile.decel1 = self._cfg.wd_decel_mps
        self.winch_down_profile.dist1 = -self.pickup_cm
        self.winch_down_profile.callback = self.winch.handler.pickup.cb_pickup_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def _set_winch_up_profile(self):
        """
        Configure the winch up profile for pickup.
        """
        self.winch_up_profile.accel1 = self._cfg.wu_accel_mps
        self.winch_up_profile.speed1 = self._cfg.wu_speed_mps
        self.winch_up_profile.decel1 = self._cfg.wu_decel_mps
        self.winch_up_profile.dist1 = -self.winch.winch_pos + 10
        self.winch_up_profile.callback = self.winch.handler.pickup.cb_pickup_distance_complete_or_home_detect
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def pickup_start_wd(self):
        """
        Start the winch down action for pickup.
        """
        self._set_winch_down_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)

    def pickup_start_wu(self):
        """
        Start the winch up action for pickup.
        """
        self._set_winch_up_profile()
        self.action = self.winch.wu_action
        self.action.start(self.winch_up_profile)

    def pickup_run(self):
        """
        Execute the ongoing pickup action.

        Returns:
            Status: The execution status of the pickup action.
        """
        if self.action:
            return self.action.execute()
        return Status.FAIL

    def pickup_distance_set(self, distance):
        """
        Set the pickup distance.

        Args:
            distance (int): Distance in centimeters.
        """
        self.pickup_cm = int(distance) + self._cfg.additional_len_cm
        print(f"PICKUP: Distance set = {self.pickup_cm}")

    def cb_pickup_distance_complete(self):
        """
        Callback for pickup distance completion.

        Returns:
            Status: Status.SUCCESS if complete, otherwise Status.FAIL.
        """
        if self.winch.motor_control.motor_distance_achieved() == Status.COMPLETE:
            print("PICKUP: Distance reached")
            return Status.SUCCESS
        return Status.FAIL

    def cb_pickup_distance_complete_or_home_detect(self):
        """
        Callback for pickup distance completion or home detection.

        Returns:
            Status: Status.SUCCESS if complete or home detected, otherwise Status.FAIL.
        """
        if self.winch.motor_control.motor_distance_achieved() == Status.COMPLETE:
            print("PICKUP: Distance reached")
            return Status.SUCCESS
        if self.winch.is_home():
            print("PICKUP: Home detect")
            return Status.SUCCESS
        return Status.FAIL
