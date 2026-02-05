from .roboclaw import Roboclaw
import threading
import time
from dataclasses import dataclass
from service.winch_util import Status

@dataclass
class MotorConfig:
    accel1: any = None
    speed1: any = None
    decel1: any = None
    dist1: any = None
    callback: any = None
    motor_profile: any = None

class MotorControl:
    """Handles motor control using the Roboclaw motor controller."""
    def __init__(self, winch, cfg, m1_cfg, m2_cfg):
        """
        Initialize the MotorControl class.

        Args:
            winch: Reference to the main winch system.
            cfg: Global configuration for the motor controller.
            m1_cfg: Configuration for Motor 1.
            m2_cfg: Configuration for Motor 2.
        """
        self.winch = winch
        self._cfg = cfg
        self._cfg_m1 = m1_cfg
        self._cfg_m2 = m2_cfg
        self.version = self._cfg.version
        self.address = self._cfg.address
        self.controller = Roboclaw(self._cfg.port_name, self._cfg.baudrate)
        self.tension_speed = self._cfg_m2.max_speed
        self._rotation_in_progress = False
        self._motor_initialized = False
        self.rotation_thread = None
        self._start()

    def _set_velocity_pid(self):
        """Set velocity PID values for M1 and M2."""
        self.controller.SetM1VelocityPID(
            self.address,
            self._cfg_m1.velocity_p,
            self._cfg_m1.velocity_i,
            self._cfg_m1.velocity_d,
            self._cfg_m1.qpps
        )
        self.controller.SetM2VelocityPID(
            self.address,
            self._cfg_m2.velocity_p,
            self._cfg_m2.velocity_i,
            self._cfg_m2.velocity_d,
            self._cfg_m2.qpps
        )

    def _set_position_pid(self):
        """Set position PID values for M1 and M2."""
        self.controller.SetM1PositionPID(
            self.address,
            self._cfg_m1.position_p,
            self._cfg_m1.position_i,
            self._cfg_m1.position_d,
            self._cfg_m1.position_max_I,
            self._cfg_m1.position_deadzone,
            self._cfg_m1.min_position,
            self._cfg_m1.max_position
        )
        self.controller.SetM2PositionPID(
            self.address,
            self._cfg_m2.position_p,
            self._cfg_m2.position_i,
            self._cfg_m2.position_d,
            self._cfg_m2.position_max_I,
            self._cfg_m2.position_deadzone,
            self._cfg_m2.min_position,
            self._cfg_m2.max_position
        )

    def _thread_start(self, callback):
        """Start a thread for monitoring motor operations."""
        self._rotation_in_progress = True

        self.rotation_thread = threading.Thread(target=self._rotation_handler, args = (callback,))
        self.rotation_thread.start()

        return Status.SUCCESS

    def _distance_to_pos_count(self, distance):
        """
        Convert a given distance in centimeters to encoder position counts.

        Args:
            distance (float): Distance in centimeters.

        Returns:
            int: Target encoder position count.
        """
        enc1 = self.controller.ReadEncM1(self.address)
        cur_pos = 0
        if enc1[0] == 1:
            cur_pos =  enc1[1]
        return cur_pos + (distance * self._cfg_m1.pulse_per_cm)

    def _speed_to_qpps(self, speed):
        """
        Convert a given speed in meters per second to quadrature pulses per second (QPPS).

        Args:
            speed (float): Speed in meters per second.

        Returns:
            int: Speed in QPPS.
        """
        return speed * self._cfg_m1.pulse_per_m

    def _rotation_handler(self, callback):
        """Handler to monitor motor rotation and execute the callback."""
        while not self.winch.emergency_event.is_set() or self.winch.emergency.motor_operate:
            if callback() == Status.SUCCESS:
                break
            self.winch.winch_pos = self.get_encoder_distance()
            time.sleep(0.01)
        self.motor_stop()
        self._rotation_in_progress = False

    def _start(self):
        """Initialize the motor controller and set PID values."""
        try:
            self.controller.Open()
            version = self.controller.ReadVersion(self.address)
            if not version[0]:
                raise RuntimeError("Failed to retrieve motor controller version.")

            # .strip() removes that pesky \n and any accidental spaces
            actual_version = version[1].strip()
            expected_version = "USB Roboclaw 2x15A v4.4.3"

            if actual_version == expected_version:
            	self._motor_initialized = True
            	print(f"MOTOR CONTROL: Successfully initialized {actual_version}")
            else:
            	print(f"MOTOR CONTROL: Version mismatch. Expected '{expected_version}', Got: '{actual_version}'")
        except Exception as e:
            print(f"MOTOR CONTROL: Initialization failed - {e}")
            self._motor_initialized = False

        if self._motor_initialized:
            self._set_velocity_pid()
            self._set_position_pid()
            self.motor_stop()
            print("MOTOR CONTROL: M1, M2 initialized successfully!")

    def _start_tension_motor(self):
        self.controller.ForwardM2(self.address, self.tension_speed)

    def motor_stop(self):
        """Stop both motors."""
        stop1 = False
        stop2 = False
        while not (stop1 and stop2):
            stop1 = self.controller.ForwardM1(self.address, 0)
            stop2 = self.controller.ForwardM2(self.address, 0)
        return Status.SUCCESS

    def reset_encoder(self):
        """
        Reset the motor encoder counts to zero.
        """
        self.controller.ResetEncoders(self.address)

    def get_encoder_distance(self):
        """Get the current motor position in centimeters."""
        enc1 = self.controller.ReadEncM1(self.address)
        if enc1[0] == 1:
            return (enc1[1] // self._cfg_m1.pulse_per_cm)
        return self.winch.winch_pos

    def is_motor_operation_complete(self):
        """Check if motor operation has completed."""
        return not self._rotation_in_progress

    def motor_distance_achieved(self):
        """
        Move the motor to a target position with speed and distance constraints.

        Args:
            profile (MotorConfig): Motor profile containing speed, distance, and callback.

        Returns:
            Status: Operation status.
        """
        buffers = (0, 0, 0)
        buffers = self.controller.ReadBuffers(self.address)
        if buffers[1] == 0x80:
            return Status.COMPLETE

        return Status.INPROGRESS

    def motor_current_read(self):
        """
        Read the current draw of both motors.

        Returns:
            tuple: A tuple containing the currents for Motor 1 and Motor 2 in amperes,
                or None if the read operation fails.
        """
        buffers = (0, 0, 0)
        buffers = self.controller.ReadCurrents(self.address)
        if buffers[0]:
            return (buffers[1], buffers[2])
        return None

    def motor_SpeedAccelDeccelPosition(self, profile):
        """
        Move the motor to a target position with acceleration, speed, and deceleration constraints.

        Args:
            profile (MotorConfig): Motor profile containing acceleration, speed, deceleration, 
                                distance, and a callback function.

        Returns:
            Status: Operation status (e.g., Status.SUCCESS, Status.FAIL, or Status.ERROR).
        """
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL

        if not (profile.accel1 and profile.speed1 and profile.decel1 and profile.dist1):
            return Status.ERROR

        accel1 = self._speed_to_qpps(profile.accel1)
        speed1 = self._speed_to_qpps(profile.speed1)
        decel1 = self._speed_to_qpps(profile.decel1)
        pos = self._distance_to_pos_count(profile.dist1)

        self.controller.SpeedAccelDeccelPositionM1(self.address, accel1, speed1, decel1, pos, 0)
        self._start_tension_motor()

        return self._thread_start(profile.callback)

    def motor_Forward(self, profile):
        """
        Move the motor forward at a specified speed.

        Args:
            profile (MotorConfig): Motor profile containing speed and a callback function.

        Returns:
            Status: Operation status (e.g., Status.SUCCESS, Status.FAIL, or Status.ERROR).
        """
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL

        if profile.speed1 and profile.speed1 > 127:
            return Status.ERROR

        if profile.speed1 and profile.speed1 > self.tension_speed:
            profile.speed1 = profile.speed1 - 1

        self.controller.ForwardM1(self.address, profile.speed1)
        self._start_tension_motor()

        return self._thread_start(profile.callback)

    def motor_Backward(self, profile):
        """
        Move the motor backward at a specified speed.

        Args:
            profile (MotorConfig): Motor profile containing speed and a callback function.

        Returns:
            Status: Operation status (e.g., Status.SUCCESS, Status.FAIL, or Status.ERROR).
        """
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL

        if profile.speed1 and profile.speed1 > 127:
            return Status.ERROR

        if profile.speed1 and profile.speed1 > self.tension_speed:
            profile.speed1 = profile.speed1 - 1

        self.controller.BackwardM1(self.address, profile.speed1)
        self._start_tension_motor()

        return self._thread_start(profile.callback)

    def motor_SpeedAccel(self, profile):
        """
        Move the motor forward with acceleration and speed constraints.

        Args:
            profile (MotorConfig): Motor profile containing acceleration, speed, 
                                and a callback function.

        Returns:
            Status: Operation status (e.g., Status.SUCCESS, Status.FAIL, or Status.ERROR).
        """
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL

        if not (profile.accel1 and profile.speed1):
            return Status.ERROR

        accel1 = self._speed_to_qpps(profile.accel1)
        speed1 = self._speed_to_qpps(profile.speed1)

        self.controller.SpeedAccelM1(self.address, accel1, speed1)
        self._start_tension_motor()

        return self._thread_start(profile.callback)

    def motor_SpeedDistance(self, profile):
        """
        Move the motor to a target position with a specified speed.

        Args:
            profile (MotorConfig): Motor profile containing speed, distance, 
                                and a callback function.

        Returns:
            Status: Operation status (e.g., Status.SUCCESS, Status.FAIL, or Status.ERROR).
        """
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL

        if not (profile.speed1):
            return Status.ERROR

        speed1 = self._speed_to_qpps(profile.speed1)
        dist = self._distance_to_pos_count(profile.dist1)

        self.controller.SpeedDistanceM1(self.address, speed1, dist, 0)
        self._start_tension_motor()

        return self._thread_start(profile.callback)

    def motor_started_successfully(self):
        """
        Check if the motor controller is initialized successfully.

        Returns:
            bool: True if the motor controller is initialized, False otherwise.
        """
        self._start()
        return self._motor_initialized
