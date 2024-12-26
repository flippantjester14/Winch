from enum import Enum, auto
from service.winch_util import WinchUtils
from service.winch_util import Status
from hw.motor.motor_controller import MotorConfig

class WinchUp:
    class State(Enum):
        WU_STATE_CHECK_MOTOR_START = auto()
        WU_STATE_OPEN_MOTOR_LOCK_SERVO = auto()
        WU_STATE_START_MOTOR_ROTATION = auto()
        WU_STATE_CHECK_MOTOR_COMPLETE = auto()
        WU_STATE_CLOSE_MOTOR_LOCK_SERVO = auto()
        WU_STATE_ERROR = auto()

    Functions = [
        "_check_motor_start",
        "_open_motor_lock_servo",
        "_start_motor_rotation",
        "_check_motor_complete",
        "_close_motor_lock_servo",
        "_error",
    ]

    def __init__(self, winch):
        self.winch = winch
        self.profile = MotorConfig()
        self.state = WinchUp.State.WU_STATE_CHECK_MOTOR_START
        self.state_functions = {}
        WinchUtils.state_function(WinchUp.State, WinchUp.Functions, self.state_functions, self)

    def start(self, profile):
        if self.winch.is_home():
            self.state = WinchUp.State.WU_STATE_ERROR
            print("ACTION UP: Error, home detected")
        else:
            self.profile = profile
            self.state = WinchUp.State.WU_STATE_CHECK_MOTOR_START
            print("ACTION UP: Starting")

    def execute(self):
        func = self.state_functions.get(self.state)
        if func:
            return func()
    
    def _check_motor_start(self):
        if self.winch.motor_control.motor_started_successfully():
            self.state = WinchUp.State.WU_STATE_OPEN_MOTOR_LOCK_SERVO
            print("Motor Start: Motors Started successfully")
            return Status.SUCCESS
         return Status.COMPLETE

    def _open_motor_lock_servo(self):
        self.winch.servo_control.open_switch()
        self.state = WinchUp.State.WU_STATE_START_MOTOR_ROTATION
        print("ACTION UP: Opening motor lock")
        return Status.SUCCESS

    def _start_motor_rotation(self):
        print("ACTION UP: Starting motor")
        if self.profile.motor_profile(self.profile) != Status.SUCCESS:
            self.state = WinchUp.State.WU_STATE_CLOSE_MOTOR_LOCK_SERVO
        else:
            self.winch.pos_calibrate(self.profile.dist1)
            self.state = WinchUp.State.WU_STATE_CHECK_MOTOR_COMPLETE
        return Status.SUCCESS

    def _check_motor_complete(self):
        if self.winch.motor_control.is_motor_operation_complete():
            self.state = WinchUp.State.WU_STATE_CLOSE_MOTOR_LOCK_SERVO
            print("ACTION UP: Rotation complete")
        return Status.INPROGRESS

    def _close_motor_lock_servo(self):
        self.winch.servo_control.lock_switch()
        print("ACTION UP: Closing motor lock")
        return Status.COMPLETE

    def _error(self):
        return Status.COMPLETE
