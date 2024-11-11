
from ..states.state_delivery import Delivery
from ..service.winch_command import WinchCommand
import time

class WinchStateMachine:
    STATE_IDLE = "idle"
    STATE_MODE_STANDBY = "mode_standby"
    STATE_MODE_DELIVERY = "mode_delivery"
    STATE_MODE_PICKUP = "mode_pickup"
    STATE_ACTION_DELIVERY_WINCH_DOWN = "action_delivery_winch_down"
    STATE_ACTION_DELIVERY_WINCH_UP = "action_delivery_winch_up"

    def __init__(self, winch, command):
        self.winch = winch
        self.state = WinchStateMachine.STATE_IDLE
        self.command = command
        self.delivery = Delivery(winch)
        self.state_functions = {
            WinchStateMachine.STATE_IDLE: self._idle,
            WinchStateMachine.STATE_MODE_STANDBY: self._mode_standby,
            WinchStateMachine.STATE_MODE_DELIVERY: self._mode_delivery,
            WinchStateMachine.STATE_MODE_PICKUP: self._mode_pickup,
            WinchStateMachine.STATE_ACTION_DELIVERY_WINCH_DOWN: self._action_delivery_winch_down,
            WinchStateMachine.STATE_ACTION_DELIVERY_WINCH_UP: self._action_delivery_winch_up,
        }

    def handle_state(self):
        # Execute the current state
        if self.state in self.state_functions:
            self.state_functions[self.state]()
        else:
            print("Invalid state or state machine has ended.")

    def _mode_standby(self):
        time.sleep(1)
        self.state = WinchStateMachine.STATE_IDLE

    def _mode_delivery(self):
        if self.command.read_command() == self.command.Command.CMD_ACTION_DELIVERY_WINCH_DOWN:
            print("Mode: Delivery. Action: Winch down")
            self.state = WinchStateMachine.STATE_ACTION_DELIVERY_WINCH_DOWN
            self.delivery.start()
    
    def _mode_pickup(self):
        time.sleep(1)
        self.state = WinchStateMachine.STATE_IDLE

    def _action_delivery_winch_down(self):
        if self.delivery.winch_down():
            self.state = WinchStateMachine.STATE_ACTION_DELIVERY_WINCH_UP
    
    def _action_delivery_winch_up(self):
        if self.command.read_command() == self.command.Command.CMD_ACTION_DELIVERY_WINCH_UP:
            print("Mode: Delivery. Action: Winch up")
            if self.delivery.winch_up():
                print("Mode: Delivery completed")
                self.state = WinchStateMachine.STATE_IDLE

    def _idle(self):
        process_command = self.command.read_command()

        ''' Handle main only states in this statemachine '''
        if process_command == self.command.Command.CMD_MODE_STANDBY:
            print("Mode: Standby")
            self.state = WinchStateMachine.STATE_MODE_STANDBY
        elif process_command == self.command.Command.CMD_MODE_DELIVERY:
            print("Mode: Delivery")
            self.state = WinchStateMachine.STATE_MODE_DELIVERY
        elif process_command == self.command.Command.CMD_MODE_PICKUP:
            print("Mode: Pickup")
            self.state = WinchStateMachine.STATE_MODE_PICKUP
        elif process_command != self.command.Command.CMD_IDLE:
            print(f"Error: {process_command}")
        else:
            #print(f"CMD STATE: {process_command}")
            time.sleep(0.1)
        #print(f"process_cmd {process_command}")



