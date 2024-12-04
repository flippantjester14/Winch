from pymavlink import mavutil
import threading


class WinchMavlink:
    def __init__(self, winch):
        self.winch = winch
        self.link = mavutil.mavlink_connection("/dev/ttyAMA0", baud=115200)
        self.rngfnd = 0
        mav_thread = threading.Thread(target=self._mav_receiver)
        mav_thread.start()

    def _msg_request(self, id, refresh_rate):
        # Define command_long_encode message to send MAV_CMD_SET_MESSAGE_INTERVAL command
        message = self.link.mav.command_long_encode(
            self.link.target_system,  # Target system ID
            self.link.target_component,  # Target component ID
            mavutil.mavlink.MAV_CMD_SET_MESSAGE_INTERVAL,  # ID of command to send
            0,  # Confirmation
            id,  # param1: Message ID to be streamed
            refresh_rate, # param2: Interval in microseconds
            0,       # param3 (unused)
            0,       # param4 (unused)
            0,       # param5 (unused)
            0,       # param5 (unused)
            0        # param6 (unused)
            )
        # Send the COMMAND_LONG
        self.link.mav.send(message)
        # Wait for a response (blocking) to the MAV_CMD_SET_MESSAGE_INTERVAL command and print result
        response = self.link.recv_match(type='COMMAND_ACK', blocking=True)
        if response and response.command == mavutil.mavlink.MAV_CMD_SET_MESSAGE_INTERVAL and response.result == mavutil.mavlink.MAV_RESULT_ACCEPTED:
            print(f"{id}: Command request accepted")
        else:
            print(f"{id}: Command request failed")

    def _mav_receiver(self):
        # Wait for the first heartbeat to set the system and component ID of remote system for the link
        self.link.wait_heartbeat()
        print("Heartbeat from system (system %u component %u)" % (self.link.target_system, self.link.target_component))
        self._msg_request(mavutil.mavlink.MAVLINK_MSG_ID_RANGEFINDER, 1000000)
        while True:
            msg = self.link.recv_match()
            if not msg:
                time.sleep(0.1)
            if msg.get_type() == 'RANGEFINDER:
                self.rngfnd = msg.distance
                print(f"Distance: {self.rngfnd}")
            time.sleep(1)
