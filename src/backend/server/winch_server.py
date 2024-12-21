from flask import Flask, Response, request, jsonify
from flask_cors import CORS
import threading
import logging
from service.winch_command import WinchCommand
from service.winch_emergency import WinchEmergency

class WinchServer:
    def __init__(self, winch):
        self.app = Flask(__name__)
        CORS(self.app, resources={r"/*": {"origins": "*"}})
        self.winch = winch
        self.command_lock = threading.Lock()
        self.command_buffer = []
        #logging.basicConfig(level=logging.INFO)
        #logging.basicConfig(level=logging.WARNING)
        logging.getLogger('werkzeug').setLevel(logging.WARNING)
        self._register_routes()

    def _add_to_buffer(self, *commands):
        """
        Append multiple commands to the buffer.
        """
        self.command_buffer.extend(commands)

    def _flush_buffer(self):
        """
        Send all commands from the buffer to the winch's command buffer.
        """
        for command in self.command_buffer:
            self.winch.command.command_buffer(command)
        self.command_buffer.clear()

    def _register_routes(self):
        """
        Register all API routes for the server.
        """
        @self.app.route('/api/winch/command', methods=['POST'])
        def send_command():
            data = request.get_json()
            command = data.get('command')

            with self.command_lock:
                print("Command received")
                if command == 'CMD_ACTION_DELIVERY_WINCH_DOWN':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_DOWN)
                elif command == 'CMD_ACTION_DELIVERY_WINCH_UP':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_UP)
                elif command == 'CMD_ACTION_PICKUP_WINCH_DOWN':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_PICKUP_WINCH_DOWN)
                elif command == 'CMD_ACTION_PICKUP_WINCH_UP':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_PICKUP_WINCH_UP)
                elif command == 'CMD_ACTION_REEL_WINCH_DOWN_PRESS':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_REEL_WINCH_DOWN_PRESS)
                elif command == 'CMD_ACTION_REEL_WINCH_DOWN_RELEASE':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_REEL_WINCH_DOWN_RELEASE)
                elif command == 'CMD_ACTION_REEL_WINCH_UP_PRESS':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_REEL_WINCH_UP_PRESS)
                elif command == 'CMD_ACTION_REEL_WINCH_UP_RELEASE':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_REEL_WINCH_UP_RELEASE)
                elif command == 'CMD_MODE_STANDBY':
                    self._add_to_buffer(WinchCommand.Command.CMD_MODE_STANDBY)
                elif command == 'CMD_MODE_DELIVERY':
                    self._add_to_buffer(WinchCommand.Command.CMD_MODE_DELIVERY)
                elif command == 'CMD_MODE_PICKUP':
                    self._add_to_buffer(WinchCommand.Command.CMD_MODE_PICKUP)
                elif command == 'CMD_MODE_HOME':
                    self._add_to_buffer(WinchCommand.Command.CMD_MODE_HOME)
                elif command == 'CMD_MODE_REEL':
                    self._add_to_buffer(WinchCommand.Command.CMD_MODE_REEL)
                else:
                    logging.error("Invalid command received")
                    return jsonify({'error': 'Invalid command'}), 400

                # Flush the buffer after adding all relevant commands
                self._flush_buffer()
                return jsonify({'status': 'Command sent successfully'}), 200

        @self.app.route('/api/winch/status', methods=['GET'])
        def get_status():
            status = {
                'STATE': str(self.winch.handler.state).replace('State.STATE_', ''),
                'RANGEFINDER (cm)': str(self.winch.mav.rngfnd),
                'HOME': 'Detected' if self.winch.is_home() else 'Not detected',
                'MOTOR ROTATION': 'Rotating' if not self.winch.motor_control.is_motor_operation_complete() else 'Idle',
                'WINCH POS (cm)': str(-self.winch.winch_pos),
                'MOTOR LOCK': 'Locked' if self.winch.servo_control.state == 1 else 'Open',
                'DELIVERY DISTANCE (cm)': str(self.winch.handler.delivery.delivery_cm),
                'PICKUP DISTANCE (cm)': str(self.winch.handler.pickup.pickup_cm),
                'CURRENT (M1)': str(self.winch.current),
            }
            return jsonify(status)

        @self.app.route('/api/winch/current_command', methods=['GET'])
        def get_current_command():
            command = str(self.winch.command.current_command)
            return jsonify({'current_command': command})

        @self.app.route('/api/winch/set_pic_distance', methods=['POST'])
        def set_pic_distance():
            data = request.get_json()
            distance = data.get('distance')

            if not isinstance(distance, (int, float)) or distance <= 0:
                return jsonify({'error': 'Invalid distance'}), 400

            with self.command_lock:
                self._add_to_buffer(
                    WinchCommand.Command.CMD_ACTION_PICKUP_WINCH_DISTANCE,
                    distance
                )
                self._flush_buffer()
                #logging.info(f"Distance set to: {distance} cm")
                return jsonify({'status': 'Distance set successfully for Pickup Mode'}), 200

        @self.app.route('/api/winch/set_del_distance', methods=['POST'])
        def set_del_distance():
            data = request.get_json()
            distance = data.get('distance')

            if not isinstance(distance, (int, float)) or distance <= 0:
                return jsonify({'error': 'Invalid distance'}), 400

            with self.command_lock:
                self._add_to_buffer(
                    WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_DISTANCE,
                    distance
                )
                self._flush_buffer()
                #logging.info(f"Distance set to: {distance} cm")
                return jsonify({'status': 'Distance set successfully for Delivery Mode'}), 200

        @self.app.route('/api/winch/set_speed', methods=['POST'])
        def set_speed():
            data = request.get_json()
            speed = data.get('speed')

            if not isinstance(speed, (int, float)) or speed <= 0 or speed >= 3:
                return jsonify({'error': 'Invalid speed'}), 400

            with self.command_lock:
                self._add_to_buffer(
                    WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_SPEED,
                    speed
                )
                self._flush_buffer()
                #logging.info(f"Speed set to: {speed} cm")
                return jsonify({'status': 'Speed set successfully'}), 200

        @self.app.route('/api/winch/emergency', methods=['POST'])
        def emergency_command():
            data = request.get_json()
            command = data.get('command')

            with self.command_lock:
                if command == 'Emergency_Reelout':
                    print("Emergency_Reelout received")
                    self.winch.emergency.start(WinchEmergency.State.STATE_REELOUT)
                else:
                    #logging.error("Invalid command received")
                    return jsonify({'error': 'Invalid command'}), 400

                # Flush the buffer after adding all relevant commands
                self._flush_buffer()
                return jsonify({'status': 'Emergency command sent successfully'}), 200

        @self.app.route('/video_feed')
        def video_feed():
            # Proxy the ustreamer video feed
            return Response(self.stream_ustreamer(), mimetype='multipart/x-mixed-replace; boundary=frame')

        @self.app.route('/api/winch/stop', methods=['POST'])
        def emergency_stop():
            with self.command_lock:
                print("Emergency Stop command received")
                self._add_to_buffer(WinchCommand.Command.CMD_EMERGENCY_STOP)
                self._flush_buffer()
        return jsonify({'status': 'Emergency stop initiated'}), 200
        
    def stream_ustreamer(self):
        url = "http://10.42.0.1:8082/stream?dual_final_frames=1&extra_headers=1&advance_headers=1"
        response = requests.get(url, stream=True)
        for chunk in response.iter_content(chunk_size=1024):
            yield chunk

    def run(self, host='0.0.0.0', port=5000):
        """
        Run the Flask server.
        """
        self.app.run(host=host, port=port, debug=False)
