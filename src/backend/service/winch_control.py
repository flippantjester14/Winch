from actions.winch_down import WinchDown
from actions.winch_up import WinchUp
from hw.motor.motor_controller import MotorControl
from hw.servo import ServoControl
from hw.switch import SwitchControl
from states.state_handler import WinchStateMachine
from .winch_command import WinchCommand
import time

class Winch:
    def __init__(self):
        self.busy = False
        self.motor_control = MotorControl(self)
        self.servo_control = ServoControl(self)
        self.switch_control = SwitchControl(self)
        self.command = WinchCommand(self)
        self.handler = WinchStateMachine(self)
        self.wd_action = WinchDown(self)
        self.wu_action = WinchUp(self)
        print("WINCH: Init complete")

    def log_action(self, action):
        print(f"Logging action: {action}")
    
    '''def move_motor(self, motor, speed, distance=None):
        self.motor_control.move_motor(motor, speed, distance)'''
    
    '''def is_motor_operation_complete(self, motor):
        return self.motor_control.move_complete(motor)'''
    
    '''def lock_switch(self):
        print("Locking M1")
        self.servo_control.lock_switch()'''

    '''def open_switch(self):
        print("Releasing M1")
        self.servo_control.open_switch()'''

    def is_home(self):
        """If switch is pressed, home is detected"""
        return self.switch_control.sitch_pressed()

    def run(self):
        while True:
            self.handler.handle_state()
