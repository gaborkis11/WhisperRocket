#!/usr/bin/env python3
"""
start.sh brings the app up even if the first starts fail, brings it back after a
crash, and lets it be closed.

Runs the real start.sh in a temporary folder with a stand-in app under another
name, so a running WhisperRocket neither disturbs this test nor is disturbed by
it. Only the paths and the waiting times are replaced in the copy.

Standard library only. Linux (pgrep, flock, /proc/uptime); skipped elsewhere.

    python3 tests/test_start_script.py
"""
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

if not sys.platform.startswith("linux") or not shutil.which("flock") \
        or not shutil.which("pgrep"):
    print("SKIP  start.sh test needs Linux with flock and pgrep")
    sys.exit(0)

passed = 0
failed = 0


def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name}  {detail}")


def wait_for(condition, seconds=15.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if condition():
            return True
        time.sleep(0.05)
    return condition()


# The plan file holds one action per start: exit:<code>, run, or
# crash:<seconds>:<signal>. "run" lives until a "quit" or "restart" file shows up.
APP = '''
import os, sys, time
from pathlib import Path
plan = Path("plan").read_text().split()
runs = Path("runs")
n = len(runs.read_text()) if runs.exists() else 0
runs.write_text("x" * (n + 1))
action = plan[min(n, len(plan) - 1)].split(":")
if action[0] == "exit":
    sys.exit(int(action[1]))
if action[0] == "crash":
    time.sleep(float(action[1]))
    os.kill(os.getpid(), int(action[2]))
Path("pid").write_text(str(os.getpid()))
while True:
    if os.path.exists("quit"):
        sys.exit(0)
    if os.path.exists("restart"):
        os.remove("restart")
        os.execv("/bin/bash", ["bash", os.path.abspath("start.sh")])
    time.sleep(0.05)
'''

app_number = 0


class Sandbox:
    def __init__(self, plan, delay=1, slow=60, fast_for=300):
        global app_number
        app_number += 1
        self.dir = Path(tempfile.mkdtemp(prefix="whisperrocket-start-"))
        self.app = f"fake_gui_{os.getpid()}_{app_number}"
        self.log = self.dir / "log"
        script = (REPO_ROOT / "start.sh").read_text()
        script = script.replace("whisper_gui", self.app)
        for name, value in (("LOG", self.log), ("RETRY_DELAY", delay),
                            ("SLOW_DELAY", slow), ("FAST_RETRY_FOR", fast_for)):
            script, count = re.subn(rf"(?m)^{name}=.*$", f"{name}={value}", script)
            assert count == 1, f"start.sh has no single {name}= line"
        (self.dir / "start.sh").write_text(script)
        (self.dir / f"{self.app}.py").write_text(APP)
        (self.dir / "plan").write_text(plan)
        venv_bin = self.dir / "venv" / "bin"
        venv_bin.mkdir(parents=True)
        (venv_bin / "activate").write_text(f'PATH="{venv_bin}:$PATH"\n')
        (venv_bin / "python").symlink_to(sys.executable)

    def start(self):
        return subprocess.run(
            ["bash", str(self.dir / "start.sh")], capture_output=True, text=True,
            env={**os.environ, "XDG_RUNTIME_DIR": str(self.dir)}, timeout=30).stdout

    def runs(self):
        path = self.dir / "runs"
        return len(path.read_text()) if path.exists() else 0

    def log_text(self):
        return self.log.read_text() if self.log.exists() else ""

    def app_pids(self):
        out = subprocess.run(["pgrep", "-f", f"^python {self.app}"],
                             capture_output=True, text=True).stdout
        return [int(pid) for pid in out.split()]

    def is_up(self):
        """Past its start: a start that is about to fail is a process as well"""
        pid_file = self.dir / "pid"
        pid = pid_file.read_text() if pid_file.exists() else ""
        return bool(pid) and [int(pid)] == self.app_pids()

    def loop_running(self):
        """The retry loop holds the lock for as long as it lives"""
        return subprocess.run(
            ["flock", "-n", str(self.dir / "whisperrocket-start.lock"), "true"]
        ).returncode != 0

    def close(self):
        (self.dir / "quit").touch()
        wait_for(lambda: not self.loop_running(), 5)
        for pid in self.app_pids():
            os.kill(pid, signal.SIGKILL)
        shutil.rmtree(self.dir, ignore_errors=True)


print("Starts that fail are retried past the old limit of 4")
box = Sandbox("exit:1 " * 6 + "run")
box.start()
check("comes up on the 7th attempt", wait_for(box.is_up, 30),
      box.log_text())
check("6 failures are in the log", box.log_text().count("exit code 1 ") == 6)
out = box.start()
check("a second start.sh sees the running app", "már fut" in out and box.runs() == 7)

print("Restart from the settings (the app execs start.sh)")
old_pid = box.app_pids()[0]
(box.dir / "restart").touch()
check("a new app comes up", wait_for(
    lambda: box.is_up() and box.app_pids()[0] != old_pid, 15), box.log_text())
check("and only one", len(box.app_pids()) == 1 and box.runs() == 8)

print("Quit (exit code 0)")
(box.dir / "quit").touch()
check("the loop ends", wait_for(lambda: not box.loop_running()))
time.sleep(1.5)
check("the app is not started again", box.runs() == 8 and not box.app_pids())
box.close()

print("SIGTERM (uninstall.sh)")
box = Sandbox("run")
box.start()
wait_for(box.is_up)
os.kill(box.app_pids()[0], signal.SIGTERM)
check("the loop ends", wait_for(lambda: not box.loop_running()))
time.sleep(1.5)
check("the app is not started again", box.runs() == 1)
box.close()

print("A crash after a long run")
# A run counts as long after 2 s here, 5 minutes in the real script
box = Sandbox(f"crash:2.5:{signal.SIGSEGV.value} crash:2.5:{signal.SIGABRT.value} run",
              fast_for=2, slow=60)
box.start()
check("segfault, then abort: the app comes back both times",
      wait_for(box.is_up, 30) and box.runs() == 3, box.log_text())
check("the exit codes are in the log",
      "exit code 139" in box.log_text() and "exit code 134" in box.log_text())
check("each long run starts a new series of attempts",
      box.log_text().count("start attempt 1") == 3)
(box.dir / "quit").touch()
check("Quit still ends it", wait_for(lambda: not box.loop_running()))
time.sleep(1.5)
check("and it stays closed", box.runs() == 3 and not box.app_pids())
box.close()

print("The first crash after a run shorter than that")
box = Sandbox(f"crash:3:{signal.SIGSEGV.value} run", fast_for=5, slow=60)
box.start()
check("is followed by the short delay", wait_for(box.is_up, 15), box.log_text())
box.close()

print("A crash loop slows down")
box = Sandbox("exit:1", fast_for=3, slow=30)
box.start()
wait_for(lambda: box.runs() >= 4)
time.sleep(4)
runs = box.runs()
time.sleep(4)
check("quick retries stop after FAST_RETRY_FOR", box.runs() == runs, str(box.runs()))
check("but it has not given up", box.loop_running())
subprocess.run(["pkill", "-f", f"bash {box.dir}/start.sh"])
box.close()

print("It keeps trying at the slow pace")
box = Sandbox("exit:1 " * 5 + "run", fast_for=1, slow=2)
box.start()
check("and comes up in the end", wait_for(box.is_up, 30) and box.runs() == 6,
      box.log_text())
box.close()

print("A second start.sh between two attempts")
box = Sandbox("exit:1 run", delay=3)
box.start()
wait_for(lambda: "exit code 1" in box.log_text())
check("no app is running at that moment", not box.app_pids())
box.start()
wait_for(lambda: "already starting" in box.log_text(), 20)
check("only one app comes up", box.is_up() and box.runs() == 2,
      box.log_text())
box.close()

print("Uninstalled between two attempts")
box = Sandbox("exit:1", delay=2)
box.start()
wait_for(lambda: "exit code 1" in box.log_text())
shutil.rmtree(box.dir / "venv")  # what uninstall.sh does
check("the loop ends", wait_for(lambda: not box.loop_running()) and box.runs() == 1,
      box.log_text())
box.close()

print("An unusable lock file")
box = Sandbox("run")
(box.dir / "whisperrocket-start.lock").mkdir()
box.start()
check("does not stop the start", wait_for(box.is_up),
      box.log_text())
(box.dir / "quit").touch()
wait_for(lambda: not box.app_pids())
shutil.rmtree(box.dir, ignore_errors=True)

print("Another program that only mentions the app on its command line")
box = Sandbox("run")
other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)",
                          f"notes about python {box.app}.py"])
box.start()
check("does not stop the start", wait_for(box.is_up),
      box.log_text())
other.kill()
box.close()

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
