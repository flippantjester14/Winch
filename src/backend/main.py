from service.winch_control import Winch
from service.winch_emergency import WinchEmergency
from service.winch_mav import WinchMavlink
from server.winch_server import WinchServer
import threading

def thread_init():
    # Initialize the winch system
    winch = Winch()

    # Initialize emergency system
    winch.emergency = WinchEmergency(winch)

    # Initialize mavlink system
    winch.mav = WinchMavlink(winch)

    # Create thread event
    winch.emergency_event = threading.Event()

    # Create required threads
    winch_thread = threading.Thread(target=winch.run, daemon = True)
    emergency_thread = threading.Thread(target=winch.emergency.run, daemon = True)
    mav_thread = threading.Thread(target=winch.mav.run, daemon = True)

    winch.stop_event = threading.Event()

    # Start threads
    winch_thread.start()
    emergency_thread.start()
    mav_thread.start()

    return winch

def main():

    winch = thread_init()

    # Initialize and run the server
    server = WinchServer(winch)
    server.run()

# Run the main function if this script is executed directly
if __name__ == "__main__":
    main()
