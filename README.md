# ParkinsonAide — why, where and how

ParkinsonAide is a small Windows desktop app for practising speech at home. You read a French or Dutch
phrase aloud, the app transcribes what it heard, and it shows which words came through and gives a score.

**Language**: the *Langue / Taal* menu switches between French and Dutch. The choice sets both the
interface text and the speech-recognition language, and is remembered. If the example phrase file is
open, it is swapped for the example in the other language (`phrases_exemple.txt` / `zinnen_voorbeeld.txt`).

**Keyboard**: the four buttons can also be used with the arrow keys:

| Key | Button | Action |
|---|---|---|
| ← Left (hold) | Record | records while held, stops 0.5 s after release |
| → Right | Play | plays the last recording |
| ↓ Down | Down | previous phrase (on key release) |
| ↑ Up | Up | next phrase (on key release) |

For installation and the button-by-button reference, see [README_v1.md](README_v1.md). This document covers
**why** the app exists, **where** it runs and keeps its data, and **how** it works inside.

---

## Why

### The problem

Many people with Parkinson's disease develop speech changes (*hypokinetic dysarthria*):

- a quieter voice, which the speaker often doesn't notice,
- less precise articulation, with word endings and consonants getting blurred,
- a flatter, more monotone delivery and sometimes rushed speech.

Speech therapy helps, but it depends on **regular, repeated practice**, and most of that practice
happens at home without a therapist there to say whether a sentence was clear.

### The idea

Use a speech-recognition engine as an **impartial listener**:

> If a machine can understand you, a person across the room probably can too.

The patient reads a known sentence. The app compares what the recogniser understood with what was
supposed to be said. Every word that came through clearly turns green, and every missed word is
underlined in red. The patient gets immediate, objective feedback on *which* words need more effort,
without needing someone else in the room.

### Design choices that follow from this

| Choice | Reason |
|---|---|
| **Hold-to-talk button** | One simple gesture with no menus. Recording continues 0.5 s after release so the last word isn't cut off. |
| **Large text, few buttons (or arrow keys), French or Dutch UI** | Built for elderly users and users with reduced motor control. |
| **Known phrase list** | The score is only meaningful when the target is known. Therapists or relatives can write phrase files that target specific sounds. |
| **No "hint" to the recogniser** | Whisper is **not** given the expected sentence (`initial_prompt`). Hinting would make it "hear" words that weren't clearly spoken, which would defeat the purpose. |
| **Offline, open-source STT** | Audio never leaves the PC (privacy), there are no subscriptions, and it works without internet after the first model download. |
| **ReSpeaker XVF3800 microphone** | A 4-mic array with on-board beamforming, noise suppression and echo cancellation gives cleaner audio in a normal living room. Any microphone still works. |
| **Per-phrase memory + total score** | The patient can go through a session of several phrases and see overall progress. |
| **Replay button** | Hearing yourself is part of the therapy. Patients often find they are quieter than they thought. |

---

## Where

### Where it is used

- **At home**, on the patient's own Windows 10/11 PC, between speech-therapy sessions. A therapist
  or relative can prepare phrase files for it.
- **Hardware**: any PC that can run Windows 10/11, plus a microphone. The recommended microphone is the
  **Seeed Studio ReSpeaker XVF3800** (USB), placed on the table in front of the patient. A headset or
  laptop microphone also works.
- **No internet needed** after the first start, which downloads the speech model once. All audio is
  processed locally and never leaves the PC.

### Where things are on disk

| What | Running from source | Installed version |
|---|---|---|
| Program | this repository (`python -m parkinsonaide` or `ParkinsonAide.bat`) | `%LOCALAPPDATA%\Programs\ParkinsonAide\` (per-user install, no admin needed) or `C:\Program Files\ParkinsonAide\` if installed for all users |
| Phrase files (`*.txt`) | `phrases\` in the repository | `Documents\ParkinsonAide\` |
| Settings | `%APPDATA%\ParkinsonAide\settings.json` | same |
| Last recording | `%APPDATA%\ParkinsonAide\derniere_prise.wav` | same |
| Whisper speech model | Hugging Face cache: `%USERPROFILE%\.cache\huggingface\hub\` | same |
| Installer output | `dist\ParkinsonAide-Setup-<version>.exe` (built with `installer\build.ps1`) | — |

### Where to find things in the repository

| Path | Contents |
|---|---|
| `parkinsonaide/` | Application source code (see [How](#how-it-works)) |
| `installer/` | PyInstaller spec, Inno Setup script, `build.ps1` |
| `phrases/` | Example phrase files (`phrases_exemple.txt` French, `zinnen_voorbeeld.txt` Dutch) |
| `icons/`, `pictures/` | Button icons and the GUI mock-up |
| `Docs/FD.md` | Original functional specification |
| `Docs/` | XVF3800 user guide, `xvf_host` usage and sample scripts, ReSpeaker Console installer |

---

## How it works

### Overview

```
 ┌───────────┐  hold   ┌───────────────┐ release +0.5 s ┌──────────────┐
 │  Record   │───────▶ │  Recorder     │───────────────▶│  WAV saved   │
 │  button   │         │ (sounddevice) │                │ derniere_    │
 └───────────┘         └───────────────┘                │  prise.wav   │
                              │ mono float32            └──────────────┘
                              │ resampled to 16 kHz
                              ▼
                   ┌─────────────────────┐   background thread
                   │  SpeechToText       │   (UI stays responsive)
                   │  faster-whisper, fr │
                   └─────────────────────┘
                              │ recognised text
                              ▼
                   ┌─────────────────────┐
                   │  score_words()      │  normalise → align → %
                   └─────────────────────┘
                              │
                              ▼
                   ┌─────────────────────┐
                   │  GUI: coloured      │  green / orange / red,
                   │  words + score      │  missed words underlined
                   └─────────────────────┘
```

### 1. Audio capture: `parkinsonaide/audio.py`

- **Device selection**: on startup the app lists input devices (WASAPI only on Windows, to avoid
  duplicates and the 31-character name truncation of MME). It chooses, in this order: the microphone
  saved in settings, then any device whose name contains *ReSpeaker / XVF3800 / Seeed*, then the
  system default.
- **Recording**: a `sounddevice.InputStream` writes mono `float32` chunks into a list while the
  button is held. If the device can't do 16 kHz natively, it records at its default rate and the
  audio is **linearly resampled to 16 kHz** (what Whisper expects) when recording stops.
- **Stop delay**: when the button is released, a `QTimer` waits `STOP_DELAY_MS = 500` ms before
  stopping, so the end of the last word is kept.
- The take is saved as 16-bit PCM to `%APPDATA%\ParkinsonAide\derniere_prise.wav` for the
  **Play** button.

### 2. XVF3800 detection: `parkinsonaide/xvf3800.py`

The app reads the firmware version over a USB vendor control transfer (VID `0x2886`, PID `0x001A`),
using the same protocol as `Docs/respeaker_get_doa.py`. This is only used to confirm the ReSpeaker
is connected and show its version. The audio itself goes through the normal Windows audio stack.
`libusb-package` supplies the libusb DLL on Windows, so no driver installation is needed.

### 3. Speech-to-text: `parkinsonaide/stt.py`

- Engine: **[faster-whisper](https://github.com/SYSTRAN/faster-whisper)** (MIT licence), a
  CTranslate2 port of OpenAI Whisper. Default model is `small` (~460 MB), selectable from `tiny`
  to `large-v3` in *Réglages*.
- The model is loaded **in a background thread** at startup and downloaded into the Hugging Face
  cache on first use.
- Settings used: `language="fr"` or `"nl"` (from the *Langue / Taal* menu), `beam_size=5`, `vad_filter=True` (skips silence),
  `condition_on_previous_text=False`, `compute_type="int8"`.
- **GPU with automatic CPU fallback**: `device="auto"` uses CUDA when it's present. If the NVIDIA
  libraries (cuBLAS / cuDNN) are missing, loading or transcribing raises a CUDA/DLL error. The app
  catches it, reloads the model on CPU and retries, so the user never sees the error. CUDA DLLs
  installed via pip are added to the DLL search path automatically.
- Recordings shorter than 0.1 s are ignored.

### 4. Scoring: `parkinsonaide/scoring.py`

1. **Normalise** both texts into word lists: lower-case, accents removed, `œ`→`oe`, apostrophes
   and hyphens split words (« L'homme » → `l homme`, « peut-être » → `peut etre`), punctuation
   dropped. This means small spelling or punctuation differences from Whisper don't count as errors.
2. **Align** the reference and recognised word lists with `difflib.SequenceMatcher`. This finds the
   longest common subsequences, so words have to appear **in order** to count. Extra words such as
   "euh" don't cost points, but they don't add any either.
3. **Score** = `round(100 × matched reference words / total reference words)`.
4. **Colouring**: each displayed word is mapped back to its normalised parts. A word that is fully
   matched is green, one that is partly matched (for example only half of « peut-être ») is orange,
   and one that isn't matched is red. Reference words that were missed are underlined in red in
   Phrase1.

### 5. Phrases and navigation: `parkinsonaide/phrases.py`, `gui.py`

- A phrase file is plain UTF-8 text with **one phrase per line**. It can be created, opened, edited
  and saved from the *Fichier* menu, and the last file is reopened at startup.
- Six phrases are visible. **Up / Down** shift the window by one phrase on button release. Down is
  disabled at the first phrase, Up at the last, and empty rows are shown past the end of the file.
- The result (recognised text + score) is stored **per phrase index** and moves with the phrase.
  **Score total** is the average of all phrases scored so far. This memory is cleared when the app
  restarts or a new file is loaded.

### 6. Settings: `parkinsonaide/settings.py`

`%APPDATA%\ParkinsonAide\settings.json` stores the last phrase file, the chosen microphone, the
model size and the language (`fr` / `nl`). All interface text lives in `parkinsonaide/i18n.py`.

---

## Limitations to keep in mind

- The score measures **intelligibility to a speech recogniser**, not voice loudness, pitch or
  prosody directly. A loud but slurred phrase and a clear but quiet one can both score badly, for
  different reasons. Use the replay button to listen for those.
- Whisper is a strong language model and sometimes "guesses" a word from context even when it was
  pronounced poorly. Larger models guess more, so a smaller model can actually be a stricter judge.
- Short phrases give coarse scores (one missed word out of four = 75 %).
- This is a practice aid and not a medical device. It supports a speech therapist's programme and
  does not replace it.
