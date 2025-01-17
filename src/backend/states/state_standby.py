from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status
from service.winch_util import WinchUtils
import time

class StandBy:
    """
    Handles the standby operation for the winch system, managing cyclic winch down (WD)
    and winch up (WU) actions within predefined standby parameters.
    """
    class State(Enum):
        SB_STATE_WD = auto()
        SB_STATE_WU = auto()

    Functions = [
        "_winch_down",
        "_winch_up",
    ]

    def __init__(self, winch, cfg):
        """
        Initialize the StandBy class with the winch system and configuration.

        Args:
            winch: Reference to the winch system.
            cfg: Configuration object containing standby parameters.
        """
        self.winch = winch
        self._cfg = cfg
        self.winch_down_profile = MotorConfig()
        self.winch_up_profile = MotorConfig()
        self.standby_cm = self._cfg.length_cm
        self.action = None
        self.state = StandBy.State.SB_STATE_WD
        self.state_functions = {}
        WinchUtils.state_function(StandBy.State, StandBy.Functions, self.state_functions, self)

    def _set_winch_down_profile(self):
        """
        Configure the winch down profile for standby.
        """
        self.winch_down_profile.accel1 = self._cfg.wd_accel_mps
        self.winch_down_profile.speed1 = self._cfg.wd_speed_mps
        self.winch_down_profile.decel1 = self._cfg.wd_decel_mps
        self.winch_down_profile.dist1 = -self.standby_cm
        self.winch_down_profile.callback = self.winch.handler.standby.cb_standby_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def _set_winch_up_profile(self):
        """
        Configure the winch up profile for standby.
        """
        self.winch_up_profile.speed1 = self._cfg.wu_speed_step
        self.winch_up_profile.callback = self.winch.handler.standby.cb_standby_home_detect
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_Forward

    def standby_start(self):
        """
        Start the standby operation by setting profiles and initializing winch down.
        """
        self._set_winch_down_profile()
        self._set_winch_up_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)
        self.state = StandBy.State.SB_STATE_WD

    def standby_run(self):
        """
        Run the current state function of the standby operation.

        Returns:
            Status: Status of the current state's execution.
        """
        time.sleep(0.3)
        func = self.state_functions.get(self.state)
        if func:
            return func()

    def _winch_down(self):
        """
        Execute the winch down action.

        Returns:
            Status: Status.INPROGRESS until completion, then switches to winch up.
        """
        status = self.action.execute()
        if status == Status.COMPLETE:
            self.action = self.winch.wu_action
            self.action.start(self.winch_up_profile)
            self.state = StandBy.State.SB_STATE_WU
            time.sleep(1) # Allow a delay before switching states
        return Status.INPROGRESS

    def _winch_up(self):
        """
        Execute the winch up action.

        Returns:
            Status: Returns the execution status of the winch up action.
        """
        return self.action.execute()

    def cb_standby_distance_complete(self):
        """
        Callback for detecting distance completion during winch down.

        Returns:
            Status: Status.SUCCESS if the distance is achieved, otherwise Status.FAIL.
        """
        if self.winch.motor_control.motor_distance_achieved() == Status.COMPLETE:
            print("STANDBY: Distance reached")
            return Status.SUCCESS
        return Status.FAIL

    def cb_standby_home_detect(self):
        """
        Callback for detecting home position during winch up.

        Returns:
            Status: Status.SUCCESS if the home position is detected, otherwise Status.FAIL.
        """
        if self.winch.is_home():
            print("STANDBY: Home detect")
            return Status.SUCCESS
        return Status.FAIL
