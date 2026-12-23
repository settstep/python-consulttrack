#!/bin/sh

# Stop ConsultTrack using its stored process ID.

APP_DIR="/volume1/projects/consulttrack"
RUN_SCRIPT="$APP_DIR/serve.py"
PID_FILE="$APP_DIR/consulttrack.pid"

if [ ! -f "$PID_FILE" ]; then
    echo "No ConsultTrack PID file found."
    exit 1
fi

PID=$(cat "$PID_FILE")

# Verify that the PID belongs to ConsultTrack.
if ! kill -0 "$PID" 2>/dev/null ||
   [ ! -r "/proc/$PID/cmdline" ] ||
   ! tr '\000' '\n' < "/proc/$PID/cmdline" |
     grep -Fxq "$RUN_SCRIPT"; then

    echo "No matching ConsultTrack process found."
    rm -f "$PID_FILE"
    exit 1
fi

# Request graceful shutdown.
kill "$PID"

echo "Stop signal sent to ConsultTrack (PID: $PID)."

rm -f "$PID_FILE"