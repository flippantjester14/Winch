from states.state_pickup import PickUp

class Delivery:
    def __init__(self, winch):
        self.winch = winch

    def execute(self):
        print("Starting delivery operation...")
        self.winch.lock_servo(lock=False)
        self.winch.move_motor("M1", speed=50, distance=100)
        return PickUp(self.winch)  # Transition to PickUp
