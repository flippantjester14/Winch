import time
from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp

class Delivery:
    def __init__(self, winch):
        self.winch = winch
        self.action_down = WinchDown(winch)
        self.action_up = WinchUp(winch)
    
    def start(self):
        """Set the initial sub-state for Delivery."""
        action_down.set_initial_sub_state()
        action_up.set_initial_sub_state()

    def winch_down(self):
        return action_down.execute()

    def winch_up(self):
        return action_up.execute()










    def execute(self):
        """Execute the current sub-state's function."""
        func = self.state_functions.get(self.sub_state)
        if func:
            func()
        return sub_state == DeliverySubState.IDLE

    def _idle_state(self):
        return self

    def _check_lock_switch(self):
        print("Checking lock switch...")
        if self.winch.home_position():
            self.sub_state = DeliverySubState.OPEN_MOTOR_LOCK_SERVO
        else:
            print("Warning: Home pos not detected. Proceeding anyway.")
            self.sub_state = DeliverySubState.OPEN_MOTOR_LOCK_SERVO
        return self

    def _open_motor_lock_servo(self):
        print("Opening motor lock servo...")
        self.winch.open_switch()
        self.sub_state = DeliverySubState.WAIT_BEFORE_MOVE
        return self

    def _wait_before_move(self):
        print("Waiting for 2 second...")
        time.sleep(2)
        self.sub_state = DeliverySubState.MOVE_MOTOR_OUT
        return self

    def _move_motor_out(self):
        print("Moving motor M1 outward...")
        self.winch.move_motor("M1", speed=50, distance=100)  # Example speed and distance
        self.sub_state = DeliverySubState.DETECT_MOTOR_COMPLETE
        return self

    def _detect_motor_complete(self):
        print("Detecting if motor has completed outward movement...")
        if self.winch.is_motor_operation_complete("M1"):  # Checks if M1 has completed its movement
            self.sub_state = DeliverySubState.WAIT_FOR_DROP
        return self

    def _wait_for_package_drop(self):
        print("Waiting for package drop confirmation...")
        if self.winch.detect_package_drop():
            self.sub_state = DeliverySubState.MOVE_MOTOR_IN
        return self

    def _move_motor_in(self):
        print("Reeling in motor M1...")
        self.winch.move_motor("M1", speed=-50)  # Example reeling in speed
        self.sub_state = DeliverySubState.CHECK_LOCK_SWITCH_REEL_IN
        return self

    def _check_lock_switch_reel_in(self):
        print("Checking lock switch during reel-in...")
        if self.winch.lock_switch() == "pressed":
            self.sub_state = DeliverySubState.CLOSE_MOTOR_LOCK_SERVO
        else:
            # If lock switch not detected, keep reeling in
            self.sub_state = DeliverySubState.MOVE_MOTOR_IN
        return self

    def _close_motor_lock_servo(self):
        print("Closing motor lock servo...")
        self.winch.close_motor_lock_servo()
        self.sub_state = DeliverySubState.COMPLETED
        return self

    def _complete(self):
        print("Delivery completed. Transitioning to standby.")
        return StandBy(self.winch)  # Transition to standby after completion

    def is_package_dropped(self):
        # Placeholder for checking if package is dropped
        return True  # Replace with actual condition

    def is_reeling_in_complete(self):
        # Placeholder for checking if reeling in is complete
        return True  # Replace with actual condition
    
    def _motor_complete_cb(self):
        self.motor_complete = True
        print("motor complete")
