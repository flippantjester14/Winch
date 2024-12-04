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
    def __init__(self, winch):
        self.winch = winch
        self.address = 0x80
        self.controller = Roboclaw("/dev/ttyAMA1", 38400)
        self.Kd = 0.25
        self.Ki = 0.5
        self.Kp = 1.0
        self.qpps = 4000
        self.tension_speed = 100
        self._rotation_in_progress = False
        self.callback = None
        self._start()

    def _set_velocity_pid(self):
        P = 4.95
        I = 0.57
        D = 0
        QPPS = 4000
        self.controller.SetM1VelocityPID(self.address, P, I, D, QPPS)
        self.controller.SetM2VelocityPID(self.address, P, I, D, QPPS)

    def _set_position_pid(self):
        P = 7.187
        I = 0
        D = 0
        MaxI = 0
        DZ = 0
        MinP = -10000000
        MaxP = 10000
        self.controller.SetM1PositionPID(self.address,P,I,D,MaxI,DZ,MinP,MaxP)
        self.controller.SetM2PositionPID(self.address,P,I,D,MaxI,DZ,MinP,MaxP)

    def _thread_start(self):
        self._rotation_in_progress = True

        cb_thread = threading.Thread(target=self._rotation_handler)
        cb_thread.start()

        return Status.SUCCESS

    def _distance_to_pos_count(self, distance):
        # For 1000 counts, approx 25cm moves from M1
        #distance_cm = distance * 100
        return distance * 40

    def _speed_to_qpps(self, speed):
        # 4000 qpps = 1m/s
        return speed * 4000

    def _rotation_handler(self):
        self.callback()
        self.motor_stop("M1M2")
        self._rotation_in_progress = False

    def _start(self):
        self.controller.Open()
        version = self.controller.ReadVersion(self.address)
        if version[0] == False:
            print("MOTOR CONTROL: GETVERSION Failed")
        else:
            if version[1] == "USB Roboclaw 2x15a v4.2.8\n":
                print(repr(version[1]))
            else:
                print(f"MOTOR CONTROL: Version mismatch. Expected: 'USB Roboclaw 2x15a v4.2.8\\n', Got: {repr(version[1])}")

        self._set_velocity_pid()
        self._set_position_pid()

        self.motor_stop("M1M2")
        print("MOTOR CONTROL: M1, M2 initialized!!!")

    def _start_tension_motor(self):
        self.controller.ForwardM2(self.address, self.tension_speed)

    def motor_stop(self, motor):
        if motor == "M1M2":
            self.controller.ForwardM1(self.address, 0)
            self.controller.ForwardM2(self.address, 0)
        elif motor == "M1":
            self.controller.ForwardM1(self.address, 0)
        elif motor == "M2":
            self.controller.ForwardM2(self.address, 0)
        else:
            return Status.FAIL
        return Status.SUCCESS

    def is_motor_operation_complete(self):
        return not self._rotation_in_progress

    def motor_SpeedAccelDeccelPosition(self, profile):
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL
        else:
            self.callback = profile.callback

        if not (profile.accel1 and profile.speed1 and profile.decel1 and profile.dist1):
            return Status.ERROR

        accel1 = self._speed_to_qpps(profile.accel1)
        speed1 = self._speed_to_qpps(profile.speed1)
        decel1 = self._speed_to_qpps(profile.decel1)
        pos = self._distance_to_pos_count(profile.dist1)

        self.controller.ResetEncoders(self.address)
        self.controller.SpeedAccelDeccelPositionM1(self.address, accel1, speed1, decel1, pos, 0)
        self._start_tension_motor()

        return self._thread_start()

    def motor_Forward(self, profile):
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL
        else:
            self.callback = profile.callback

        if profile.speed1 and profile.speed1 > 127:
            return Status.ERROR

        if profile.speed1 > self.tension_speed:
            profile.speed1 = profile.speed1 - 1

        self.controller.ForwardM1(self.address, profile.speed1)
        self._start_tension_motor()

        return self._thread_start()

    def motor_SpeedAccel(self, profile):
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL
        else:
            self.callback = profile.callback

        if not (profile.accel1 and profile.speed1):
            return Status.ERROR

        accel1 = self._speed_to_qpps(profile.accel1)
        speed1 = self._speed_to_qpps(profile.speed1)

        self.controller.SpeedAccelM1(self.address, accel1, speed1)
        self._start_tension_motor()

        return self._thread_start()

    def motor_SpeedDistance(self, profile):
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL
        else:
            self.callback = profile.callback

        if not (profile.speed1):
            return Status.ERROR

        speed1 = self._speed_to_qpps(profile.speed1)
        dist = self._distance_to_pos_count(profile.dist1)

        self.controller.SpeedDistanceM1(self.address, speed1, dist)
        self._start_tension_motor()

        return self._thread_start()

