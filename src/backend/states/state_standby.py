from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status
from service.winch_util import WinchUtils
import time

class StandBy:
    class State(Enum):
        SB_STATE_WD = auto()
        SB_STATE_WU = auto()

    Functions = [
        "_winch_down",
        "_winch_up",
    ]

    def __init__(self, winch):
        self.winch = winch
        self.winch_down_profile = MotorConfig()
        self.winch_up_profile = MotorConfig()
        self.standby_cm = 10
        self.action = None
        self.state = StandBy.State.SB_STATE_WD
        self.state_functions = {}
        WinchUtils.state_function(StandBy.State, StandBy.Functions, self.state_functions, self)

    def _set_winch_down_profile(self):
        self.winch_down_profile.accel1 = 0.25
        self.winch_down_profile.speed1 = 0.5
        self.winch_down_profile.decel1 = 0.25
        self.winch_down_profile.dist1 = -self.standby_cm
        self.winch_down_profile.callback = self.winch.handler.standby.cb_standby_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def _set_winch_up_profile(self):
        self.winch_up_profile.speed1 = 20
        self.winch_up_profile.callback = self.winch.handler.standby.cb_standby_home_detect
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_Forward

    def standby_start(self):
        self._set_winch_down_profile()
        self._set_winch_up_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)
        self.state = StandBy.State.SB_STATE_WD

    def standby_run(self):
        time.sleep(0.3)
        func = self.state_functions.get(self.state)
        if func:
            return func()

    def _winch_down(self):
        status = self.action.execute()
        if status == Status.COMPLETE:
            self.action = self.winch.wu_action
            self.action.start(self.winch_up_profile)
            self.state = StandBy.State.SB_STATE_WU
            time.sleep(1)
        return Status.INPROGRESS

    def _winch_up(self):
        return self.action.execute()

    def cb_standby_distance_complete(self):
        if self.winch.motor_control.motor_distance_achieved() == Status.COMPLETE:
            print("STANDBY: Distance reached")
            return Status.SUCCESS
        return Status.FAIL

    def cb_standby_home_detect(self):
        if self.winch.is_home():
            print("STANDBY: Home detect")
            return Status.SUCCESS
        return Status.FAIL
