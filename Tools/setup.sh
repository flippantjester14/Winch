#!/bin/bash

# Update system and install required system packages (One-time setup)
echo "Updating system and installing required packages..."
sudo apt-get update
sudo apt-get install -y python3-venv pigpio python3-pigpio npm

# Navigate to the directory where the script is located
cd "$(dirname "$0")"

# Navigate to project root
cd ..

# Create Python virtual environment (One-time setup)
if [ ! -d "Tools/winch_env" ]; then
  echo "Creating Python virtual environment 'winch_env'..."
  python3 -m venv Tools/winch_env
else
  echo "Virtual environment 'winch_env' already exists. Skipping creation..."
fi

# Activate the virtual environment
source Tools/winch_env/bin/activate

# Install Python packages (One-time setup)
echo "Installing required Python packages..."
pip install numpy rpi-lgpio RPi.GPIO pyserial flask flask-cors pigpio

# Install npm dependencies (One-time setup)
echo "Installing npm dependencies..."
cd src/frontend
npm install
cd ../..

# Activate and enable pigpio service (One-time setup)
echo "Activating and enabling pigpio service..."
sudo systemctl start pigpiod
sudo systemctl enable pigpiod

# Add service to run main.py and npm on boot
SERVICE_FILE="/etc/systemd/system/winch_project.service"
if [ ! -f "$SERVICE_FILE" ]; then
  echo "Creating systemd service to run main.py and npm on boot..."
  sudo bash -c 'cat > /etc/systemd/system/winch_project.service <<EOF
[Unit]
Description=Winch Project Service
After=network.target pigpiod.service

[Service]
User=pi
WorkingDirectory='$(pwd)'/src/backend
ExecStart='$(pwd)'/Tools/winch_env/bin/python '$(pwd)'/src/backend/main.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF'
  sudo systemctl daemon-reload
  sudo systemctl enable winch_project.service
else
  echo "Systemd service already exists. Skipping creation..."
fi

# Add service to run npm on boot
NPM_SERVICE_FILE="/etc/systemd/system/winch_frontend.service"
if [ ! -f "$NPM_SERVICE_FILE" ]; then
  echo "Creating systemd service to run npm run dev on boot..."
  sudo bash -c 'cat > /etc/systemd/system/winch_frontend.service <<EOF
[Unit]
Description=Winch Frontend Service
After=network.target

[Service]
User=pi
WorkingDirectory='$(pwd)'/src/frontend
ExecStart=/usr/bin/npm run dev
Restart=always

[Install]
WantedBy=multi-user.target
EOF'
  sudo systemctl daemon-reload
  sudo systemctl enable winch_frontend.service
else
  echo "Systemd service for npm already exists. Skipping creation..."
fi

# Start the main Python script
echo "Starting main.py..."
sudo systemctl start winch_project.service

# Start the frontend service
echo "Starting frontend (npm run dev)..."
sudo systemctl start winch_frontend.service
