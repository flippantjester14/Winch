import pigpio
import time

class ServoControl:
    """
    Controls a servo using the pigpio library.

    Args:
        winch: Reference to the main winch system.
        cfg: Configuration object containing servo parameters.
    """
    def __init__(self, winch, cfg):
        self.winch = winch
        self._cfg = cfg
        
        # Configuration parameters
        self.io = self._cfg.io_pin
        self.mode = pigpio.OUTPUT
        self.freq = self._cfg.pwm_frequency
        self.servo = None
        self.state = self._cfg.lock_state

        # Start servo control
        self._start()

    def _start(self):
        """
        Initialize the servo and set it to the locked state.
        """
        try:
            self.servo = pigpio.pi()
            if not self.servo.connected:
                raise RuntimeError("Failed to connect to pigpio daemon.")

            self.servo.set_mode(self.io, self.mode)
            self.servo.set_PWM_frequency(self.io, self.freq)
            self.lock_switch()  # Set initial state to locked
            print("Servo initialized successfully.")
        except Exception as e:
            print(f"Servo initialization failed: {e}")
            self.servo = None

    def lock_switch(self):
        """
        Set the servo to the locked position.
        """
        if self.servo:
            self.servo.hardware_PWM(self.io, self.freq, self._cfg.lock_angle)
            self.state = self._cfg.lock_state

    def open_switch(self):
        """
        Set the servo to the open position.
        """
        if self.servo:
            self.servo.hardware_PWM(self.io, self.freq, self._cfg.open_angle)
            self.state = self._cfg.open_state

    def switch_state(self):
        """
        Get the current state of the servo.

        Returns:
            int: The current state (locked or open).
        """
        return self.state

