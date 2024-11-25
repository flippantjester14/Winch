from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status
from service.winch_util import WinchUtils
import time

class StandBy:
    class State(Enum):
        SB_STATE_START = auto()
        SB_STATE_WD = auto()
        SB_STATE_WU = auto()

    Functions = [
        "_start",
        "_winch_down",
        "_winch_up",
    ]

    def __init__(self, winch):
        self.winch = winch
        self.winch_down_profile = MotorConfig()
        self.winch_up_profile = MotorConfig()
        self.standby_distance = 10
        self.action = None
        self.state = StandBy.State.SB_STATE_START
        self.state_functions = {}
        WinchUtils.state_function(StandBy.State, StandBy.Functions, self.state_functions, self)

    def _set_winch_down_profile(self):
        self.winch_down_profile.accel1 = 4000
        self.winch_down_profile.speed1 = 4000
        self.winch_down_profile.decel1 = 4000
        self.winch_down_profile.dist1 = -self.standby_distance
        self.winch_down_profile.accel2 = None
        self.winch_down_profile.speed2 = 80
        self.winch_down_profile.decel2 = None
        self.winch_down_profile.dist2 = None
        self.winch_down_profile.callback = self.winch.handler.standby.cb_winch_down_distance_complete
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPositionM1_ForwardM2

    def _set_winch_up_profile(self):
        self.winch_up_profile.accel1 = None
        self.winch_up_profile.speed1 = 30
        self.winch_up_profile.decel1 = None
        self.winch_up_profile.dist1 = None
        self.winch_up_profile.accel2 = None
        self.winch_up_profile.speed2 = 80
        self.winch_up_profile.decel2 = None
        self.winch_up_profile.dist2 = None
        self.winch_up_profile.callback = self.winch.handler.standby.cb_winch_up_home_detect
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_ForwardM1_ForwardM2

    def _start(self):
        self._set_winch_down_profile()
        self._set_winch_up_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)
        self.state = StandBy.State.SB_STATE_WD
        return Status.INPROGRESS

    def _winch_down(self):
        status = self.action.execute()
        if status == Status.FAIL or status == Status.ERROR:
            print("STANDBY: Failed!")
            self.state = StandBy.State.SB_STATE_START
            return Status.COMPLETE
        elif status == Status.SUCCESS or status == Status.INPROGRESS:
            return Status.INPROGRESS
        else:
            self.action = self.winch.wu_action
            self.action.start(self.winch_up_profile)
            self.state = StandBy.State.SB_STATE_WU
            time.sleep(1)
            return Status.INPROGRESS

    def _winch_up(self):
        time.sleep(0.3)
        status = self.action.execute()
        if status == Status.FAIL or status == Status.ERROR:
            print("STANDBY: Failed!")
        elif status == Status.SUCCESS or status == Status.INPROGRESS:
            return Status.INPROGRESS
        self.state = StandBy.State.SB_STATE_START
        return Status.COMPLETE

    def standby_run(self):
        func = self.state_functions.get(self.state)
        if func:
            return func()

    def cb_winch_down_distance_complete(self):
        motor = self.winch.motor_control
        buffers = (0, 0, 0)
        while buffers[1] != 0x80:
            buffers = motor.controller.ReadBuffers(motor.address)
        print("STANDBY: distance reached")
        return Status.SUCCESS

    def cb_winch_up_home_detect(self):
        while not self.winch.is_home():
            pass
        print("Home detect")
        return Status.SUCCESS
