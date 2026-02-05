from pymavlink import mavutil
import threading
import time
import math

class WinchMavlink:
    """
    Handles MAVLink communication for the winch system.

    Args:
        winch: Reference to the winch system.
        cfg: Configuration object containing MAVLink parameters.
    """
    def __init__(self, winch, cfg):
        self.winch = winch
        self._cfg = cfg.mavlink
        self.link = None
        self.rngfnd = 0

        # Initialize MAVLink connection
        self.link = mavutil.mavlink_connection(self._cfg.port_name, autoreconnect = self._cfg.auto_reconnect)
        try:
            self.link = mavutil.mavlink_connection(
                self._cfg.port_name, autoreconnect=self._cfg.auto_reconnect
            )
            print("MAVLink connection initialized.")
        except Exception as e:
            print(f"Failed to initialize MAVLink connection: {e}")

    def _msg_request(self, message_id, refresh_rate):
        """
        Request a specific message stream from the MAVLink system.

        Args:
            message_id (int): MAVLink message ID to request.
            refresh_rate (int): Refresh rate in microseconds.
        """
        try:
            # Send command to request message stream
            self.link.mav.command_long_send(
                self.link.target_system,
                self.link.target_component,
                mavutil.mavlink.MAV_CMD_SET_MESSAGE_INTERVAL,
                0,
                message_id,
                refresh_rate,
                0, 0, 0, 0, 0
            )

            # Wait for acknowledgment
            response = self.link.recv_match(type = "COMMAND_ACK", blocking = True, timeout = 1)
            if response and response.command == mavutil.mavlink.MAV_CMD_SET_MESSAGE_INTERVAL:
                if response.result == mavutil.mavlink.MAV_RESULT_ACCEPTED:
                    print(f"Message ID {message_id}: Request accepted.")
                else:
                    print(f"Message ID {message_id}: Request rejected.")
            else:
                print(f"Message ID {message_id}: No response.")
        except Exception as e:
            print(f"Failed to request message ID {message_id}: {e}")

    def run(self):
        """
        Main loop to handle MAVLink messages.
        Processes RANGEFINDER messages to update the rangefinder distance.
        """
        try:
            self.link.wait_heartbeat()
            print(f"Heartbeat received from system {self.link.target_system}, component {self.link.target_component}.")
            
            # Request RANGEFINDER messages
            self._msg_request(mavutil.mavlink.MAVLINK_MSG_ID_RANGEFINDER, self._cfg.msg_interval_us)
            
            while True:
                msg = self.link.recv_match(blocking = False)
                if msg and msg.get_type() == "RANGEFINDER":
                    self.rngfnd = math.floor(msg.distance * 100)
                else:
                    time.sleep(0.1)
        except Exception as e:
            print(f"Error in MAVLink communication loop: {e}")
        finally:
            self.stop()
