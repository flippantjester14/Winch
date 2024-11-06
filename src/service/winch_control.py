from ..hw.motor.motor_controller_roboclaw import MotorControl

class Winch:
    def __init__(self):
        self.motor_control = MotorControl()

    def log_action(self, action):
        print(f"Logging action: {action}")

    def lock_servo(self, lock=True):
        action = "Locking" if lock else "Unlocking"
        print(f"{action} servo.")
        self.motor_control.lock_servo(lock)
    
    def move_motor(self, motor, speed, distance=None):
        self.motor_control.move_motor(motor, speed, distance)
