import os
import signal
import sys

# Prevents a crash on macOS when multiple packages (numpy, faster-whisper) each
# bundle their own OpenMP runtime and both get loaded into the same process.
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from pynput import keyboard

from keyboard_listener import HotkeyListener
from recorder import AudioRecorder
from transcriber import Transcriber

# ── Configuration ─────────────────────────────────────────────────────────────
# HOTKEY_MODIFIERS: the keys that must be held (ctrl, shift, alt, cmd)
# HOTKEY_TRIGGER:   the key pressed while modifiers are held
# Default: Ctrl + L
HOTKEY_MODIFIERS = {keyboard.Key.ctrl}
HOTKEY_TRIGGER = keyboard.KeyCode.from_char('l')
# ──────────────────────────────────────────────────────────────────────────────


def main() -> None:
    import time

    print("mimiwhisper starting up...")

    transcriber = Transcriber()
    recorder = AudioRecorder(on_max_duration=transcriber.submit)

    def on_press() -> None:
        print("[main] Recording started.")
        recorder.start()

    def on_release() -> None:
        audio = recorder.stop()
        print("[main] Recording stopped. Transcribing...")
        transcriber.submit(audio)

    listener = HotkeyListener(
        modifiers=HOTKEY_MODIFIERS,
        trigger=HOTKEY_TRIGGER,
        on_press=on_press,
        on_release=on_release,
    )
    listener.start()

    combo = "+".join(k.name for k in HOTKEY_MODIFIERS) + f"+{HOTKEY_TRIGGER.char}"
    print(f"Ready. Hold [{combo}] to record. Press Ctrl+C to quit.")

    def shutdown(*_) -> None:
        print("\n[main] Shutting down...")
        listener.stop()
        transcriber.shutdown()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    # signal.pause() exits on any signal (including SIGCHLD from osascript subprocess),
    # so we use a simple sleep loop instead to keep the process alive.
    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
