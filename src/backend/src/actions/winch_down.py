import time
from enum import Enum, auto

class WinchDown:
    class State(Enum):
        WD_STATE_CHECK_LOCK_SWITCH = auto()
        WD_STATE_OPEN_MOTOR_LOCK_SERVO = auto()
        WD_STATE_WAIT_BEFORE_MOVE = auto()
        WD_STATE_MOVE_MOTOR_OUT = auto()
        WD_STATE_DETECT_MOTOR_COMPLETE = auto()

    def __init__(self, winch):
        self.winch = winch
        self.state = WinchDown.State.WD_STATE_CHECK_LOCK_SWITCH
        self.state_functions = {
            WinchDown.State.WD_STATE_CHECK_LOCK_SWITCH: self._check_lock_switch,
            WinchDown.State.WD_STATE_OPEN_MOTOR_LOCK_SERVO: self._open_motor_lock_servo,
            WinchDown.State.WD_STATE_WAIT_BEFORE_MOVE: self._wait_before_move,
            WinchDown.State.WD_STATE_MOVE_MOTOR_OUT: self._move_motor_out,
            WinchDown.State.WD_STATE_DETECT_MOTOR_COMPLETE: self._detect_motor_complete,
        }

    def set_initial_sub_state(self):
        """Initialize the sub-state for the winch down action."""
        self.state = WinchDown.State.WD_STATE_CHECK_LOCK_SWITCH

    def execute(self):
        """Progress through the winch down action based on the current sub-state."""
        func = self.state_functions.get(self.state)
        if func:
            return func()

    def _check_lock_switch(self):
        print("Checking lock switch...")
        if self.winch.home_position():
            self.state = WinchDown.State.WD_STATE_OPEN_MOTOR_LOCK_SERVO
        else:
            print("Warning: Home position not detected. Proceeding anyway.")
            self.state = WinchDown.State.WD_STATE_OPEN_MOTOR_LOCK_SERVO
        return False

    def _open_motor_lock_servo(self):
        print("Opening motor lock servo...")
        self.winch.open_switch()
        self.state = WinchDown.State.WD_STATE_WAIT_BEFORE_MOVE
        return False

    def _wait_before_move(self):
        print("Waiting for 2 seconds...")
        time.sleep(2)  # Non-blocking wait might be implemented differently if needed
        self.state = WinchDown.State.WD_STATE_MOVE_MOTOR_OUT
        return False

    def _move_motor_out(self):
        print("Moving motor M1 outward...")
        self.winch.move_motor("M1", speed=50, distance=5000)
        self.state = WinchDown.State.WD_STATE_DETECT_MOTOR_COMPLETE
        return False

    def _detect_motor_complete(self):
        print("Detecting if motor has completed outward movement...")
        if self.winch.is_motor_operation_complete("M1"):
            print("WinchDown action completed...")
            return True
        return False

