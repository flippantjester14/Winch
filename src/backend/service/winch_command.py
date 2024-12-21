import time
import threading
from enum import Enum, auto
from collections import deque

class WinchCommand:
    class Command(Enum):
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
        CMD_EMERGENCY_STOP = auto()

    def __init__(self, winch):
        self.winch = winch
        self.buffer = deque(maxlen=16)

    def is_empty(self):
        """Check if the buffer is empty."""
        return len(self.buffer) == 0

    def read_command(self, n=1):
        if self.is_empty():
            return None

        items = [self.buffer.popleft() for _ in range(min(n, len(self.buffer)))]

        return items[0] if n == 1 else items

    def command_buffer(self, command):
        self.buffer.append(command)
        return True

    def clear_buffer(self):
        self.buffer.clear()
