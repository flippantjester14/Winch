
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

    def __init__(self, winch):
        self.winch = winch
        self.state = WinchStateMachine.State.STATE_IDLE
        self.command = self.winch.command
        self.delivery = Delivery(winch)
        self.pickup = PickUp(winch)
        self.standby = StandBy(winch)
        self.reel = Reel(winch)
        self.home = Home(winch)
        self.bootup = BootUp(winch)
        self.terminate = Terminate(winch)
        self.state_functions = {}
        WinchUtils.state_function(WinchStateMachine.State, WinchStateMachine.Functions, self.state_functions, self)

    def handle_state(self):
        # Execute the current state
        if self.state in self.state_functions:
            self.state_functions[self.state]()

    def _mode_emergency(self):
        time.sleep(1)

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

        elif process_command == self.command.Command.CMD_ACTION_DELIVERY_WINCH_SPEED:
            print("DELIVERY: Winch speed")
            self.state = WinchStateMachine.State.STATE_ACTION_DELIVERY_SPEED

    def _mode_pickup(self):
        process_command = self.command.read_command()

        if process_command == None:
            return

        if process_command == self.command.Command.CMD_ACTION_PICKUP_WINCH_DOWN:
            print("PICKUP: Winch down")
            self.pickup.pickup_start_wd()
            self.state = WinchStateMachine.State.STATE_ACTION_PICKUP_WD

        elif process_command == self.command.Command.CMD_ACTION_PICKUP_WINCH_UP:
            print("PICKUP: Winch up")
            self.pickup.pickup_start_wu()
            self.state = WinchStateMachine.State.STATE_ACTION_PICKUP_WU

        elif process_command == self.command.Command.CMD_ACTION_PICKUP_WINCH_DISTANCE:
            print("PICKUP: Winch distance")
            self.state = WinchStateMachine.State.STATE_ACTION_PICKUP_DISTANCE

    def _mode_standby(self):
        if self.standby.standby_run() == Status.COMPLETE:
            self.state = WinchStateMachine.State.STATE_IDLE

    def _mode_reel(self):
        process_command = self.command.read_command()

        if process_command == None:
            return

        if process_command == self.command.Command.CMD_ACTION_REEL_WINCH_DOWN_PRESS:
            print("REEL: Out")
            self.reel.reel_out_start()
            self.state = WinchStateMachine.State.STATE_ACTION_REEL_OUT

        elif process_command == self.command.Command.CMD_ACTION_REEL_WINCH_UP_PRESS:
            print("REEL: In")
            self.reel.reel_in_start()
            self.state = WinchStateMachine.State.STATE_ACTION_REEL_IN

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
        process_command = self.command.read_command(1)

        if process_command == None:
            return
        
        ''' Handle main states in this statemachine '''
        if process_command == WinchCommand.Command.CMD_MODE_DELIVERY:
            print("MODE: Delivery")
            self.state = WinchStateMachine.State.STATE_MODE_DELIVERY
        
        elif process_command == self.command.Command.CMD_MODE_PICKUP:
            print("MODE: Pickup")
            self.state = WinchStateMachine.State.STATE_MODE_PICKUP

        elif process_command == self.command.Command.CMD_MODE_STANDBY:
            print("MODE: StandBy")
            self.standby.standby_start()
            self.state = WinchStateMachine.State.STATE_MODE_STANDBY

        elif process_command == self.command.Command.CMD_MODE_REEL:
            print("MODE: Reel")
            self.state = WinchStateMachine.State.STATE_MODE_REEL

        elif process_command == self.command.Command.CMD_MODE_HOME:
            print("MODE: Home")
            self.home.home_start()
            self.state = WinchStateMachine.State.STATE_MODE_HOME
         # Add stop command handling
        
        elif process_command == WinchCommand.Command.CMD_EMERGENCY_STOP:
            print("EMERGENCY STOP: Stopping all operations")
            # Stop motors
            self.winch.motor_control.motor_stop("M1M2")
            # Lock servo
            self.winch.servo_control.lock_switch()
            # Reset state machine
            self.state = WinchStateMachine.State.STATE_IDLE
            # Clear command buffer
            self.command.clear_buffer()
        

        else:
            print(f"Command error: {process_command}")






