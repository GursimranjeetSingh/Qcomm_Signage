#!/bin/bash

set -euo pipefail
IFS=$'\n\t'

# CONFIGURATION
DEB_URL="https://qcomm.co/signage_setups/devsignage.deb"
DEB_FILE="/tmp/devsignage.deb"
SERVICE_NAME="bootup"
SERVICE_FILE="/lib/systemd/system/${SERVICE_NAME}.service"
EXEC_COMMAND="digital_signage %U --no-sandbox"

# Detect user running the GUI (assumes UID 1000 or fallback to logname)
DEFAULT_USER=$(id -nu 1000 2>/dev/null || logname)
DEFAULT_GROUP=$(id -ng "$DEFAULT_USER")

SERVICE_USER="$DEFAULT_USER"
SERVICE_GROUP="$DEFAULT_GROUP"

# Function to check command success
check_success() {
    if [ $1 -ne 0 ]; then
        echo "❌ Error: $2"
        exit 1
    else
        echo "✅ Success: $3"
    fi
}

# Ensure root
if [[ "$EUID" -ne 0 ]]; then
    echo "⚠️ This script must be run as root."
    exit 1
fi

# Step 1: Download the .deb package
echo "🌐 Downloading .deb package..."
curl -fsSL "$DEB_URL" -o "$DEB_FILE"
check_success $? "Failed to download .deb from $DEB_URL" "Downloaded .deb to $DEB_FILE"

# Step 2: Install the .deb package
echo "📦 Installing package..."
dpkg -i "$DEB_FILE" > /dev/null 2>&1 || {
    echo "⚠️ dpkg failed, trying to fix dependencies..."
    apt-get install -f -y > /dev/null 2>&1
    dpkg -i "$DEB_FILE" > /dev/null 2>&1
}
check_success $? "Failed to install $DEB_FILE" "Installed $DEB_FILE successfully"

# Step 3: Create systemd service
echo "🛠️ Creating systemd service: $SERVICE_FILE"
cat <<EOF > "$SERVICE_FILE"
[Unit]
Description=Signage

[Service]
User=$SERVICE_USER
Group=$SERVICE_GROUP
Environment=DISPLAY=:0
ExecStart=$EXEC_COMMAND
Restart=always
RestartSec=10s
KillMode=process
TimeoutSec=infinity

[Install]
WantedBy=graphical.target
EOF

check_success $? "Failed to create service file" "Service file created at $SERVICE_FILE"

# Step 4: Reload, enable and start service
echo "🔄 Reloading systemd daemon..."
systemctl daemon-reload
check_success $? "Failed to reload systemd" "Systemd daemon reloaded"

echo "🚀 Restarting $SERVICE_NAME service..."
systemctl restart "$SERVICE_NAME"
check_success $? "Failed to restart $SERVICE_NAME" "$SERVICE_NAME service restarted"

echo "🔁 Enabling $SERVICE_NAME to start on boot..."
systemctl enable "$SERVICE_NAME"
check_success $? "Failed to enable $SERVICE_NAME" "$SERVICE_NAME enabled"

echo "📋 Checking service status..."
systemctl status "$SERVICE_NAME" --no-pager
