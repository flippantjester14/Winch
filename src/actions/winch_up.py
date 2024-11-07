from enum import Enum, auto

class WinchUpSubState(Enum):
    MOVE_MOTOR_IN = auto()
    CHECK_LOCK_SWITCH_REEL_IN = auto()
    CLOSE_MOTOR_LOCK_SERVO = auto()

class WinchUp:
    def __init__(self, winch):
        self.winch = winch
        self.sub_state = WinchUpSubState.MOVE_MOTOR_IN
        self.state_functions = {
            WinchUpSubState.MOVE_MOTOR_IN: self._move_motor_in,
            WinchUpSubState.CHECK_LOCK_SWITCH_REEL_IN: self._check_lock_switch_reel_in,
            WinchUpSubState.CLOSE_MOTOR_LOCK_SERVO: self._close_motor_lock_servo,
        }

    def set_initial_sub_state(self):
        """Initialize the sub-state for the winch up action."""
        self.sub_state = WinchUpSubState.MOVE_MOTOR_IN

    def execute(self):
        """Progress through the winch up action based on the current sub-state."""
        func = self.state_functions.get(self.sub_state)
        if func:
            return func()

    def _move_motor_in(self):
        print("Reeling in motor M1...")
        self.winch.move_motor("M1", speed=-50)  # Example reeling in speed
        self.sub_state = WinchUpSubState.CHECK_LOCK_SWITCH_REEL_IN
        return False

    def _check_lock_switch_reel_in(self):
        print("Checking lock switch during reel-in...")
        if self.winch.lock_switch() == "pressed":
            self.sub_state = WinchUpSubState.CLOSE_MOTOR_LOCK_SERVO
        else:
            # If lock switch not detected, continue reeling in
            self.sub_state = WinchUpSubState.MOVE_MOTOR_IN
        return False

    def _close_motor_lock_servo(self):
        print("Closing motor lock servo...")
        self.winch.close_motor_lock_servo()
        return True
