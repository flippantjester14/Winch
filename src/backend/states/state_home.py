import time
from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status

class Home:
    """
    Handles the logic for returning the winch to its home position.

    Args:
        winch: Reference to the winch system.
        cfg: Configuration object containing home parameters.
    """
    def __init__(self, winch, cfg):
        self.winch = winch
        self._cfg = cfg
        self.home_profile = MotorConfig()
        self.action = None

    def _set_home_profile(self):
        """
        Configure the home profile with motor parameters.
        """
        self.home_profile.speed1 = self._cfg.speed_step
        self.home_profile.callback = self.winch.handler.home.cb_home_detect
        self.home_profile.motor_profile = self.winch.motor_control.motor_Forward

    def home_start(self):
        """
        Start the home operation.
        """
        self._set_home_profile()
        self.action = self.winch.wu_action
        self.action.start(self.home_profile)

    def home_run(self):
        """
        Execute the ongoing home operation.

        Returns:
            Status: The execution status of the home action.
        """
        time.sleep(0.3)
        if self.action:
            return self.action.execute()
        return Status.FAIL

    def cb_home_detect(self):
        """
        Callback function to detect if the winch has reached the home position.

        Returns:
            Status: Status.SUCCESS if home is detected, otherwise Status.FAIL.
        """
        if self.winch.is_home():
            print("HOME: Home detect")
            return Status.SUCCESS
        return Status.FAIL
