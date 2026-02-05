from enum import Enum, auto
from service.winch_util import WinchUtils
from service.winch_util import Status
from hw.motor.motor_controller import MotorConfig
from hw.motor.motor_controller import MotorControl

class WinchDown:
    """Class to handle the winch down operation using a state machine."""

    class State(Enum):
        """States for the winch down operation."""
        WD_STATE_CHECK_MOTOR_START = auto()
        WD_STATE_OPEN_MOTOR_LOCK_SERVO = auto()
        WD_STATE_START_MOTOR_ROTATION = auto()
        WD_STATE_CHECK_MOTOR_COMPLETE = auto()
        WD_STATE_CLOSE_MOTOR_LOCK_SERVO = auto()

    """List of state functions corresponding to the states"""
    Functions = [
        "_check_motor_start",
        "_open_motor_lock_servo",
        "_start_motor_rotation",
        "_check_motor_complete",
        "_close_motor_lock_servo",
    ]

    def __init__(self, winch):
        self.winch = winch
        self.profile = MotorConfig()
        self.state = WinchDown.State.WD_STATE_CHECK_MOTOR_START
        self.state_functions = {}
        WinchUtils.state_function(WinchDown.State, WinchDown.Functions, self.state_functions, self)

    def start(self, profile):
        """Start the winch down operation with the provided motor profile."""
        self.profile = profile
        self.state = WinchDown.State.WD_STATE_CHECK_MOTOR_START
        print("ACTION DOWN: Starting")

    def execute(self):
        """Execute the function corresponding to the current state."""
        func = self.state_functions.get(self.state)
        if func:
            return func()
            
    def _check_motor_start(self):
        """Check if the motor has started successfully."""
        if self.winch.motor_control.motor_started_successfully():
            self.state = WinchDown.State.WD_STATE_OPEN_MOTOR_LOCK_SERVO
            print("ACTION DOWN: Motors Started successfully")
            return Status.SUCCESS
        return Status.COMPLETE

    def _open_motor_lock_servo(self):
        """Open the motor lock servo."""
        print("ACTION DOWN: Opening lock")
        self.winch.servo_control.open_switch()
        self.state = WinchDown.State.WD_STATE_START_MOTOR_ROTATION
        return Status.SUCCESS

    def _start_motor_rotation(self):
        """Start the motor rotation based on the provided profile."""
        print("ACTION DOWN: Starting motor")
        if self.profile.motor_profile(self.profile) != Status.SUCCESS:
            self.state = WinchDown.State.WD_STATE_CLOSE_MOTOR_LOCK_SERVO
        else:
            self.state = WinchDown.State.WD_STATE_CHECK_MOTOR_COMPLETE
        return Status.SUCCESS

    def _check_motor_complete(self):
        """Check if the motor rotation is complete."""
        if self.winch.motor_control.is_motor_operation_complete():
            self.state = WinchDown.State.WD_STATE_CLOSE_MOTOR_LOCK_SERVO
            print("ACTION DOWN: Rotation complete")
        return Status.INPROGRESS

    def _close_motor_lock_servo(self):
        """Close the motor lock servo."""
        self.winch.servo_control.lock_switch()
        print("ACTION DOWN: Closing motor lock")
        return Status.COMPLETE
