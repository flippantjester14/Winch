
from enum import Enum, auto
from states.state_bootup import BootUp
from states.state_delivery import Delivery
from states.state_pickup import PickUp
from states.state_standby import StandBy
from states.state_home import Home
from states.state_reel import Reel
from states.state_terminate import Terminate
from service.winch_util import WinchUtils
from service.winch_util import Status
from service.winch_command import WinchCommand
import time

class WinchStateMachine:
    """
    State-machine implementation for handling winch operations.

    Args:
        winch: Reference to the winch system.
        cfg: Configuration object containing parameters for states and actions.
    """
    class State(Enum):
        STATE_IDLE = auto()
        STATE_MODE_EMERGENCY = auto()
        STATE_MODE_DELIVERY = auto()
        STATE_MODE_PICKUP = auto()
        STATE_MODE_STANDBY = auto()
        STATE_MODE_REEL = auto()
        STATE_MODE_HOME = auto()
        STATE_ACTION_DELIVERY_WD = auto()
        STATE_ACTION_DELIVERY_WU = auto()
        STATE_ACTION_DELIVERY_DISTANCE = auto()
        STATE_ACTION_DELIVERY_SPEED = auto()
        STATE_ACTION_PICKUP_WD = auto()
        STATE_ACTION_PICKUP_WU = auto()
        STATE_ACTION_PICKUP_DISTANCE = auto()
        STATE_ACTION_REEL_OUT = auto()
        STATE_ACTION_REEL_IN = auto()

    Functions = [
        "_idle",
        "_mode_emergency",
        "_mode_delivery",
        "_mode_pickup",
        "_mode_standby",
        "_mode_reel",
        "_mode_home",
        "_action_delivery_wd",
        "_action_delivery_wu",
        "_action_delivery_distance",
        "_action_delivery_speed",
        "_action_pickup_wd",
        "_action_pickup_wu",
        "_action_pickup_distance",
        "_action_reel_out",
        "_action_reel_in",
    ]

    def __init__(self, winch, cfg):
        self.winch = winch
        self.state = WinchStateMachine.State.STATE_IDLE
        self.command = self.winch.command
        self.delivery = Delivery(winch, cfg.delivery)
        self.pickup = PickUp(winch, cfg.pickup)
        self.standby = StandBy(winch, cfg.standby)
        self.reel = Reel(winch)
        self.home = Home(winch, cfg.home)
        self.bootup = BootUp(winch)
        self.terminate = Terminate(winch)
        self.state_functions = {}
        WinchUtils.state_function(WinchStateMachine.State, WinchStateMachine.Functions, self.state_functions, self)

    def handle_state(self):
        """
        Executes the current state by invoking the corresponding function.
        """
        if self.state in self.state_functions:
            self.state_functions[self.state]()

    def _mode_emergency(self):
        """
        Handles the emergency mode of the winch.
        """
        time.sleep(1)

    def _mode_delivery(self):
        """
        Handles delivery mode, processes specific delivery commands.
        """
        process_command = self.command.read_command()

        if process_command == None:
            return

        command_map = {
            self.command.Command.CMD_ACTION_DELIVERY_WINCH_DOWN: (self.delivery.delivery_start_wd, WinchStateMachine.State.STATE_ACTION_DELIVERY_WD),
            self.command.Command.CMD_ACTION_DELIVERY_WINCH_UP: (self.delivery.delivery_start_wu, WinchStateMachine.State.STATE_ACTION_DELIVERY_WU),
            self.command.Command.CMD_ACTION_DELIVERY_WINCH_DISTANCE: (None, WinchStateMachine.State.STATE_ACTION_DELIVERY_DISTANCE),
            self.command.Command.CMD_ACTION_DELIVERY_WINCH_SPEED: (None, WinchStateMachine.State.STATE_ACTION_DELIVERY_SPEED),
        }

        if process_command in command_map:
            action, next_state = command_map[process_command]
            if action:
                action()
            self.state = next_state
        else:
            print(f"Unknown delivery command: {process_command}")

    def _mode_pickup(self):
        """
        Handles pickup mode, processes specific pickup commands.
        """
        process_command = self.command.read_command()

        if process_command == None:
            return

        command_map = {
            self.command.Command.CMD_ACTION_PICKUP_WINCH_DOWN: (self.pickup.pickup_start_wd, WinchStateMachine.State.STATE_ACTION_PICKUP_WD),
            self.command.Command.CMD_ACTION_PICKUP_WINCH_UP: (self.pickup.pickup_start_wu, WinchStateMachine.State.STATE_ACTION_PICKUP_WU),
            self.command.Command.CMD_ACTION_PICKUP_WINCH_DISTANCE: (None, WinchStateMachine.State.STATE_ACTION_PICKUP_DISTANCE),
        }

        if process_command in command_map:
            action, next_state = command_map[process_command]
            if action:
                action()
            self.state = next_state
        else:
            print(f"Unknown pickup command: {process_command}")

    def _mode_standby(self):
        """
        Handles standby mode.
        """
        if self.standby.standby_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _mode_reel(self):
        """
        Handles reel mode, processes reel commands.
        """
        process_command = self.command.read_command()

        if process_command == None:
            return

        command_map = {
            self.command.Command.CMD_ACTION_REEL_WINCH_DOWN_PRESS: (self.reel.reel_out_start, WinchStateMachine.State.STATE_ACTION_REEL_OUT),
            self.command.Command.CMD_ACTION_REEL_WINCH_UP_PRESS: (self.reel.reel_in_start, WinchStateMachine.State.STATE_ACTION_REEL_IN),
        }

        if process_command in command_map:
            action, next_state = command_map[process_command]
            if action:
                action()
            self.state = next_state
        else:
            print(f"Unknown reel command: {process_command}")

    def _mode_home(self):
        if self.home.home_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _action_delivery_wd(self):
        if self.delivery.delivery_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _action_delivery_wu(self):
        if self.delivery.delivery_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _action_delivery_distance(self):
        distance = self.command.read_command()
        if distance == None:
            return
        self.delivery.delivery_distance_set(distance)
        self.state = WinchStateMachine.State.STATE_IDLE

    def _action_delivery_speed(self):
        speed = self.command.read_command()
        if speed == None:
            return
        self.delivery.delivery_speed_set(speed)
        self.state = WinchStateMachine.State.STATE_IDLE

    def _action_pickup_wd(self):
        if self.pickup.pickup_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _action_pickup_wu(self):
        if self.pickup.pickup_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _action_pickup_distance(self):
        distance = self.command.read_command()
        if distance == None:
            return
        self.pickup.pickup_distance_set(distance)
        self.state = WinchStateMachine.State.STATE_IDLE

    def _action_reel_out(self):
        if self.reel.reel_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _action_reel_in(self):
        if self.reel.reel_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _idle(self):
        """
        Handles the idle state, waiting for a command to transition to another state.
        """
        process_command = self.command.read_command(1)

        if process_command == None:
            self.winch.winch_pos = self.winch.motor_control.get_encoder_distance()
            return

        command_map = {
            self.command.Command.CMD_MODE_DELIVERY: (None, WinchStateMachine.State.STATE_MODE_DELIVERY),
            self.command.Command.CMD_MODE_PICKUP: (None, WinchStateMachine.State.STATE_MODE_PICKUP),
            self.command.Command.CMD_MODE_STANDBY: (self.standby.standby_start, WinchStateMachine.State.STATE_MODE_STANDBY),
            self.command.Command.CMD_MODE_REEL: (None, WinchStateMachine.State.STATE_MODE_REEL),
            self.command.Command.CMD_MODE_HOME: (self.home.home_start, WinchStateMachine.State.STATE_MODE_HOME),
        }

        if process_command in command_map:
            action, next_state = command_map[process_command]
            if action:
                action()
            self.state = next_state
        else:
            print(f"Unknown command: {process_command}")
