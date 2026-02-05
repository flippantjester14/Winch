#!/bin/bash

set -e

USTREAMER_DIR="ustreamer"
USTREAMER_REPO="https://github.com/pikvm/ustreamer"
USTREAMER_SERVICE="ustreamer.service"

function install_dependencies() {
    echo "Installing dependencies..."
    sudo apt update
    sudo apt install -y git build-essential libjpeg-dev libevent-dev libbsd-dev
}

function clone_or_update_repo() {
    if [ -d "$USTREAMER_DIR" ]; then
        echo "ustreamer directory already exists. Pulling latest changes..."
        cd "$USTREAMER_DIR"
        git pull
        cd ..
    else
        echo "Cloning ustreamer repository..."
        git clone --depth=1 "$USTREAMER_REPO"
    fi
}

function build_ustreamer() {
    echo "Building ustreamer..."
    cd "$USTREAMER_DIR"
    if ! make; then
        echo "Error: Build failed. Please ensure all dependencies are installed."
        exit 1
    fi
    cd ..
}

function setup_systemd_service() {
    echo "Setting up systemd service for ustreamer..."
    cat <<EOF | sudo tee /etc/systemd/system/$USTREAMER_SERVICE
[Unit]
Description=uStreamer Service
After=network.target

[Service]
ExecStart=/home/pi/Winch/Tools/ustreamer/ustreamer --device=/dev/video0 --host=0.0.0.0 --port=8082
Restart=always
User=pi
Group=pi

[Install]
WantedBy=multi-user.target
EOF

    sudo systemctl daemon-reload
    sudo systemctl enable $USTREAMER_SERVICE
    sudo systemctl start $USTREAMER_SERVICE
    echo "Systemd service for ustreamer has been set up and started."
}

function main() {
    install_dependencies
    clone_or_update_repo
    build_ustreamer
    setup_systemd_service
}

main
