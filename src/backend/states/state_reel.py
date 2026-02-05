import time
from enum import Enum, auto
from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorConfig
from service.winch_util import Status
from service.winch_command import WinchCommand
import math

class Reel:
    """
    Manages the reel operations (in and out) with S-curve acceleration.

    Args:
        winch: Reference to the winch system.
    """
    def __init__(self, winch):
        self.winch = winch
        self.winch_down_profile = MotorConfig()
        self.winch_up_profile = MotorConfig()
        self.min_speed = 5
        self.max_speed = 30
        self.current_step = 0
        self.total_steps = 100
        self.k = 10  # Slope factor for the S-curve
        self.action = None

    def _set_winch_down_profile(self):
        """
        Configure the winch down profile.
        """
        self.winch_down_profile.speed1 = self.min_speed
        self.winch_down_profile.callback = self.winch.handler.reel.cb_wd_detect_button_release
        self.winch_down_profile.motor_profile = self.winch.motor_control.motor_Backward

    def _set_winch_up_profile(self):
        """
        Configure the winch up profile.
        """
        self.winch_up_profile.speed1 = self.min_speed
        self.winch_up_profile.callback = self.winch.handler.reel.cb_wu_detect_button_release
        self.winch_up_profile.motor_profile = self.winch.motor_control.motor_Forward

    def _calculate_speed(self):
        """
        Calculate the motor speed using an S-curve formula.

        Returns:
            float: Calculated motor speed.
        """
        if self.current_step >= self.total_steps:
            return self.max_speed

        self.current_step += 1

        # Normalize the current step to [0, 1]
        x = self.current_step / self.total_steps

        # S-curve formula (sigmoid)
        sigmoid = 1 / (1 + math.exp(-self.k * (x - 0.5)))

        # Scale sigmoid to the range [min_speed, max_speed]
        speed = self.min_speed + (self.max_speed - self.min_speed) * sigmoid

        return speed

    def reel_out_start(self):
        """
        Start the reel-out operation.
        """
        self._set_winch_down_profile()
        self.action = self.winch.wd_action
        self.action.start(self.winch_down_profile)
        self.step = 0

    def reel_in_start(self):
        """
        Start the reel-in operation.
        """
        self._set_winch_up_profile()
        self.action = self.winch.wu_action
        self.action.start(self.winch_up_profile)
        self.step = 0

    def reel_run(self):
        """
        Execute the ongoing reel action.

        Returns:
            Status: The execution status of the reel action.
        """
        return self.action.execute()

    def cb_wd_detect_button_release(self):
        """
        Callback for detecting button release during reel-out.

        Returns:
            Status: Status.SUCCESS if button is released, otherwise Status.FAIL.
        """
        process_command = self.winch.command.read_command()

        if process_command != None and process_command == WinchCommand.Command.CMD_ACTION_REEL_WINCH_DOWN_RELEASE:
            return Status.SUCCESS

        motor = self.winch.motor_control
        motor.controller.BackwardM1(motor.address, math.floor(self._calculate_speed()))
        time.sleep(0.5)

        return Status.FAIL

    def cb_wu_detect_button_release(self):
        """
        Callback for detecting button release during reel-in.

        Returns:
            Status: Status.SUCCESS if button is released, otherwise Status.FAIL.
        """
        process_command = self.winch.command.read_command()

        if process_command != None and process_command == WinchCommand.Command.CMD_ACTION_REEL_WINCH_UP_RELEASE:
            return Status.SUCCESS

        motor = self.winch.motor_control
        motor.controller.ForwardM1(motor.address, math.floor(self._calculate_speed()))
        time.sleep(0.5)

        return Status.FAIL
