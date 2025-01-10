from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorControl
from hw.servo import ServoControl
from hw.switch import SwitchControl
from states.state_handler import WinchStateMachine
from service.winch_util import Status
from .winch_command import WinchCommand
from .winch_mav import WinchMavlink
import time

class Winch:
    def __init__(self):
        self.version = "v1.4"
        self.winch_pos = 0
        self.current = 0
        self.thread_length = 55
        self.motor_control = MotorControl(self)
        self.servo_control = ServoControl(self)
        self.switch_control = SwitchControl(self)
        self.command = WinchCommand(self)
        self.handler = WinchStateMachine(self)
        self.wd_action = WinchDown(self)
        self.wu_action = WinchUp(self)
        self.mav = None
        self.emergency = None
        self.emergency_event = Status.FALSE
        print(f"WINCH: Version {self.version}")

    def is_home(self):
        """If switch is pressed, home is detected"""
        return self.switch_control.sitch_pressed()

    def pos_calibrate(self, pos = 0):
        if pos:
            self.winch_pos += pos
        else:
            self.winch_pos = 0
        print(f"WINCH: position: {self.winch_pos}")

    def run(self):
        while True:
            self.handler.handle_state()
            time.sleep(0.05)
