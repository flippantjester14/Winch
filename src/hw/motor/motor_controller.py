class MotorControl:
    def move_motor(self, motor, speed, distance=None):
        print(f"Moving {motor} at speed {speed} for distance {distance}")

    def lock_servo(self, lock=True):
        action = "Locking" if lock else "Unlocking"
        print(f"{action} servo.")
