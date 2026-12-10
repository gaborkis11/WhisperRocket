#!/usr/bin/env python3
"""
A missing microphone does not stop the app from starting.

What went wrong (2026-12-10): after a reboot the USB microphone showed up 28 s
after login. Opening the stream failed before that, the exception ended the
app, and the phone endpoint went down with it. microphone.Microphone has to
return from start() without an exception and open the stream by itself later.

Standard library only, with a fake sounddevice.

    python3 tests/test_microphone.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import microphone  # noqa: E402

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


def wait_for(condition, seconds=3.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if condition():
            return True
        time.sleep(0.005)
    return condition()


class FakeStream:
    def __init__(self, sd, samplerate):
        self.sd, self.samplerate = sd, samplerate
        self.running = False
        self.closed = False

    def start(self):
        if self.sd.start_fails:
            raise RuntimeError("cannot start")
        self.running = True

    def stop(self):
        self.running = False

    def close(self):
        self.closed = True


class FakeSoundDevice:
    """source: PipeWire has a microphone; listed: PortAudio knows a device"""

    def __init__(self, source=True, listed=True, server_up=True, rate=44100.0):
        self.source, self.listed, self.server_up = source, listed, server_up
        self.rate = rate
        self.start_fails = False
        self.attempts = 0
        self.reinits = 0
        self.initialized = True
        self.init_failures = 0
        self.stale_list = False
        self.streams = []

    def query_devices(self, kind):
        if not self.initialized or not self.listed:
            raise RuntimeError("Error querying device -1")
        return {"name": "default", "default_samplerate": self.rate}

    def InputStream(self, samplerate, channels, callback, dtype):
        self.attempts += 1
        if not self.source or self.stale_list:
            raise RuntimeError("No such file or directory [ALSA error -2]")
        stream = FakeStream(self, samplerate)
        self.streams.append(stream)
        return stream

    def _terminate(self):
        # Like the real one: an error when PortAudio is not initialised
        if not self.initialized:
            raise RuntimeError("Error terminating PortAudio: not initialized")
        self.initialized = False
        self.reinits += 1

    def _initialize(self):
        if self.init_failures:
            self.init_failures -= 1
            raise RuntimeError("Error initializing PortAudio")
        self.initialized = True
        self.listed = self.server_up
        self.stale_list = False


microphone.RETRY_SECONDS = 0.02


def make(sd):
    return microphone.Microphone(sd, callback=lambda *a: None, dtype="float32")


print("Microphone present at the start")
sd = FakeSoundDevice()
mic = make(sd)
check("not ready before start()", not mic.ready)
mic.start()
check("open right after start()", mic.ready and sd.streams[0].running)
check("the device's own sample rate is used",
      mic.sample_rate == 44100 and sd.streams[0].samplerate == 44100)
time.sleep(0.1)
check("no second stream is opened", len(sd.streams) == 1)
mic.close()
check("close() closes the stream", sd.streams[0].closed and not mic.ready)

print("Microphone appears later (the login case)")
sd = FakeSoundDevice(source=False)
mic = make(sd)
mic.start()
check("start() returns without an exception", not mic.ready)
check("keeps trying", wait_for(lambda: sd.attempts >= 5), str(sd.attempts))
check("PortAudio is not re-initialised on every failure",
      sd.reinits <= sd.attempts // microphone.RELIST_EVERY, str(sd.reinits))
sd.source = True
check("opens by itself once there is a source", wait_for(lambda: mic.ready))
attempts = sd.attempts
time.sleep(0.1)
check("stops trying once open", sd.attempts == attempts and len(sd.streams) == 1)
mic.close()

print("Sound server not up when PortAudio listed the devices")
sd = FakeSoundDevice(listed=False, server_up=False, rate=48000.0)
mic = make(sd)
mic.start()
check("start() returns without an exception", not mic.ready)
sd.server_up = True
check("found after a new initialisation", wait_for(lambda: mic.ready))
check("sample rate comes from the found device", mic.sample_rate == 48000)
mic.close()

print("PortAudio fails to initialise a few times")
sd = FakeSoundDevice(listed=False)
sd.init_failures = 3
mic = make(sd)
mic.start()
check("start() returns without an exception", not mic.ready)
check("still opens afterwards", wait_for(lambda: mic.ready))
mic.close()

print("Stale list: it names a device that cannot be opened any more")
sd = FakeSoundDevice()
sd.stale_list = True
mic = make(sd)
mic.start()
check("opens once the list is made again", wait_for(lambda: mic.ready),
      f"{sd.attempts} attempts")
mic.close()

print("Stream opens but does not start")
sd = FakeSoundDevice()
sd.start_fails = True
mic = make(sd)
mic.start()
check("not ready, and the half-open stream is closed",
      not mic.ready and sd.streams[0].closed)
sd.start_fails = False
check("opens later", wait_for(lambda: mic.ready))
mic.close()

print("Quit while still waiting for a microphone")
sd = FakeSoundDevice(source=False)
mic = make(sd)
mic.start()
mic.close()
sd.source = True
time.sleep(0.1)
check("close() ends the retries", not mic.ready and not sd.streams)

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
