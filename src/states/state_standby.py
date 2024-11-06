from states.state_delivery import Delivery

class StandBy:
    def __init__(self, winch):
        self.winch = winch

    def execute(self):
        print("Entering standby mode...")
        self.winch.lock_servo(lock=False)
        return Delivery(self.winch)  # Transition to Delivery
