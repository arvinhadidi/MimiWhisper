import numpy as np
import sounddevice as sd

SAMPLE_RATE = 16000


def _play_tone(frequency: float, duration: float, volume: float = 0.4) -> None:
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    tone = (volume * np.sin(2 * np.pi * frequency * t)).astype(np.float32)
    sd.play(tone, samplerate=SAMPLE_RATE)
    sd.wait()


def play_start_beep() -> None:
    _play_tone(frequency=880.0, duration=0.12)


def play_stop_beep() -> None:
    _play_tone(frequency=660.0, duration=0.12)
