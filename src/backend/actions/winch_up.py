from enum import Enum, auto
from service.winch_util import WinchUtils
from service.winch_util import Status
from hw.motor.motor_controller import MotorConfig

class WinchUp:
    class State(Enum):
        WU_STATE_OPEN_MOTOR_LOCK_SERVO = auto()
        WU_STATE_START_MOTOR_ROTATION = auto()
        WU_STATE_CHECK_MOTOR_COMPLETE = auto()

    Functions = [
        "_open_motor_lock_servo",
        "_start_motor_rotation",
        "_check_motor_complete",
    ]

    def __init__(self, winch):
        self.winch = winch
        self.profile = MotorConfig()
        self.state = WinchUp.State.WU_STATE_OPEN_MOTOR_LOCK_SERVO
        self.state_functions = {}
        WinchUtils.state_function(WinchUp.State, WinchUp.Functions, self.state_functions, self)

    def start(self, profile):
        self.profile = profile
        self.state = WinchUp.State.WU_STATE_OPEN_MOTOR_LOCK_SERVO
        print("ACTION UP: Starting")

    def execute(self):
        func = self.state_functions.get(self.state)
        if func:
            return func()

    def _open_motor_lock_servo(self):
        self.winch.servo_control.open_switch()
        self.state = WinchUp.State.WU_STATE_START_MOTOR_ROTATION
        print("ACTION UP: Opening motor lock")
        return Status.SUCCESS

    def _start_motor_rotation(self):
        self.state = WinchUp.State.WU_STATE_CHECK_MOTOR_COMPLETE
        print("ACTION UP: Starting motor")
        return self.profile.motor_profile(self.profile)

    def _check_motor_complete(self):
        print("ACTION UP: Checking for complete")
        if self.winch.motor_control.is_motor_operation_complete():
            self.winch.servo_control.lock_switch()
            print("ACTION UP: Complete")
            return Status.COMPLETE
        return Status.INPROGRESS
