import RPi.GPIO as GPIO
import time

class SwitchControl:
    def __init__(self):
        self.io = 11
        self.fun = GPIO.IN
        self.pud = GPIO.PUD_DOWN
        self.mode = GPIO.BOARD
        self.press_state = GPIO.HIGH

    def start(self):
        GPIO.setwarnings(False)
        GPIO.setmode(self.mode)
        GPIO.setup(self.io, self.fun, self.pud)

    def sitch_pressed(self):
        return GPIO.input(self.io) == self.press_state




