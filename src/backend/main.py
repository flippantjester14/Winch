from service.winch_control import Winch
from server.winch_server import init_server, run_app #WinchServer
import threading

def main():
    # Initialize the winch system
    winch = Winch()

    # Start winch operation in a separate thread
    winch_thread = threading.Thread(target=winch.run, daemon=True)
    winch_thread.start()

    # Initialize and run the server
    #server = WinchServer(winch)
    #server.run()
    init_server(winch)
    run_app()

# Run the main function if this script is executed directly
if __name__ == "__main__":
    main()
