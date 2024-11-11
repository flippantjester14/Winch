from .roboclaw import Roboclaw
import threading
import time

class MotorControl:
    def __init__(self, winch):
        self.winch = winch
        self.address = 0x80
        self.controller = Roboclaw("/dev/ttyAMA4", 38400)
        self.speed = 0
        self.distance = 0
        self.Kd = 0.25
        self.Ki = 0.5
        self.Kp = 1.0
        self.qpps = 44000
        self.rotation_in_progress = False  # Flag to indicate if rotation is in progress

    def start(self):
        self.controller.Open()
        version = self.controller.ReadVersion(self.address)
        if version[0] == False:
            print("GETVERSION Failed")
        else:
            print(repr(version[1]))

        print("M1, M2 initializing...")

        self.controller.SetM1VelocityPID(self.address, self.Kd, self.Kp, self.Ki, self.qpps)
        self.controller.SetM2VelocityPID(self.address, self.Kd, self.Kp, self.Ki, self.qpps)

        self.controller.ForwardM1(self.address, 0)
        self.controller.ForwardM2(self.address, 0)

        print("Initialization completed!")

    def move_motor(self, motor, speed, distance=None):
        """Starts motor movement if no other rotation is in progress."""
        if self.rotation_in_progress:
            print("Rotation in progress. Wait until current operation completes.")
            return  # Block new rotation requests

        self.rotation_in_progress = True
        self.speed = speed
        self.distance = distance

        # Start the rotation handler in a separate thread
        rotation_thread = threading.Thread(target=self._rotation_handler, args=(motor,))
        rotation_thread.start()

    def _rotation_handler(self, motor):
        """Handles the rotation, simulates motor rotation and sets completion flag."""
        print(f"Starting rotation on {motor} at speed {self.speed} for distance {self.distance}")

        if self.distance:
            self.controller.SpeedDistanceM1(self.address, self.speed, self.distance, 1)
            self.controller.BackwardM2(self.address, self.speed + 10)
            self._monitor_motor()
        else:
            self.controller.BackwardM1(self.address, self.speed)
            self.controller.BackwardM2(self.address, self.speed + 10)
            self._monitor_home()

        self.controller.ForwardM1(self.address, 0)
        self.controller.BackwardM2(self.address, 0)

        print(f"{motor} rotation completed.")
        self.rotation_in_progress = False  # Reset rotation flag

    def _monitor_motor(self):
        """Monitors the motor rotation until completion."""
        buffers = (0, 0, 0)
        while buffers[1] != 0x80:
            buffers = self.controller.ReadBuffers(self.address)
    
    def _monitor_home(self):
        while not self.winch.home_position():
            time.sleep(0.1)
    
    def move_complete(self, motor):
        if self.rotation_in_progress:
            return False
        else:
            return True
