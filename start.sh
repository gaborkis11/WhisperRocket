#!/bin/bash
# A script saját könyvtárának meghatározása (bárhonnan hívható)
SCRIPT_DIR="$(dirname "$(readlink -f "$0")")"
cd "$SCRIPT_DIR"

# Ellenőrzés: fut-e már az alkalmazás
# (az elejére horgonyozva: egy másik program, amelynek a parancssorában csak
# szerepel ez a szöveg, pl. egy szerkesztő, ne akadályozza az indulást)
if pgrep -f '^([^ ]*/)?python[0-9.]* whisper_gui\.py' > /dev/null; then
    echo "WhisperRocket már fut!"
    exit 0
fi

source venv/bin/activate
export LD_LIBRARY_PATH=`python -c 'import nvidia.cudnn; print(nvidia.cudnn.__path__[0])'`/lib:`python -c 'import nvidia.cublas; print(nvidia.cublas.__path__[0])'`/lib:$LD_LIBRARY_PATH

LOG=/tmp/whisper_stdout.log
LOCK="${XDG_RUNTIME_DIR:-/tmp}/whisperrocket-start.lock"
# Why (2026-12-10): the app has to come up by itself after a reboot, with nobody
# at the machine. At login something may not be ready yet (display, sound
# server, GPU), so a start that fails is tried again for START_RETRY_FOR
# seconds. The first version (2026-12-01, 4 attempts in 14 s) gave up before
# the USB microphone appeared, 28 s after login; the app itself no longer needs
# the microphone to start (microphone.py), this loop covers everything else.
# A crash after STARTUP_WINDOW seconds of running is not a failed start, and
# neither a clean exit (tray Quit, code 0) nor a SIGTERM (143, uninstall.sh)
# is ever retried, so the app can still be closed.
START_RETRY_FOR=1800
STARTUP_WINDOW=60
RETRY_DELAY=5

# Seconds since boot: the wall clock may jump at login, when NTP sets it
uptime_s() { local up; read -r up _ < /proc/uptime; echo "${up%%.*}"; }

# A subshell, not "bash -c '...'": its command line stays "bash start.sh", so
# the pgrep guard above does not mistake the retry loop for a running app
# (the settings restart execs start.sh while this loop still waits).
# trap '' HUP does what nohup did; python inherits the ignored signal.
(
    trap '' HUP
    # One loop at a time: between two attempts no app is running, so the pgrep
    # guard alone would let a second start.sh start a second app. Waiting a
    # little lets the settings restart through: there the old loop ends as soon
    # as its app has become this script. 9>&- keeps the lock out of the app.
    # Only a taken lock (exit code 1) stops this start, never a broken one.
    exec 9> "$LOCK"
    flock -w 10 9
    if [ $? -eq 1 ]; then
        echo "=== $(date '+%F %T') another start.sh is already starting the app"
        exit 0
    fi
    give_up_at=$(( $(uptime_s) + START_RETRY_FOR ))
    attempt=0
    # The file is gone once the app has been uninstalled between two attempts
    while [ -f whisper_gui.py ]; do
        attempt=$(( attempt + 1 ))
        echo "=== $(date '+%F %T') start attempt $attempt"
        started=$(uptime_s)
        PYTHONUNBUFFERED=1 python whisper_gui.py 9>&-
        rc=$?
        now=$(uptime_s)
        echo "=== $(date '+%F %T') exit code $rc after $(( now - started ))s"
        [ "$rc" -eq 0 ] || [ "$rc" -eq 143 ] && break
        [ $(( now - started )) -ge "$STARTUP_WINDOW" ] && break
        if [ "$now" -ge "$give_up_at" ]; then
            echo "=== $(date '+%F %T') giving up after $attempt attempts"
            break
        fi
        sleep "$RETRY_DELAY" 9>&-
    done
) < /dev/null >> "$LOG" 2>&1 &
echo "Whisper Speech-to-Text elindítva háttérben!"
echo "Tray ikon megjelenik a taskbar-on."
