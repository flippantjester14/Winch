import RPi.GPIO as GPIO
import time

class ServoControl:
    def __init__(self):
        self.io = 12
        self.mode = GPIO.BOARD
        self.fun = GPIO.OUT
        self.freq = 20
        self.servo = None
    
    def start(self):
        GPIO.setmode(self.mode)
        GPIO.setup(self.io, self.fun)
        GPIO.setwarnings(False) # Ignore warning for now
        self.servo = GPIO.PWM(self.io,self.freq)
        self.servo.start(0)
        self.lock_switch()

    def _angle_to_dutycycle(self, angle):
        return angle / 18 + 2
    
    def lock_switch(self):
        duty = self._angle_to_dutycycle(40)
        self.servo.ChangeDutyCycle(duty)

    def open_switch(self):
        duty = self._angle_to_dutycycle(0)
        self.servo.ChangeDutyCycle(duty)

