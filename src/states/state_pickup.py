from states.state_terminate import Terminate

class PickUp:
    def __init__(self, winch):
        self.winch = winch

    def execute(self):
        print("Starting pickup operation...")
        while not self.is_pickup_complete():
            self.winch.move_motor("M1", speed=-50)
        self.winch.lock_servo(lock=True)
        return Terminate(self.winch)  # Transition to Terminate

    def is_pickup_complete(self):
        # Check if pickup is complete
        return True
