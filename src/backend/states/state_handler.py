
from enum import Enum, auto
from states.state_bootup import BootUp
from states.state_delivery import Delivery
from states.state_pickup import PickUp
from states.state_standby import StandBy
from states.state_terminate import Terminate
from service.winch_util import WinchUtils
from service.winch_util import Status
from service.winch_command import WinchCommand
import time

class WinchStateMachine:
    class State(Enum):
        STATE_IDLE = auto()
        STATE_MODE_STANDBY = auto()
        STATE_MODE_DELIVERY = auto()
        STATE_MODE_PICKUP = auto()
        STATE_ACTION_DELIVERY_WD = auto()
        STATE_ACTION_DELIVERY_WU = auto()
        STATE_ACTION_DELIVERY_DISTANCE = auto()

    Functions = [
        "_idle",
        "_mode_standby",
        "_mode_delivery",
        "_mode_pickup",
        "_action_delivery_wd",
        "_action_delivery_wu",
        "_action_delivery_distance",
    ]

    def __init__(self, winch):
        self.winch = winch
        self.state = WinchStateMachine.State.STATE_IDLE
        self.command = self.winch.command
        self.delivery = Delivery(winch)
        self.pickup = PickUp(winch)
        self.standby = StandBy(winch)
        self.bootup = BootUp(winch)
        self.terminate = Terminate(winch)
        self.state_functions = {}
        WinchUtils.state_function(WinchStateMachine.State, WinchStateMachine.Functions, self.state_functions, self)

    def handle_state(self):
        # Execute the current state
        if self.state in self.state_functions:
            self.state_functions[self.state]()

    def _mode_standby(self):
        self.state = WinchStateMachine.State.STATE_IDLE

    def _mode_delivery(self):
        process_command = self.command.read_command()

        if process_command == None:
            return

        if process_command == self.command.Command.CMD_ACTION_DELIVERY_WINCH_DOWN:
            print("DELIVERY: Winch down")
            self.delivery.delivery_start_wd()
            self.state = WinchStateMachine.State.STATE_ACTION_DELIVERY_WD
        
        elif process_command == self.command.Command.CMD_ACTION_DELIVERY_WINCH_UP:
            print("DELIVERY: Winch up")
            self.delivery.delivery_start_wu()
            self.state = WinchStateMachine.State.STATE_ACTION_DELIVERY_WU
        
        elif process_command == self.command.Command.CMD_ACTION_DELIVERY_WINCH_DISTANCE:
            print("DELIVERY: Winch distance")
            self.state = WinchStateMachine.State.STATE_ACTION_DELIVERY_DISTANCE
    
    def _mode_pickup(self):
        self.state = WinchStateMachine.State.STATE_IDLE

    def _action_delivery_wd(self):
        if self.delivery.delivery_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _action_delivery_wu(self):
        if self.delivery.delivery_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _action_delivery_distance(self):
        distance = self.command.read_command(2)
        if distance == None:
            return
        self.winch_distance_set(distance)
        self.state = WinchStateMachine.State.STATE_IDLE

    def _idle(self):
        process_command = self.command.read_command(1)

        if process_command == None:
            return
        
        ''' Handle main states in this statemachine '''
        if process_command == self.command.Command.CMD_MODE_STANDBY:
            print("MODE: Standby")
            self.state = WinchStateMachine.State.STATE_MODE_STANDBY
        
        elif process_command == WinchCommand.Command.CMD_MODE_DELIVERY:
            print("MODE: Delivery")
            self.state = WinchStateMachine.State.STATE_MODE_DELIVERY
        
        elif process_command == self.command.Command.CMD_MODE_PICKUP:
            print("MODE: Pickup")
            self.state = WinchStateMachine.State.STATE_MODE_PICKUP

        else:
            print(f"Command error: {process_command}")





