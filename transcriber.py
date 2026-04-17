import queue
import threading
from typing import Optional

import numpy as np
from faster_whisper import WhisperModel

from utils.clipboard import paste_text

WHISPER_MODEL = "small"


class Transcriber:
    def __init__(self) -> None:
        print(f"Loading Whisper model '{WHISPER_MODEL}'... ", end="", flush=True)
        self._model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
        print("ready.")

        # Monotonically increasing counter; the worker checks this after transcription
        # to know if a newer recording has been submitted since it started.
        self._current_gen: int = 0
        self._lock = threading.Lock()

        self._queue: queue.Queue = queue.Queue()
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def submit(self, audio: np.ndarray) -> None:
        if audio is None or len(audio) == 0:
            return

        with self._lock:
            self._current_gen += 1
            gen = self._current_gen

        # Putting a new item implicitly "cancels" any pending item already in the queue
        # because the worker will check gen vs _current_gen after transcription completes.
        # We drain the queue first so only the latest recording is ever processed.
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break

        self._queue.put((gen, audio))

    def shutdown(self) -> None:
        self._queue.put(None)  # sentinel to stop worker
        self._worker.join(timeout=5)

    def _run(self) -> None:
        while True:
            item = self._queue.get()

            if item is None:  # shutdown sentinel
                break

            gen, audio = item
            self._transcribe(gen, audio)

    def _transcribe(self, gen: int, audio: np.ndarray) -> None:
        try:
            segments, _ = self._model.transcribe(
                audio,
                language="en",
                beam_size=5,
                vad_filter=True,
                condition_on_previous_text=False,
            )
            text = " ".join(seg.text for seg in segments).strip()
        except Exception as e:
            print(f"[transcriber] Error during transcription: {e}")
            return

        # Only paste if this is still the most recent recording
        with self._lock:
            if gen != self._current_gen:
                print("[transcriber] Stale result discarded.")
                return

        if text:
            print(f"[transcriber] '{text}'")
            paste_text(text)
        else:
            print("[transcriber] No speech detected.")
