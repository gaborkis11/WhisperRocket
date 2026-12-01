#!/bin/bash
# A script saját könyvtárának meghatározása (bárhonnan hívható)
SCRIPT_DIR="$(dirname "$(readlink -f "$0")")"
cd "$SCRIPT_DIR"

# Ellenőrzés: fut-e már az alkalmazás
if pgrep -f "python whisper_gui.py" > /dev/null; then
    echo "WhisperRocket már fut!"
    exit 0
fi

source venv/bin/activate
export LD_LIBRARY_PATH=`python -c 'import nvidia.cudnn; print(nvidia.cudnn.__path__[0])'`/lib:`python -c 'import nvidia.cublas; print(nvidia.cublas.__path__[0])'`/lib:$LD_LIBRARY_PATH

LOG=/tmp/whisper_stdout.log
# Why (2026-12-01): since 2026-11-29 the login autostart dies ~0.7 s in, right
# after the imports, while a later manual start works - something is not ready
# yet at login. The log used to be overwritten on every start, so the next
# manual start erased the traceback. Now it is appended (one separator line
# per attempt), and a start that fails within STARTUP_WINDOW seconds is
# retried. A clean exit (tray Quit, code 0) or one after a long run is never
# retried, so the app can still be closed.
MAX_ATTEMPTS=4
STARTUP_WINDOW=15
RETRY_DELAY=4

# A subshell, not "bash -c '...'": its command line stays "bash start.sh", so
# the pgrep guard above does not mistake the retry loop for a running app
# (the settings restart execs start.sh while this loop still waits).
# trap '' HUP does what nohup did; python inherits the ignored signal.
(
    trap '' HUP
    for attempt in $(seq 1 "$MAX_ATTEMPTS"); do
        echo "=== $(date '+%F %T') start attempt $attempt/$MAX_ATTEMPTS"
        started=$(date +%s)
        PYTHONUNBUFFERED=1 python whisper_gui.py
        rc=$?
        ran=$(( $(date +%s) - started ))
        echo "=== $(date '+%F %T') exit code $rc after ${ran}s"
        [ "$rc" -eq 0 ] && break
        [ "$ran" -ge "$STARTUP_WINDOW" ] && break
        [ "$attempt" -lt "$MAX_ATTEMPTS" ] && sleep "$RETRY_DELAY"
    done
) < /dev/null >> "$LOG" 2>&1 &
echo "Whisper Speech-to-Text elindítva háttérben!"
echo "Tray ikon megjelenik a taskbar-on."
