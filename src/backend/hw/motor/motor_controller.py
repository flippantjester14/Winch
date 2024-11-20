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
    accel2: any = None
    speed2: any = None
    decel2: any = None
    dist2: any = None
    callback: any = None
    motor_profile: any = None

class MotorControl:
    def __init__(self, winch):
        self.winch = winch
        self.address = 0x80
        self.controller = Roboclaw("/dev/ttyAMA4", 38400)
        self.Kd = 0.25
        self.Ki = 0.5
        self.Kp = 1.0
        self.qpps = 44000
        self._rotation_in_progress = False
        self.callback = None
        self._start()

    def _set_velocity_pid(self):
        P = 6.13 #4.95
        I = 0.635 #0.57
        D = 0
        QPPS = 4125 #44000
        self.controller.SetM1VelocityPID(self.address, P, I, D, QPPS)
        self.controller.SetM2VelocityPID(self.address, P, I, D, QPPS)

    def _set_position_pid(self):
        P = 8.02 #7.187
        I = 0
        D = 0
        MaxI = 0
        DZ = 0
        MinP = -1000000
        MaxP = 1000000
        self.controller.SetM1PositionPID(self.address,P,I,D,MaxI,DZ,MinP,MaxP)
        self.controller.SetM2PositionPID(self.address,P,I,D,MaxI,DZ,MinP,MaxP)

    def _thread_start(self):
        self._rotation_in_progress = True

        cb_thread = threading.Thread(target=self._rotation_handler)
        cb_thread.start()

        return Status.SUCCESS

    def _distance_to_pos_count(self, distance):
        # For 1000 pos count, approx 25cm moves from M1
        distance_cm = distance * 100
        return distance_cm * 40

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
            print(repr(version[1]))

        self._set_velocity_pid()
        self._set_position_pid()

        self.motor_stop("M1M2")
        print("MOTOR CONTROL: M1, M2 initialized!!!")

    def motor_stop(self, motor):
        if motor == "M1M2":
            self.controller.ForwardM1(self.address, 0)
            self.controller.ForwardM2(self.address, 0)
            print("Stoping M1M2")
        elif motor == "M1":
            self.controller.ForwardM1(self.address, 0)
        elif motor == "M2":
            self.controller.ForwardM2(self.address, 0)
        else:
            return Status.FAIL
        return Status.SUCCESS

    def is_motor_operation_complete(self):
        return not self._rotation_in_progress

    def motor_SpeedAccelDeccelPositionM1_ForwardM2(self, profile):
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL
        else:
            self.callback = profile.callback

        if not (profile.accel1 and profile.speed1 and profile.decel1 and profile.dist1 and profile.speed2):
            return Status.ERROR

        pos = self._distance_to_pos_count(profile.dist1)

        self._set_velocity_pid()
        self._set_position_pid()

        self.controller.ResetEncoders(self.address)
        self.controller.SpeedAccelDeccelPositionM1(self.address,profile.accel1,profile.speed1,profile.decel1,pos,0)
        self.controller.ForwardM2(self.address, profile.speed2)

        return self._thread_start()

    def motor_ForwardM1_ForwardM2(self, profile):
        if self._rotation_in_progress or profile.callback == None:
            return Status.FAIL
        else:
            self.callback = profile.callback

        if not (profile.speed1 and profile.speed2):
            return Status.ERROR

        #self.controller.ForwardM1(self.address, profile.speed1)
        print("NOTE_________________________________________________________")
        print("Please correct the encoder and revert this code to forward")
        print("NOTE_________________________________________________________")
        self.controller.BackwardM1(self.address, profile.speed1)
        self.controller.ForwardM2(self.address, profile.speed2)

        return self._thread_start()
'''
    def motor_m1m2_speed_dist(self, speed1, distance1, speed2, distance2, callback):
        if self._rotation_in_progress or callback == None:
            return False
        else:
            self.callback = callback

        if not (speed1 and distance1 and speed2 and distance2):
            return False
        print(f"MOTOR CONTROL: M1 at speed {speed1} for distance {distance1}")
        print(f"MOTOR CONTROL: M2 at speed {speed2} for distance {distance2}")

        self.controller.SpeedDistanceM1(self.address, speed1, distance1, 1)
        self.controller.SpeedDistanceM1(self.address, speed1, distance1, 1)

        return self._thread_start()

    def motor_m1_speed_dist_m2_speed(self, speed1, distance1, speed2, callback):
        if self._rotation_in_progress or callback == None:
            return False
        else:
            self.callback = callback

        if not (speed1 and speed2 and distance1):
            return False


        if motor == "M1M2":

        
        elif motor == "M1":
            if not (speed1 and distance1):
                print("MOTOR CONTROL: M1 speed/distance not set")
                return False
            print(f"MOTOR CONTROL: M1 at speed {speed1} for distance {distance1}")
            self.controller.SpeedDistanceM1(self.address, speed1, distance1, 1)

        elif motor == "M2":
            if not (speed1 and distance1):
                print("MOTOR CONTROL: M2 speed/distance not set")
                return False
            print(f"MOTOR CONTROL: M2 at speed {speed1} for distance {distance1}")
            self.controller.SpeedDistanceM2(self.address, speed1, distance1, 1)



    def _rotation_handler(self, motor):
        """Handles the rotation, simulates motor rotation and sets completion flag."""
        

        
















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
        self._rotation_in_progress = False  # Reset rotation flag

    def _monitor_motor(self):
        """Monitors the motor rotation until completion."""
        buffers = (0, 0, 0)
        while buffers[1] != 0x80:
            buffers = self.controller.ReadBuffers(self.address)
    
    def _monitor_home(self):
        while not self.winch.home_position():
            time.sleep(0.1)
    
    def move_complete(self, motor):
        if self._rotation_in_progress:
            return False
        else:
            return True
'''