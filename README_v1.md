# ParkinsonAide

Speech-training aid for people with Parkinson's (spec: `Docs/FD.md`). The interface is in French.

## Install & run

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m parkinsonaide      # or double-click ParkinsonAide.bat
```

The first start downloads the Whisper speech model (`small`, ~460 MB) into the Hugging Face cache.

## Windows installer

```powershell
.venv\Scripts\python -m pip install pyinstaller
winget install JRSoftware.InnoSetup
pwsh installeruild.ps1          # -> dist\ParkinsonAide-Setup-<version>.exe (~95 MB)
```

The installer is CPU-only (NVIDIA libraries are not bundled) and installs per user without admin rights.
The Whisper model is downloaded on first start. When installed, phrase files go to `Documents\ParkinsonAide`.
The version comes from `parkinsonaide/__init__.py`.

GPU acceleration when running from source: `.venv\Scripts\pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"`.
Without them the app falls back to the CPU automatically.

## Usage

- **Record (red)**: hold the button while reading Phrase1 aloud. Recording stops 0.5 s after release,
  then the speech is transcribed. The recognised words are shown green (match), orange (partial) or red,
  missed words in Phrase1 are underlined in red, and the score (% of reference words recognised, in order) is shown.
- **Play**: plays the last recording (`%APPDATA%\ParkinsonAide\derniere_prise.wav`).
- **Down / Up**: shift the phrases by one (on release). Results are remembered per phrase until restart or
  until another file is loaded. **Score total** is the average of the scored phrases.
- **Fichier** menu: new / open / save / save as / edit phrases (one phrase per line, UTF-8).
  The last used file is reopened at startup.
- **Réglages** menu: microphone choice (automatic = ReSpeaker XVF3800 if connected) and speech model size
  (tiny … large-v3: larger is more accurate but slower).

## Structure

| File | Role |
|---|---|
| `parkinsonaide/gui.py` | Main window (PySide6) |
| `parkinsonaide/audio.py` | Recording / playback (sounddevice), XVF3800 auto-selection |
| `parkinsonaide/stt.py` | French speech-to-text with faster-whisper (open source, MIT) |
| `parkinsonaide/scoring.py` | Word comparison and score |
| `parkinsonaide/phrases.py` | Phrase text file |
| `parkinsonaide/xvf3800.py` | XVF3800 detection / firmware version over USB control (from `Docs/respeaker_get_doa.py`) |
| `parkinsonaide/settings.py` | Settings in `%APPDATA%\ParkinsonAide\settings.json` |
