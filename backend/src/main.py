from states.state_handler import WinchStateMachine
from service.winch_control import Winch

if __name__ == "__main__":
    winch = Winch()
    winch.run()
