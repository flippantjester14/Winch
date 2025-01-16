import threading
import argparse
from service.winch_config import WinchConfigManager, Config
from service.winch_control import Winch
from service.winch_emergency import WinchEmergency
from service.winch_mav import WinchMavlink
from server.winch_server import WinchServer

def thread_init(cfg: Config) -> None:
    """
    Initializes the winch system and its subsystems, then starts threads for independent operations.

    Args:
        cfg (Config): Configuration object containing system settings.

    Returns:
        Winch: The initialized Winch object.
    """
    # Initialize the main winch system
    winch = Winch(cfg)

    # Initialize emergency system
    winch.emergency = WinchEmergency(winch, cfg)

    # Initialize mavlink system
    winch.mav = WinchMavlink(winch, cfg)

    # Create a shared event for emergency operations
    winch.emergency_event = threading.Event()

    # Create threads for different subsystems
    winch_thread = threading.Thread(target=winch.run, daemon = True)
    emergency_thread = threading.Thread(target=winch.emergency.run, daemon = True)
    mav_thread = threading.Thread(target=winch.mav.run, daemon = True)

    # Start the threads
    winch_thread.start()
    emergency_thread.start()
    mav_thread.start()

    return winch

def main():
    """
    Main entry point of the application. Parses arguments, initializes the system, 
    and starts the server for external interactions.
    """
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Winch System")
    parser.add_argument(
        "--config",
        type=str,
        default="../../Tools/config/config.yaml"
    )
    args = parser.parse_args()

    # Load the configuration from the specified file
    cfg_manager = WinchConfigManager(config_file=args.config)
    config = cfg_manager.get_config()

    # Initialize the winch system and its threads
    winch = thread_init(cfg = config)

    # Initialize and start the server
    server = WinchServer(winch)
    server.run()

# Run the main function if this script is executed directly
if __name__ == "__main__":
    main()
