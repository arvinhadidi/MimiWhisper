import platform
import subprocess
import time

import pyperclip


def paste_text(text: str) -> None:
    if not text:
        return

    pyperclip.copy(text)
    time.sleep(0.05)

    if platform.system() == "Darwin":
        # osascript is more reliable than pyautogui on macOS — no extra permissions needed
        subprocess.run(
            ["osascript", "-e", 'tell application "System Events" to keystroke "v" using command down'],
            check=False,
        )
    else:
        import pyautogui
        pyautogui.hotkey("ctrl", "v")
