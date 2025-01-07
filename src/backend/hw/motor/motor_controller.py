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
        self.tension_speed = 100
        self._rotation_in_progress = False
        self._motor_intialized = False
        self.rotation_thread = None
        self._start()

    def _set_velocity_pid(self):
        self.controller.SetM1VelocityPID(self.address, 2.41387, 0.23802, 0, 12187)
        self.controller.SetM2VelocityPID(self.address, 0.88766, 0.09945, 0, 28125)

    def _set_position_pid(self):
        self.controller.SetM1PositionPID(self.address, 6.87748, 0, 0, 0, 0, -10000000, 100000)
        self.controller.SetM2PositionPID(self.address, 7.18652, 0, 0, 0, 0, -10000000, 100000)

    def _thread_start(self, callback):
        self._rotation_in_progress = True

        self.rotation_thread = threading.Thread(target=self._rotation_handler, args = (callback,))
        self.rotation_thread.start()

        return Status.SUCCESS

    def _distance_to_pos_count(self, distance):
        # For 1000 counts, approx 25cm moves from M1
        return distance * 40

    def _speed_to_qpps(self, speed):
        # 4000 qpps = 1m/s
        return speed * 4000

    def _rotation_handler(self, callback):
        while not self.winch.emergency_event.is_set() or self.winch.emergency.motor_operate:
            if callback() == Status.SUCCESS:
                break
            else:
                time.sleep(0.01)
        self.motor_stop("M1M2")
        self._rotation_in_progress = False

    def _start(self):
        self.controller.Open()
        version = self.controller.ReadVersion(self.address)
        self._motor_intialized = False
        if version[0] == False:
            print("MOTOR CONTROL: GETVERSION Failed")
        else:
            if version[1] == "USB Roboclaw 2x15a v4.2.8\n":
                self._motor_intialized = True
                print(repr(version[1]))
            else:
                print(f"MOTOR CONTROL: Version mismatch. Expected: 'USB Roboclaw 2x15a v4.2.8\\n', Got: {repr(version[1])}")

        if self._motor_intialized == False:
            return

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

    def motor_distance_achieved(self):
        buffers = (0, 0, 0)
        buffers = self.controller.ReadBuffers(self.address)
        if buffers[1] == 0x80:
            return Status.COMPLETE

        return Status.INPROGRESS

    def motor_current_read(self):
        buffers = (0, 0, 0)
        buffers = self.controller.ReadCurrents(self.address)
        if buffers[0]:
            return (buffers[1], buffers[2])
        return None

    def motor_SpeedAccelDeccelPosition(self, profile):
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL

        if not (profile.accel1 and profile.speed1 and profile.decel1 and profile.dist1):
            return Status.ERROR

        accel1 = self._speed_to_qpps(profile.accel1)
        speed1 = self._speed_to_qpps(profile.speed1)
        decel1 = self._speed_to_qpps(profile.decel1)
        pos = self._distance_to_pos_count(profile.dist1)

        self.controller.ResetEncoders(self.address)
        self.controller.SpeedAccelDeccelPositionM1(self.address, accel1, speed1, decel1, pos, 0)
        self._start_tension_motor()

        return self._thread_start(profile.callback)

    def motor_Forward(self, profile):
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
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL

        if not (profile.accel1 and profile.speed1):
            return Status.ERROR

        accel1 = self._speed_to_qpps(profile.accel1)
        speed1 = self._speed_to_qpps(profile.speed1)

        self.controller.SpeedAccelM1(self.address, accel1, speed1)
        self._start_tension_motor()

        return self._thread_start(profile.callback)

    def motor_SpeedAccelDistance(self, profile):
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL

        if not (profile.accel1 and profile.speed1 and profile.dist1):
            return Status.ERROR

        accel1 = self._speed_to_qpps(profile.accel1)
        speed1 = self._speed_to_qpps(profile.speed1)
        pos = self._distance_to_pos_count(profile.dist1)

        self.controller.ResetEncoders(self.address)
        self.controller.SpeedAccelDistanceM1(self.address, accel1, speed1, pos, 0)
        self._start_tension_motor()

        return self._thread_start(profile.callback)

    def motor_SpeedDistance(self, profile):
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
        self._start()
        return self._motor_intialized
