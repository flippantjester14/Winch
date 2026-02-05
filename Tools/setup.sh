#!/bin/bash

# Update system and install required system packages (One-time setup)
echo "Updating system and installing required system packages..."
sudo apt-get update

# Install python3-venv if not already installed
if ! dpkg -s python3-venv >/dev/null 2>&1; then
  echo "Installing python3-venv..."
  sudo apt-get install -y python3-venv
else
  echo "python3-venv is already installed."
fi

# Install pigpio and related packages
if ! dpkg -s pigpio python3-pigpio >/dev/null 2>&1; then
  echo "Installing pigpio and python3-pigpio..."
  sudo apt-get install -y pigpio python3-pigpio
else
  echo "pigpio and python3-pigpio are already installed."
fi

# Remove conflicting packages if they exist
if dpkg -s nodejs-legacy >/dev/null 2>&1; then
  echo "Removing nodejs-legacy to avoid conflicts..."
  sudo apt-get remove -y nodejs-legacy
fi

# Install nodejs and npm if not already installed
if ! dpkg -s nodejs npm >/dev/null 2>&1; then
  echo "Installing nodejs and npm..."
  sudo apt-get install -y nodejs npm
else
  echo "nodejs and npm are already installed."
fi

# Navigate to the directory where the script is located
cd "$(dirname "$0")"

# Navigate to project root
cd ..

# Create Python virtual environment (One-time setup)
if [ ! -d "Tools/winch_env" ]; then
  echo "Creating Python virtual environment 'winch_env'..."
  if ! python3 -m venv Tools/winch_env; then
    echo "Failed to create virtual environment. Please make sure python3-venv is installed."
    exit 1
  fi
else
  echo "Virtual environment 'winch_env' already exists. Skipping creation..."
fi

# Activate the virtual environment
if [ -f "Tools/winch_env/bin/activate" ]; then
  source Tools/winch_env/bin/activate
else
  echo "Failed to activate virtual environment. Please make sure it was created successfully."
  exit 1
fi

# Upgrade pip to avoid any compatibility issues
echo "Upgrading pip..."
pip install --upgrade pip

# Install Python packages (One-time setup)
echo "Installing required Python packages..."
pip install numpy rpi-lgpio RPi.GPIO pyserial flask flask-cors pigpio pymavlink

# Install npm dependencies (One-time setup)
echo "Installing npm dependencies..."
cd src/frontend
npm install
cd ../..

# Activate and enable pigpio service (One-time setup)
echo "Activating and enabling pigpio service..."
sudo systemctl enable pigpiod
sudo systemctl start pigpiod || echo "Failed to start pigpiod. Please check if pigpio is installed correctly."

# Add service to run main.py and npm on boot
SERVICE_FILE="/etc/systemd/system/winch_project.service"
if [ ! -f "$SERVICE_FILE" ]; then
  echo "Creating systemd service to run main.py on boot..."
  sudo bash -c 'cat > /etc/systemd/system/winch_project.service <<EOF
[Unit]
Description=Winch Project Service
After=network.target pigpiod.service

[Service]
User=pi
WorkingDirectory='$(pwd)'/src/backend
Environment="PYTHONPATH='$(pwd)'/Tools/winch_env/lib/python3.9/site-packages"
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
