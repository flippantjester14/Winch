import pigpio
import time
from service.winch_util import Status

class SwitchControl:
    """
    Handles input from a physical switch using the pigpio library.

    Args:
        winch: Reference to the main winch system.
        cfg: Configuration object containing switch parameters.
    """
    def __init__(self, winch, cfg):
        self.winch = winch
        self._cfg = cfg

        # Configuration parameters
        self.io = self._cfg.io_pin
        self.mode = pigpio.INPUT
        self.pud = pigpio.PUD_UP
        self.press_state = self._cfg.press_state

        # State tracking 
        self.state_change = Status.FALSE
        self.state_level = 0
        self.state_change_time = time.time()

        # GPIO instance
        self.switch = None

        # Start switch control
        self._start()

    def _start(self):
        """Initialize the switch and set up the GPIO configuration."""
        try:
            self.switch = pigpio.pi()
            if not self.switch.connected:
                raise RuntimeError("Failed to connect to pigpio daemon.")

            self.switch.set_mode(self.io, self.mode)
            self.switch.set_pull_up_down(self.io, self.pud)
            self.press_state = self.switch.read(self.io)

            # Register a callback for state changes
            self.switch.callback(self.io, pigpio.EITHER_EDGE, self._cb_switch_state_change)
            print("Switch initialized successfully.")
        except Exception as e:
            print(f"Switch initialization failed: {e}")
            self.switch = None

    def _cb_switch_state_change(self, gpio, level, tick):
        """
        Callback function to handle switch state changes.

        Args:
            gpio (int): GPIO pin number.
            level (int): The new level of the GPIO pin.
            tick (int): The time (in microseconds) of the state change.
        """
        self.state_change_time = time.time()
        self.state_level = level
        self.state_change = Status.TRUE

    def sitch_pressed(self):
        """
        Check if the switch is pressed and perform debounce logic.

        Returns:
            int: Current state of the switch (pressed or not).
        """
        if self.state_change == Status.TRUE:
            time_now = time.time()
            if (time_now - self.state_change_time) > self._cfg.debounce_time_s:
                self.press_state = self.state_level
                self.state_change = Status.FALSE
                if self.press_state == self._cfg.press_state:
                    self.winch.pos_calibrate()
        return self.press_state




