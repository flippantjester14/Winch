from states.state_standby import StandBy

class BootUp:
    def __init__(self, winch):
        self.winch = winch

    def execute(self):
        print("Booting up...")
        self.winch.log_action("Initializing system")
        return StandBy(self.winch)  # Transition to StandBy
