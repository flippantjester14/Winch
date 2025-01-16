from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorControl
from hw.servo import ServoControl
from hw.switch import SwitchControl
from states.state_handler import WinchStateMachine
from service.winch_util import Status
from .winch_config import Config
from .winch_command import WinchCommand
from .winch_mav import WinchMavlink
import time

class Winch:
    """
    Central controller for the winch system. Manages hardware components and state logic.

    Args:
        cfg (Config): Configuration object for the winch system.
    """
    def __init__(self, cfg: Config) -> None:
        self._cfg = cfg
        self.version = "v2.2"
        self.winch_pos = 0
        self.current = 0
        self.thread_length = self._cfg.winch.length_cm

        # Initialize components
        self.motor_control = MotorControl(self, self._cfg.motor_control, self._cfg.m1_motor, self._cfg.m2_motor)
        self.servo_control = ServoControl(self, self._cfg.servo)
        self.switch_control = SwitchControl(self, self._cfg.switch)
        self.command = WinchCommand(self, self._cfg.command_buffer)
        self.handler = WinchStateMachine(self, cfg)
        self.wd_action = WinchDown(self)
        self.wu_action = WinchUp(self)
        self.mav = None
        self.emergency = None
        self.emergency_event = Status.FALSE
        print(f"WINCH: Version {self.version}")

    def is_home(self):
        """
        Check if the winch is at the home position.

        Returns:
            bool: True if the home position is detected, False otherwise.
        """
        return self.switch_control.sitch_pressed()

    def pos_calibrate(self):
        """
        Calibrate the winch position to the home position.
        """
        self.winch_pos = 0
        self.motor_control.reset_encoder()
        print(f"WINCH: position: {self.winch_pos}")

    def run(self):
        """
        Main execution loop for the winch system.
        Handles state transitions and periodic updates.
        """
        try:
            while True:
                self.handler.handle_state()
                time.sleep(0.05)  # Prevent excessive CPU usage
        except KeyboardInterrupt:
            print("WINCH: Execution interrupted by user.")
        except Exception as e:
            print(f"WINCH: Unexpected error occurred: {e}")
        finally:
            print("WINCH: Shutting down.")
