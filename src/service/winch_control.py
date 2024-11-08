# from hw.motor.motor_controller import MotorControl
from ..hw.motor.motor_controller import MotorControl
from ..hw.servo import ServoControl
from ..hw.switch import SwitchControl
from ..states.state_handler import WinchStateMachine
from .winch_command import WinchCommand
import time

class Winch:
    def __init__(self):
        self.busy = False
        self.motor_control = MotorControl(self)
        self.servo_control = ServoControl()
        self.switch_control = SwitchControl()
        self.motor_control.start()
        self.servo_control.start()
        self.switch_control.start()
        self.handler = WinchStateMachine(self)
        self.command = WinchCommand()

    def log_action(self, action):
        print(f"Logging action: {action}")
    
    def move_motor(self, motor, speed, distance=None):
        self.motor_control.move_motor(motor, speed, distance)
    
    def is_motor_operation_complete(self, motor):
        return self.motor_control.move_complete(motor)
    
    def lock_switch(self):
        print("Locking M1")
        self.servo_control.lock_switch()

    def open_switch(self):
        print("Releasing M1")
        self.servo_control.open_switch()

    def home_position(self):
        """If switch is pressed, home is detected"""
        return self.switch_control.sitch_pressed()

    def run(self):
        while True:
            if self.command.current_command == self.command.Command.CMD_ACTION_DELIVERY_WINCH_DOWN:
                self.winch_down()
                self.command.current_command = None  # Reset after execution
            elif self.command.current_command == self.command.Command.CMD_ACTION_DELIVERY_WINCH_UP:
                self.winch_up()
                self.command.current_command = None
            elif self.command.current_command == self.command.Command.CMD_MODE_STANDBY:
                self.set_standby()
                self.command.current_command = None
            elif self.command.current_command == self.command.Command.CMD_MODE_DELIVERY:
                self.set_delivery_mode()
                self.command.current_command = None
            elif self.command.current_command == self.command.Command.CMD_MODE_PICKUP:
                self.set_pickup_mode()
                self.command.current_command = None
            time.sleep(0.1)  # Prevent CPU overuse

    def winch_down(self):
        # Implement the winch down logic here
        # Example: use motor control to lower the winch
        logging.info("Executing Winch Down")
        self.motor_control.lower_winch()

    def winch_up(self):
        # Implement the winch up logic here
        logging.info("Executing Winch Up")
        self.motor_control.raise_winch()

    def set_standby(self):
        # Implement logic to put the winch in standby mode
        logging.info("Setting Winch to Standby Mode")

    def set_delivery_mode(self):
        # Implement logic to set the delivery mode
        logging.info("Setting Winch to Delivery Mode")

    def set_pickup_mode(self):
        # Implement logic to set the pickup mode
        logging.info("Setting Winch to Pickup Mode")
