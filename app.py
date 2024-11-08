from flask import Flask, request, jsonify
from flask_cors import CORS
from src.service.winch_control import Winch
from src.service.winch_command import WinchCommand  # Import WinchCommand
import threading
import logging

# Create the Flask app
app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Set up logging
logging.basicConfig(level=logging.INFO)

# Initialize the winch system
winch = Winch()
winch_thread = threading.Thread(target=winch.run, daemon=True)
winch_thread.start()
command_lock = threading.Lock()
# Define API routes

# Route to send a command to the winch
@app.route('/api/winch/command', methods=['POST'])
def send_command():
    data = request.get_json()
    command = data.get('command')

    # Make sure the command is valid
    if command not in [cmd.name for cmd in WinchCommand.Command]:
        logging.error("Invalid command received")
        return jsonify({'error': 'Invalid command'}), 400

    # Set the command in the winch object
    with command_lock:
        if command == 'CMD_ACTION_DELIVERY_WINCH_DOWN':
            winch.command.set_command(WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_DOWN)
            logging.info("Command received: Winch Down")
        elif command == 'CMD_ACTION_DELIVERY_WINCH_UP':
            winch.command.set_command(WinchCommand.Command.CMD_ACTION_DELIVERY_WINCH_UP)
            logging.info("Command received: Winch Up")
        elif command == 'CMD_MODE_STANDBY':
            winch.command.set_command(WinchCommand.Command.CMD_MODE_STANDBY)
            logging.info("Command received: Standby")
        elif command == 'CMD_MODE_DELIVERY':
            winch.command.set_command(WinchCommand.Command.CMD_MODE_DELIVERY)
            logging.info("Command received: Delivery")
        elif command == 'CMD_MODE_PICKUP':
            winch.command.set_command(WinchCommand.Command.CMD_MODE_PICKUP)
            logging.info("Command received: Pickup")
        else:
            logging.error("Invalid command received")
            return jsonify({'error': 'Invalid command'}), 400

    return jsonify({'status': 'Command sent successfully'}), 200

# Route to get the current state of the winch
@app.route('/api/winch/status', methods=['GET'])
def get_status():
    status = {
        'state': winch.handler.state,
        'is_busy': winch.busy,
    }
    return jsonify(status)

# Route to get current command
@app.route('/api/winch/current_command', methods=['GET'])
def get_current_command():
    command = str(winch.command.current_command)
    return jsonify({'current_command': command})

# Run the app
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
