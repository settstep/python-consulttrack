#!/bin/sh

# Start ConsultTrack on Synology NAS.

APP_DIR="/volume1/projects/consulttrack"
PYTHON="$APP_DIR/venv/bin/python"
RUN_SCRIPT="$APP_DIR/serve.py"
PID_FILE="$APP_DIR/consulttrack.pid"
LOG_FILE="$APP_DIR/consulttrack.log"

cd "$APP_DIR" || exit 1

# Check whether ConsultTrack is already running.
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")

    if kill -0 "$PID" 2>/dev/null &&
       [ -r "/proc/$PID/cmdline" ] &&
       tr '\000' '\n' < "/proc/$PID/cmdline" |
       grep -Fxq "$RUN_SCRIPT"; then
        echo "ConsultTrack is already running (PID: $PID)."
        exit 0
    fi

    rm -f "$PID_FILE"
fi

# Load environment variables from the configuration file.
set -a
. /volume1/projects/consulttrack-config/consulttrack.env
set +a


# Start the application in the background.
nohup "$PYTHON" "$RUN_SCRIPT" \
    > "$LOG_FILE" 2>&1 < /dev/null &

PID=$!

# Store the process ID.
echo "$PID" > "$PID_FILE"

echo "ConsultTrack started (PID: $PID)."