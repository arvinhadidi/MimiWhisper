import threading
from typing import Callable, Optional

import numpy as np
import sounddevice as sd

from utils.audio_feedback import play_start_beep, play_stop_beep

SAMPLE_RATE = 16000
MAX_RECORD_SECONDS = 180


class AudioRecorder:
    def __init__(self, on_max_duration: Optional[Callable] = None) -> None:
        # Called when max duration is hit so keyboard_listener can trigger release logic
        self._on_max_duration = on_max_duration

        self._chunks: list[np.ndarray] = []
        self._lock = threading.Lock()
        self._stream: Optional[sd.InputStream] = None
        self._timer: Optional[threading.Timer] = None
        self.is_recording = False

    def start(self) -> None:
        if self.is_recording:
            return

        with self._lock:
            self._chunks = []

        self._stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            callback=self._audio_callback,
        )
        self._stream.start()
        self.is_recording = True

        # Auto-stop after MAX_RECORD_SECONDS
        self._timer = threading.Timer(MAX_RECORD_SECONDS, self._handle_max_duration)
        self._timer.daemon = True
        self._timer.start()

        # Play beep after stream is running to avoid audio glitches
        threading.Thread(target=play_start_beep, daemon=True).start()

    def stop(self) -> np.ndarray:
        if not self.is_recording:
            return np.array([], dtype=np.float32)

        self.is_recording = False

        if self._timer is not None:
            self._timer.cancel()
            self._timer = None

        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        threading.Thread(target=play_stop_beep, daemon=True).start()

        with self._lock:
            if not self._chunks:
                return np.array([], dtype=np.float32)
            return np.concatenate(self._chunks, axis=0).flatten()

    def _audio_callback(self, indata: np.ndarray, frames: int, time, status) -> None:
        with self._lock:
            self._chunks.append(indata.copy())

    def _handle_max_duration(self) -> None:
        audio = self.stop()
        if self._on_max_duration is not None:
            self._on_max_duration(audio)
