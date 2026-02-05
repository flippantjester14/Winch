from service.winch_util import Status
from states.state_handler import WinchStateMachine
from hw.motor.motor_controller import MotorConfig
from service.winch_util import WinchUtils
from actions.winch_down import WinchDown
from enum import Enum, auto
import time

class WinchEmergency():
    """
    Handles emergency operations for the winch system.

    Args:
        winch: Reference to the winch system.
        cfg: Configuration object containing emergency parameters.
    """
    class State(Enum):
        STATE_IDLE = auto()
        STATE_REELOUT = auto()
        STATE_STOP_ALL = auto()

    Functions = [
        "_idle",
        "_reelout",
        "_stop_all",
    ]

    def __init__(self, winch, cfg):
        self.winch = winch
        self._cfg = cfg.emergency

        # Emergency-specific attributes
        self.motor_operate = False
        self.reelout_profile = MotorConfig()
        self.action = None
        self.state = WinchEmergency.State.STATE_IDLE

        # State function mapping
        self.state_functions = {}
        WinchUtils.state_function(WinchEmergency.State, WinchEmergency.Functions, self.state_functions, self)

    def start(self, command):
        """
        Start the emergency process based on the given command.

        Args:
            command (State): The emergency state to transition to.
        """
        print(f"Emergency started with command: {command}")
        self.winch.emergency_event.set()

        # Stop ongoing motor operations
        if not self.winch.motor_control.is_motor_operation_complete():
            self.winch.motor_control.rotation_thread.join()
            self.winch.winch_pos = self.winch.motor_control.get_encoder_distance()
        self.winch.motor_control.motor_stop()
        self.winch.servo_control.lock_switch()
        
        self.state = command
        
        if command == WinchEmergency.State.STATE_REELOUT:
            self.winch.handler.state = WinchStateMachine.State.STATE_MODE_EMERGENCY
            self._set_reelout_profile()
            self.action = self.winch.wd_action
            self.action.start(self.reelout_profile)
            self.motor_operate = True
        else:
            self.winch.emergency_event.clear()

    def _set_reelout_profile(self):
        """
        Configure the motor profile for emergency reel-out.
        """
        self.reelout_profile.accel1 = self._cfg.accel_mps
        self.reelout_profile.speed1 = self._cfg.speed_mps
        self.reelout_profile.decel1 = self._cfg.decel_mps
        self.reelout_profile.dist1 = -(self.winch.thread_length + self.winch.winch_pos + 200)
        self.reelout_profile.callback = self.winch.emergency.cb_reelout_complete
        self.reelout_profile.motor_profile = self.winch.motor_control.motor_SpeedAccelDeccelPosition

    def _idle(self):
        """
        Idle state: Monitor motor currents and maintain system readiness.
        """
        currents = self.winch.motor_control.motor_current_read()
        if currents is not None:
            self.winch.current, _ = currents
        time.sleep(1)

    def _reelout(self):
        """
        Emergency reel-out state: Execute the reel-out action.
        """
        if self.action.execute() == Status.COMPLETE:
            self.state = WinchEmergency.State.STATE_IDLE
            self.motor_operate = False
            print("Emergency reelout complete")

    def _stop_all(self):
        """
        Stop all motor operations and secure the system.
        """
        self.winch.motor_control.motor_stop()
        self.winch.servo_control.lock_switch()
        self.state = WinchEmergency.State.STATE_IDLE

    def run(self):
        """
        Main execution loop for emergency handling.
        Executes the function corresponding to the current state.
        """
        while True:
            time.sleep(0.1)
            if self.state in self.state_functions:
                self.state_functions[self.state]()

    def cb_reelout_complete(self):
        """
        Callback for reel-out completion.

        Returns:
            Status: Status.SUCCESS if the distance is achieved, otherwise Status.FAIL.
        """
        if self.winch.motor_control.motor_distance_achieved() == Status.COMPLETE:
            print("REEL-OUT: Distance reached")
            return Status.SUCCESS
        return Status.FAIL
