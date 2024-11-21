from enum import Enum, auto
from service.winch_util import WinchUtils
from service.winch_util import Status
from hw.motor.motor_controller import MotorConfig
from hw.motor.motor_controller import MotorControl

class WinchDown:
    class State(Enum):
        WD_STATE_CHECK_LOCK_SWITCH = auto()
        WD_STATE_OPEN_MOTOR_LOCK_SERVO = auto()
        WD_STATE_START_MOTOR_ROTATION = auto()
        WD_STATE_CHECK_MOTOR_COMPLETE = auto()

    Functions = [
        "_check_lock_switch",
        "_open_motor_lock_servo",
        "_start_motor_rotation",
        "_check_motor_complete",
    ]

    def __init__(self, winch):
        self.winch = winch
        self.profile = MotorConfig()
        self.state = WinchDown.State.WD_STATE_CHECK_LOCK_SWITCH
        self.state_functions = {}
        WinchUtils.state_function(WinchDown.State, WinchDown.Functions, self.state_functions, self)

    def start(self, profile):
        self.profile = profile
        self.state = WinchDown.State.WD_STATE_CHECK_LOCK_SWITCH
        print("ACTION DOWN: Starting")

    def execute(self):
        func = self.state_functions.get(self.state)
        if func:
            return func()

    def _check_lock_switch(self):
        if not self.winch.is_home():
            print("WINCH DOWN: Warning: Home position not detected. Proceeding anyway.")
        self.state = WinchDown.State.WD_STATE_OPEN_MOTOR_LOCK_SERVO
        return Status.SUCCESS

    def _open_motor_lock_servo(self):
        print("ACTION DOWN: Opening lock")
        self.winch.servo_control.open_switch()
        self.state = WinchDown.State.WD_STATE_START_MOTOR_ROTATION
        return Status.SUCCESS

    def _start_motor_rotation(self):
        print("ACTION DOWN: Starting motor")
        self.state = WinchDown.State.WD_STATE_CHECK_MOTOR_COMPLETE
        return self.profile.motor_profile(self.profile)

    def _check_motor_complete(self):
        print("ACTION DOWN: Checking complete")
        if self.winch.motor_control.is_motor_operation_complete():
            print("ACTION DOWN: Completed")
            self.winch.servo_control.lock_switch()
            return Status.COMPLETE
        return Status.INPROGRESS





