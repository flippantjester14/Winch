from flask import Flask, Response, request, jsonify
from flask_cors import CORS
import threading
import logging
import cv2
from service.winch_command import WinchCommand

class WinchServer:
    def __init__(self, winch):
        self.app = Flask(__name__)
        CORS(self.app, resources={r"/*": {"origins": "*"}})
        self.winch = winch
        self.command_lock = threading.Lock()
        self.command_buffer = []
        logging.basicConfig(level=logging.INFO)
        self._register_routes()

        # Initialize camera
        #self.camera = cv2.VideoCapture(0)  # Replace with correct device index if necessary
        self.camera = cv2.VideoCapture("rtsp://127.0.0.1:8554/devvideo0")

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
                if command == 'CMD_ACTION_DELIVERY_WINCH_DOWN':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_DOWN)
                elif command == 'CMD_ACTION_DELIVERY_WINCH_UP':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_UP)
                elif command == 'CMD_ACTION_PICKUP_WINCH_DOWN':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_PICKUP_WINCH_DOWN)
                elif command == 'CMD_ACTION_PICKUP_WINCH_UP':
                    self._add_to_buffer(WinchCommand.Command.CMD_ACTION_PICKUP_WINCH_UP)
                elif command == 'CMD_MODE_STANDBY':
                    self._add_to_buffer(WinchCommand.Command.CMD_MODE_STANDBY)
                elif command == 'CMD_MODE_DELIVERY':
                    self._add_to_buffer(WinchCommand.Command.CMD_MODE_DELIVERY)
                elif command == 'CMD_MODE_PICKUP':
                    self._add_to_buffer(WinchCommand.Command.CMD_MODE_PICKUP)
                elif command == 'Emergency_Reelout':
                    self._add_to_buffer(
                        WinchCommand.Command.CMD_MODE_REEL,
                        WinchCommand.Command.CMD_ACTION_REEL_WINCH_DOWN
                    )
                elif command == 'CALIBRATION':
                    self._add_to_buffer(
                        WinchCommand.Command.CMD_MODE_REEL,
                        WinchCommand.Command.CMD_ACTION_REEL_WINCH_UP
                    )
                else:
                    logging.error("Invalid command received")
                    return jsonify({'error': 'Invalid command'}), 400

                # Flush the buffer after adding all relevant commands
                self._flush_buffer()
                return jsonify({'status': 'Command sent successfully'}), 200

        @self.app.route('/api/winch/status', methods=['GET'])
        def get_status():
            status = {
                'state': str(self.winch.command.current_command),
                'rangefinder': str(self.winch.mav.rngfnd),
            }
            return jsonify(status)

        @self.app.route('/api/winch/current_command', methods=['GET'])
        def get_current_command():
            command = str(self.winch.command.current_command)
            return jsonify({'current_command': command})

        @self.app.route('/api/winch/set_distance', methods=['POST'])
        def set_distance():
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
                logging.info(f"Distance set to: {distance} cm")
                return jsonify({'status': 'Distance set successfully'}), 200

        @self.app.route('/video_feed')
        def video_feed():
            return Response(self.generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

    def generate_frames(self):
       while True:
            success, frame = self.camera.read()
            if not success:
               break
            else:
               # Convert frame to JPEG
               _, buffer = cv2.imencode('.jpg', frame)
               frame = buffer.tobytes()
               yield (b'--frame\r\n'
                      b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    def run(self, host='0.0.0.0', port=5000):
        """
        Run the Flask server.
        """
        self.app.run(host=host, port=port, debug=True)
