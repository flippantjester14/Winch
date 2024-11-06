class Terminate:
    def __init__(self, winch):
        self.winch = winch

    def execute(self):
        print("Terminating operation...")
        self.winch.log_action("System shutting down.")
        return self  # No further transitions
