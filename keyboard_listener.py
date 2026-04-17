import threading
import time
from typing import Callable, Set

from pynput import keyboard

TOGGLE_GRACE_SECONDS = 1.0


class HotkeyListener:
    def __init__(
        self,
        modifiers: Set[keyboard.Key],
        trigger: keyboard.KeyCode,
        on_press: Callable,
        on_release: Callable,
    ) -> None:
        self._modifiers = modifiers
        self._trigger = trigger
        self._on_press = on_press
        self._on_release = on_release

        self._held_modifiers: Set[keyboard.Key] = set()
        self._recording = False
        self._recording_started_at: float = 0.0
        self._lock = threading.Lock()

        self._listener = keyboard.Listener(
            on_press=self._handle_press,
            on_release=self._handle_release,
        )

    def start(self) -> None:
        self._listener.start()

    def stop(self) -> None:
        self._listener.stop()

    def _normalise(self, key):
        if hasattr(key, 'name') and key.name.endswith(('_l', '_r')):
            name = key.name[:-2]
            try:
                return keyboard.Key[name]
            except KeyError:
                pass
        return key

    def _is_modifier(self, key) -> bool:
        return self._normalise(key) in self._modifiers

    def _modifiers_satisfied(self) -> bool:
        held_normalised = {self._normalise(k) for k in self._held_modifiers}
        return self._modifiers.issubset(held_normalised)

    def _handle_press(self, key) -> None:
        if self._is_modifier(key):
            with self._lock:
                self._held_modifiers.add(key)
            return

        if key != self._trigger or not self._modifiers_satisfied():
            return

        with self._lock:
            if self._recording:
                # Ignore stop-toggle if within the grace period
                if time.monotonic() - self._recording_started_at < TOGGLE_GRACE_SECONDS:
                    return
                self._recording = False
                toggle_off = True
            else:
                self._recording = True
                self._recording_started_at = time.monotonic()
                toggle_off = False

        if toggle_off:
            self._on_release()
        else:
            self._on_press()

    def _handle_release(self, key) -> None:
        if self._is_modifier(key):
            with self._lock:
                self._held_modifiers.discard(key)
