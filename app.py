from flask import Flask, request, jsonify
# from service.winch_control import Winch
from src.service.winch_control import Winch
import threading

# Create the Flask app
app = Flask(__name__)

# Initialize the winch system
winch = Winch()

# Start the winch in a separate thread
winch_thread = threading.Thread(target=winch.run, daemon=True)
winch_thread.start()

# Define API routes

# Route to send a command to the winch
@app.route('/api/winch/command', methods=['POST'])
def send_command():
    data = request.get_json()
    command = data.get('command')

    if command == 'winch_down':
        # Set the command for winch down
        winch.command.current_command = winch.command.Command.CMD_ACTION_DELIVERY_WINCH_DOWN
    elif command == 'winch_up':
        # Set the command for winch up
        winch.command.current_command = winch.command.Command.CMD_ACTION_DELIVERY_WINCH_UP
    elif command == 'standby':
        # Set to standby mode
        winch.command.current_command = winch.command.Command.CMD_MODE_STANDBY
    elif command == 'delivery':
        # Set to delivery mode
        winch.command.current_command = winch.command.Command.CMD_MODE_DELIVERY
    elif command == 'pickup':
        # Set to pickup mode
        winch.command.current_command = winch.command.Command.CMD_MODE_PICKUP
    else:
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
