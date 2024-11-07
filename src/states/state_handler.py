from states.state_bootup import BootUp
from states.state_standby import StandBy
from states.state_delivery import Delivery
from states.state_pickup import PickUp
from states.state_terminate import Terminate
from service.winch_command import WinchCommand
import time

class WinchStateMachine:
    STATE_IDLE = "idle"
    STATE_MODE_STANDBY = "mode_standby"
    STATE_MODE_DELIVERY = "mode_delivery"
    STATE_MODE_PICKUP = "mode_pickup"
    STATE_ACTION_DELIVERY_WINCH_DOWN = "action_delivery_winch_down"
    STATE_ACTION_DELIVERY_WINCH_UP = "action_delivery_winch_up"

    def __init__(self, winch):
        self.winch = winch
        self.state = WinchStateMachine.STATE_IDLE
        self.command = WinchCommand()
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
        if command.read_command() == Command.CMD_ACTION_DELIVERY_WINCH_DOWN:
            self.state = WinchStateMachine.STATE_ACTION_DELIVERY_WINCH_DOWN
            self.delivery.start()
    
    def _mode_pickup(self):
        time.sleep(1)
        self.state = WinchStateMachine.STATE_IDLE

    def _action_delivery_winch_down(self):
        if delivery.winch_down() and command.read_command() == CMD_ACTION_DELIVERY_WINCH_UP:
            self.state = WinchStateMachine.STATE_ACTION_DELIVERY_WINCH_UP
    
    def _action_delivery_winch_up(self):
        if delivery.winch_up():
            self.state = WinchStateMachine.STATE_IDLE

    def _idle(self):
        time.sleep(0.01)

