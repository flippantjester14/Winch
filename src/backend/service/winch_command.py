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
        self.process_timer = None
        self.delete_c = 0

        # Start button press listener in a background thread
        # self.button_listener_thread = threading.Thread(target=self._listen_for_button_press, daemon=True)
        # self.button_listener_thread.start()

    def _listen_for_button_press(self):
        """Simulate listening to button presses. Replace with actual button press handling."""
        while True:
            # Mock button press detection (Replace this with actual GPIO/button logic)
            input("Press Enter to simulate button press...\n")
            self._handle_button_press()

    def _handle_button_press(self):
        """Handle a single button press."""
        self.press_count += 1
        self.last_press_time = time.time()

        # Cancel any existing timer if another press is detected within 3 seconds
        if self.process_timer is not None:
            self.process_timer.cancel()

        # Start a new timer to wait for 3 seconds after the last press
        self.process_timer = threading.Timer(3, self._process_command)
        self.process_timer.start()

    def _process_command(self):
        """Process the command based on press count after a 3-second delay."""
        current_time = time.time()
        self.delete_c = self.delete_c + 1
        if self.delete_c == 1:
            self.press_count = 3
        elif self.delete_c == 2:
            self.press_count = 5
        elif self.delete_c == 3:
            self.press_count = 6
            self.delete_c = -2
        else:
            return
        # If 3 seconds have passed since the last press, interpret the command
        #if current_time - self.last_press_time >= 3:
        if self.press_count == 2:
            print("Command received: STANDBY")
            self.current_command = WinchCommand.Command.CMD_MODE_STANDBY
        elif self.press_count == 3:
            print("Command received: DELIVERY")
            self.current_command = WinchCommand.Command.CMD_MODE_DELIVERY
        elif self.press_count == 4:
            print("Command received: PICKUP")
            self.current_command = WinchCommand.Command.CMD_MODE_PICKUP
        elif self.press_count == 5:
            print("Command received: ACTION_DELIVERY_WINCH_DOWN")
            self.current_command = WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_DOWN
        elif self.press_count == 6:
            print("Command received: ACTION_DELIVERY_WINCH_UP")
            self.current_command = WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_UP
        else:
            print("Command received: STANDBY")
            self.current_command = WinchCommand.Command.CMD_IDLE
            
            # Reset press count after processing the command
        print(f"Press count: {self.press_count}")
        self.press_count = 0
    
    def read_command(self):
        cmd = self.current_command
        if cmd != WinchCommand.Command.CMD_IDLE:
            print(f"Command not idle: {cmd}")
        else:
            print("Command idle")
        # self.current_command = WinchCommand.Command.CMD_IDLE
        return cmd


    def set_command(self, cd):
        """Set the current command directly, bypassing button presses."""
        self.current_command = cd
        print(f"Command set: {self.current_command}")

    def command_buffer(self, command):
        self.current_command = command
        return True
