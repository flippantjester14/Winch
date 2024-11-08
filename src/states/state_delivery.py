import time
from enum import Enum, auto
from ..actions.winch_down import WinchDown
from ..actions.winch_up import WinchUp

class Delivery:
    def __init__(self, winch):
        self.winch = winch
        self.action_down = WinchDown(winch)
        self.action_up = WinchUp(winch)
    
    def start(self):
        """Set the initial sub-state for Delivery."""
        self.action_down.set_initial_sub_state()
        self.action_up.set_initial_sub_state()

    def winch_down(self):
        return self.action_down.execute()

    def winch_up(self):
        return self.action_up.execute()

