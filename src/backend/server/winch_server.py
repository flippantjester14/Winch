from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import logging

class WinchServer:
    def __init__(self, winch):
        # Initialize Flask and CORS
        self.app = Flask(__name__)
        CORS(self.app, resources={r"/*": {"origins": "*"}})

        # Set up logging
        logging.basicConfig(level=logging.INFO)

        # Set the winch instance and command lock
        self.winch = winch
        self.command_lock = threading.Lock()

        # Register API routes
        self._register_routes()

    def _register_routes(self):
        """Register all API routes for controlling the winch."""

        @self.app.route('/api/winch/command', methods=['POST'])
        def command_hook():
            data = request.get_json()
            command = data.get('command')

            # Send command with thread safety
            with self.command_lock:
                if winch.command.command_buffer():
                    return jsonify({'status': 'Command sent successfully'}), 200
                else:
                    return jsonify({'error': 'Invalid command'}), 400

        @self.app.route('/api/winch/status', methods=['GET'])
        def get_status():
            status = {
                'state': self.winch.handler.state,
                'is_busy': self.winch.busy,
            }
            return jsonify(status)

        @self.app.route('/api/winch/current_command', methods=['GET'])
        def get_current_command():
            command = str(self.winch.command.current_command)
            return jsonify({'current_command': command})

    def run(self, host='0.0.0.0', port=5000):
        """Run the Flask server to handle API requests."""
        self.app.run(host=host, port=port, debug=True)
