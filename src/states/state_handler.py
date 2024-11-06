from states.state_bootup import BootUp
from states.state_standby import StandBy
from states.state_delivery import Delivery
from states.state_pickup import PickUp
from states.state_terminate import Terminate

class WinchStateMachine:
    def __init__(self, winch):
        self.winch = winch
        self.state = BootUp(self.winch)  # Start with the boot-up state

    def run(self):
        while not isinstance(self.state, Terminate):
            self.state = self.state.execute()
