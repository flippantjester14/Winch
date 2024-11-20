from enum import Enum, auto

class PickupSubState(Enum):
    REELING_OUT = auto()
    WAITING_FOR_PICKUP = auto()
    REELING_IN = auto()
    COMPLETED = auto()

class PickUp:
    def __init__(self, winch):
        self.winch = winch
        self.sub_state = PickupSubState.REELING_OUT  # Start with the first sub-state
        self.motor_complete = True
'''
    def execute(self):
        """Execute based on the current sub-state."""

        if not self.motor_complete:
            return False
        
        if self.sub_state == PickupSubState.REELING_OUT:
            print("Pickup: Reeling out...")
            self.motor_complete = False
            self.winch.move_motor("M1", self._motor_complete_cb, speed=50, distance=100)
            # Transition to the next sub-state
            self.sub_state = PickupSubState.WAITING_FOR_PICKUP
            return False

        elif self.sub_state == PickupSubState.WAITING_FOR_PICKUP:
            print("Pickup: Waiting for pickup confirmation...")
            if self.is_pickup_ready():  # Assume this checks some condition
                self.sub_state = PickupSubState.REELING_IN
            return False

        elif self.sub_state == PickupSubState.REELING_IN:
            print("Pickup: Reeling in...")
            self.motor_complete = False
            self.winch.move_motor("M1", self._motor_complete_cb, speed=50)
            if self.is_pickup_complete():
                self.sub_state = PickupSubState.COMPLETED
            return False

        elif self.sub_state == PickupSubState.COMPLETED:
            print("Pickup: Completed, transitioning to standby.")
            self.winch.lock_switch()
            return True

    def is_pickup_ready(self):
        # Placeholder for checking if pickup is ready
        return True  # Replace with actual condition

    def is_pickup_complete(self):
        # Placeholder for checking if pickup is complete
        return True  # Replace with actual condition

    def _motor_complete_cb(self):
        self.motor_complete = True
'''