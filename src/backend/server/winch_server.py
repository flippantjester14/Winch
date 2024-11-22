from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import logging
from service.winch_command import WinchCommand

# Flask app and global variables
#app = Flask(__name__)
#CORS(app, resources={r"/*": {"origins": "*"}})

app = None

# if app == None:
#     app = Flask(__name__)
#     CORS(app, resources={r"/*": {"origins": "*"}})
#     print("init app")

winch = None  # Placeholder for the Winch instance
command_lock = None #threading.Lock()

# Set up logging
logging.basicConfig(level=logging.INFO)

def init_server(winch_instance):
    """
    Initialize the global winch instance.
    """
    global app
    # Flask app and global variables
    app = Flask(__name__)
    CORS(app, resources={r"/*": {"origins": "*"}})

    global command_lock
    command_lock = threading.Lock()

    global winch
    winch = winch_instance
    register_routes(app)

#@app.route('/api/winch/command', methods=['POST'])
def send_command():
    data = request.get_json()
    command = data.get('command')

    # Validate and process the command
    #if command not in [cmd.name for cmd in winch.command.Command]:
        #logging.error(f"Invalid command: {command}")
        #return jsonify({'error': 'Invalid command'}), 400

    with command_lock:
        if command == 'CMD_ACTION_DELIVERY_WINCH_DOWN':
            winch.command.command_buffer(WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_DOWN)
            logging.info("Command received: Winch Down")
        elif command == 'CMD_ACTION_DELIVERY_WINCH_UP':
            winch.command.command_buffer(WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_UP)
            logging.info("Command received: Winch Up")
        elif command == 'CMD_ACTION_PICKUP_WINCH_DOWN':
            winch.command.command_buffer(WinchCommand.Command.CMD_ACTION_PICKUP_WINCH_DOWN)
            logging.info("Command received: Winch Down")
        elif command == 'CMD_ACTION_PICKUP_WINCH_UP':
            winch.command.command_buffer(WinchCommand.Command.CMD_ACTION_PICKUP_WINCH_UP)
            logging.info("Command received: Winch Up")
        elif command == 'CMD_MODE_STANDBY':
            winch.command.command_buffer(WinchCommand.Command.CMD_MODE_STANDBY)
            logging.info("Command received: Standby")
        elif command == 'CMD_MODE_DELIVERY':
            winch.command.command_buffer(WinchCommand.Command.CMD_MODE_DELIVERY)
            logging.info("Command received: Delivery")
        elif command == 'CMD_MODE_PICKUP':
            winch.command.command_buffer(WinchCommand.Command.CMD_MODE_PICKUP)
            logging.info("Command received: Pickup")
        elif command == 'Emergency_Reelout':
            winch.command.command_buffer(WinchCommand.Command.CMD_MODE_REEL)
            winch.command.command_buffer(WinchCommand.Command.CMD_ACTION_REEL_WINCH_DOWN)
            logging.info("Command received: Emergency reelout")
        elif command == 'CALIBRATION':
            winch.command.command_buffer(WinchCommand.Command.CMD_MODE_REEL)
            winch.command.command_buffer(WinchCommand.Command.CMD_ACTION_REEL_WINCH_UP)
            logging.info("Command received: Calibration")
        else:
            logging.error("Invalid command received")
            return jsonify({'error': 'Invalid command'}), 400

    return jsonify({'status': 'Command sent successfully'}), 200

#@app.route('/api/winch/status', methods=['GET'])
def get_status():
    status = {
        'state': str(winch.handler.state),
        'is_busy': winch.busy,
    }
    return jsonify(status)

#@app.route('/api/winch/current_command', methods=['GET'])
def get_current_command():
    command = str(winch.command.current_command)
    return jsonify({'current_command': command})

# Route to get the current state of the winch
#@app.route('/api/winch/set_distance', methods=['POST'])
def set_distance():
    data = request.get_json()
    distance = data.get('distance')

    if not isinstance(distance, (int, float)) or distance <= 0:
        return jsonify({'error': 'Invalid distance'}), 400

    with command_lock:
        # winch.distance = distance  # Set the distance in the winch object
        #buf = (WinchCommand.Command.CMD_MODE_SET_DISTANCE, distance)
        winch.command.command_buffer(WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_DISTANCE)
        winch.command.command_buffer(distance)
        #time.sleep(0.1)
        # winch.command.set_command(distance)
        logging.info(f'Distance set to: {distance} cm')

    return jsonify({'status': 'Distance set successfully'}), 200

def register_routes(app: Flask):
    # Register all routes for this API
    print("Registering routes...")
    app.route('/api/winch/status', methods=['GET'])(get_status)
    app.route('/api/winch/command', methods=['POST'])(send_command)
    app.route('/api/winch/current_command', methods=['GET'])(get_current_command)
    app.route('/api/winch/set_distance', methods=['POST'])(set_distance)
    print("Routes registered successfully.")

def run_app(host='0.0.0.0', port=5000):
    """
    Run the Flask app.
    """
    global app
    app.run(host=host, port=port, debug=True)



'''from flask import Flask, request, jsonify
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
                if self.winch.command.command_buffer(command):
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
        while True:
            self.app.run(host=host, port=port, debug=False)
'''
