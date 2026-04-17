# mimiwhisper

A local, hold-to-talk voice-to-text tool. Hold a key → speak → release → your transcription is pasted into the active application. Runs entirely offline using [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

---

## Requirements

- Python 3.9+
- macOS or Windows

### macOS — install PortAudio (required by sounddevice)

```bash
brew install portaudio
```

---

## Setup

```bash
# 1. Clone the repo
git clone <repo-url>
cd mimiwhisper

# 2. (Recommended) create a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # macOS/Linux
.venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Running

```bash
python main.py
```

The first run downloads the Whisper model (~460 MB for `small`). Subsequent runs load it from cache instantly.

---

## How to use

1. Focus the application you want to type into (text editor, browser, chat app, etc.)
2. **Press (don't hold)** the `Ctrl + L` keys — you'll hear a beep and recording starts
3. Speak clearly
4. **Release** the key — you'll hear a second beep and transcription begins
5. The transcribed text is pasted into the focused application within a few seconds

If you start a new recording while transcription is still running, the previous result is discarded and only the latest recording is pasted.

---

## Changing the hotkey

Open `main.py` and change the `HOTKEY` constant near the top:

```python
# Examples:
HOTKEY = keyboard.Key.alt_r          # Right Alt (default)
HOTKEY = keyboard.Key.ctrl_r         # Right Ctrl
HOTKEY = keyboard.Key.f9             # F9
HOTKEY = keyboard.KeyCode.from_char('`')  # Backtick
```

Full list of key names: https://pynput.readthedocs.io/en/latest/keyboard.html

---

## Changing the Whisper model

Open `transcriber.py` and change the `WHISPER_MODEL` constant:

```python
WHISPER_MODEL = "small"   # default — good balance of speed and accuracy
```

Available models (larger = more accurate but slower):

| Model  | Size   | Notes                        |
|--------|--------|------------------------------|
| tiny   | ~75 MB | Fastest, lower accuracy      |
| base   | ~145 MB| Fast, decent accuracy        |
| small  | ~460 MB| **Default** — good balance   |
| medium | ~1.5 GB| High accuracy, slower        |
| large  | ~3 GB  | Best accuracy, slowest       |

---

## macOS permissions

pynput requires **Accessibility** access to listen for global keystrokes.

1. Open **System Settings → Privacy & Security → Accessibility**
2. Add your terminal app (e.g. Terminal, iTerm2, VS Code)
3. Re-run `python main.py`

---

## Windows notes

No additional setup needed. Run from a standard terminal (not elevated/admin).

---

## Stopping

Press `Ctrl+C` in the terminal to quit cleanly.
