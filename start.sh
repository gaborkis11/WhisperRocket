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
# Why (2026-12-10): the app has to be there after a reboot and after a crash,
# with nobody at the machine. At login something may not be ready yet (display,
# sound server, GPU), and the first version of this loop (2026-12-01, 4 attempts
# in 14 s, nothing after a longer run) gave up before the USB microphone
# appeared, 28 s after login. So every unexpected exit is followed by a new
# start, whenever it happens. Only a clean exit (tray Quit, code 0) and a
# SIGTERM (143: uninstall.sh, the end of the session) stop the app for good.
#
# The delay is short at first and SLOW_DELAY once the app has been failing for
# FAST_RETRY_FOR seconds, so an app that cannot work does not keep the machine
# busy, and still comes back within a minute when the cause is gone. A run of
# that length ends the series: the next crash gets the short delay again.
RETRY_DELAY=5
SLOW_DELAY=60
FAST_RETRY_FOR=300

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
    failing_since=$(uptime_s)
    attempt=0
    # uninstall.sh removes the venv and leaves this folder: without the check an
    # uninstall between two attempts would leave this loop running for good
    while [ -d venv ]; do
        attempt=$(( attempt + 1 ))
        echo "=== $(date '+%F %T') start attempt $attempt"
        started=$(uptime_s)
        PYTHONUNBUFFERED=1 python whisper_gui.py 9>&-
        rc=$?
        now=$(uptime_s)
        echo "=== $(date '+%F %T') exit code $rc after $(( now - started ))s"
        [ "$rc" -eq 0 ] || [ "$rc" -eq 143 ] && break
        if [ $(( now - started )) -ge "$FAST_RETRY_FOR" ]; then
            failing_since=$now
            attempt=0
        fi
        delay=$RETRY_DELAY
        [ $(( now - failing_since )) -ge "$FAST_RETRY_FOR" ] && delay=$SLOW_DELAY
        sleep "$delay" 9>&-
    done
) < /dev/null >> "$LOG" 2>&1 &
echo "Whisper Speech-to-Text elindítva háttérben!"
echo "Tray ikon megjelenik a taskbar-on."
