import time
import threading
from enum import Enum, auto
from collections import deque

class WinchCommand:
    """
    Implements a command buffer for winch operations using a deque.

    Args:
        winch: Reference to the winch system.
        cfg: Configuration object containing buffer length.
    """
    class Command(Enum):
        """Enumeration of possible winch commands."""
        CMD_IDLE = auto()
        CMD_MODE_DELIVERY = auto()
        CMD_MODE_PICKUP = auto()
        CMD_MODE_STANDBY = auto()
        CMD_MODE_REEL = auto()
        CMD_MODE_HOME = auto()
        CMD_ACTION_DELIVERY_WINCH_DOWN = auto()
        CMD_ACTION_DELIVERY_WINCH_UP = auto()
        CMD_ACTION_DELIVERY_WINCH_DISTANCE = auto()
        CMD_ACTION_DELIVERY_WINCH_SPEED = auto()
        CMD_ACTION_PICKUP_WINCH_DOWN = auto()
        CMD_ACTION_PICKUP_WINCH_UP = auto()
        CMD_ACTION_PICKUP_WINCH_DISTANCE = auto()
        CMD_ACTION_REEL_WINCH_DOWN_PRESS = auto()
        CMD_ACTION_REEL_WINCH_DOWN_RELEASE = auto()
        CMD_ACTION_REEL_WINCH_UP_PRESS = auto()
        CMD_ACTION_REEL_WINCH_UP_RELEASE = auto()
        CMD_ACTION_REEL_WINCH_DISTANCE = auto()

    def __init__(self, winch, cfg):
        self.winch = winch
        self._cfg = cfg
        self.buffer = deque(maxlen = self._cfg.length)
        self.lock = threading.Lock()  # Ensure thread-safe operations

    def is_empty(self):
        """
        Check if the command buffer is empty.

        Returns:
            bool: True if the buffer is empty, False otherwise.
        """
        with self.lock:
            return len(self.buffer) == 0

    def read_command(self, n=1):
        """
        Read and remove commands from the buffer.

        Args:
            n (int): Number of commands to read. Defaults to 1.

        Returns:
            Command | list[Command] | None: The read command(s) or None if the buffer is empty.
        """
        with self.lock:
            if self.is_empty():
                return None

            items = [self.buffer.popleft() for _ in range(min(n, len(self.buffer)))]

            return items[0] if n == 1 else items

    def command_buffer(self, command):
        """
        Add a command to the buffer.

        Args:
            command (Command): The command to add.

        Returns:
            bool: True if the command was added successfully.
        """
        with self.lock:
            self.buffer.append(command)
        return True

    def clear_buffer(self):
        """
        Clear all commands from the buffer.
        """
        with self.lock:
            self.buffer.clear()
