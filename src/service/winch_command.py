import time
import threading
from enum import Enum, auto

class WinchCommand:
    class Command(Enum):
        CMD_IDLE = auto()
        CMD_MODE_STANDBY = auto()
        CMD_MODE_DELIVERY = auto()
        CMD_MODE_PICKUP = auto()
        CMD_ACTION_DELIVERY_WINCH_DOWN = auto()
        CMD_ACTION_DELIVERY_WINCH_UP = auto()

    def __init__(self):
        self.press_count = 0
        self.last_press_time = None
        self.current_command = WinchCommand.Command.CMD_IDLE

        # Start button press listener in a background thread
        self.button_listener_thread = threading.Thread(target=self._listen_for_button_press, daemon=True)
        self.button_listener_thread.start()

    def _listen_for_button_press(self):
        """Simulate listening to button presses. Replace with actual button press handling."""
        while True:
            # Mock button press detection (Replace this with actual GPIO/button logic)
            input("Press Enter to simulate button press...\n")
            self._handle_button_press()

    def _handle_button_press(self):
        """Handle a single button press."""
        current_time = time.time()
        
        if self.last_press_time is None or (current_time - self.last_press_time > 3):
            # Reset the press count if more than 3 seconds have passed since the last press
            self.press_count = 0

        # Increment press count and update last press time
        self.press_count += 1
        self.last_press_time = current_time

        # Start the timer to check for the 3-second gap after the last press
        threading.Timer(3, self._process_command).start()

    def _process_command(self):
        """Process the command based on press count after a 3-second delay."""
        current_time = time.time()
        
        # If 3 seconds have passed since the last press, interpret the command
        if current_time - self.last_press_time >= 3:
            if self.press_count == 2:
                self.current_command = WinchCommand.Command.CMD_MODE_STANDBY
            elif self.press_count == 3:
                self.current_command = WinchCommand.Command.CMD_MODE_DELIVERY
            elif self.press_count == 4:
                self.current_command = WinchCommand.Command.CMD_MODE_PICKUP
            elif self.press_count == 5:
                self.current_command = WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_DOWN
            elif self.press_count == 6:
                self.current_command = WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_UP
            else:
                self.current_command = WinchCommand.Command.CMD_IDLE
            
            # Reset press count after processing the command
            self.press_count = 0
    
    def read_command(self):
        return self.current_command
