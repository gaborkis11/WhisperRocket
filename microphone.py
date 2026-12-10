#!/usr/bin/env python3
"""
WhisperRocket - The microphone stream, opened whenever a microphone shows up.

Why (2026-12-10): at login the app starts within seconds, but PipeWire may know
no audio source yet - that morning the USB microphone showed up 28 s after
login. Opening the stream then fails with ALSA error -2, the exception killed
the whole app, and start.sh ran out of retries before the microphone came. The
phone endpoint died with it, although a phone dictation never needs the local
microphone. So a missing microphone no longer stops the start: the app comes up
without it and keeps trying here until it opens.

Once open, nothing has to be watched: when the microphone is unplugged,
PipeWire keeps the stream and links it again when a source returns (measured
the same day on a private PipeWire instance).

sounddevice is passed in, so the tests drive this with a fake one (stdlib only).
"""
import threading

# Short enough that the microphone works soon after it appears, and an attempt
# without a source costs next to nothing.
RETRY_SECONDS = 3

# PortAudio lists the devices once, when it is initialised. A list made before
# the sound server was up can hold the bare sound cards only, all of them busy
# by now, so the list is made again after this many failed attempts. Not after
# every one: the listing opens each sound card, and at login WirePlumber is
# probing the same cards.
RELIST_EVERY = 10

# Used when the device does not tell its own rate
FALLBACK_SAMPLE_RATE = 48000


class Microphone:
    """The system default input device, opened now or as soon as it exists"""

    def __init__(self, sounddevice, callback, dtype):
        self._sd = sounddevice
        self._callback = callback
        self._dtype = dtype
        self._stream = None
        self._lock = threading.Lock()
        self._closed = threading.Event()
        self.sample_rate = FALLBACK_SAMPLE_RATE

    @property
    def ready(self):
        return self._stream is not None

    def start(self):
        """Open the stream, or keep trying in the background if it fails"""
        error = self._try_open()
        if error is None:
            return
        print(f"[WARN] No usable microphone yet, starting without it "
              f"(retry every {RETRY_SECONDS}s): {error}")
        threading.Thread(target=self._retry_until_open, args=(error,),
                         name="whisperrocket-microphone", daemon=True).start()

    def close(self):
        self._closed.set()
        with self._lock:
            if self._stream is not None:
                self._stream.stop()
                self._stream.close()
                self._stream = None

    def _retry_until_open(self, last_error):
        attempt = 0
        while not self._closed.wait(RETRY_SECONDS):
            attempt += 1
            error = self._try_open(relist=attempt % RELIST_EVERY == 0)
            if error is None:
                return
            # Logged when it changes, not on every attempt
            if str(error) != str(last_error):
                print(f"[WARN] Microphone: {error}")
                last_error = error

    def _try_open(self, relist=False):
        """One attempt; returns the error, or None when the stream runs"""
        with self._lock:
            if self._closed.is_set():
                return None
            try:
                if relist:
                    self._relist_devices()
                device = self._default_input()
                rate = int(device.get("default_samplerate") or FALLBACK_SAMPLE_RATE)
                stream = self._sd.InputStream(
                    samplerate=rate, channels=1,
                    callback=self._callback, dtype=self._dtype)
                try:
                    stream.start()
                except Exception:
                    stream.close()
                    raise
            except Exception as error:
                return error
            self.sample_rate = rate
            self._stream = stream
            print(f"[INFO] Microphone open, sample rate: {rate} Hz")
            return None

    def _default_input(self):
        """The default input device; a list without any is made again at once"""
        try:
            return self._sd.query_devices(kind="input")
        except Exception:
            self._relist_devices()
            return self._sd.query_devices(kind="input")

    def _relist_devices(self):
        try:
            self._sd._terminate()
        except Exception:
            # Not initialised, because the last _initialize() failed. It must
            # still run now, or no later attempt could ever succeed.
            pass
        self._sd._initialize()
