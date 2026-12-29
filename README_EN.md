# ParkinsonAide — why, where and how

ParkinsonAide is a small Windows desktop app for practising speech at home. It has two exercises,
chosen with the **EXERCISE 1 / EXERCISE 2** buttons at the top of the window:

- **Exercise 1: voice (sustained "A")**. Hold an "A" for 10 seconds (part 1), or hold it briefly and then
  slide the pitch up (part 2) or down (part 3). A countdown, a repetition counter and a live loudness
  bar show whether the voice is loud enough.
- **Exercise 2: phrases**. Read a French, Dutch, German or English phrase aloud. The app transcribes what it heard, shows
  which words came through and gives a score.

**Language**: the *Langue / Taal / Sprache / Language* menu switches between French, Dutch, German and
English. The choice sets both the
interface text and the speech-recognition language, and is remembered. If the example phrase file is
open, it is swapped for the example in the new language (`phrases_exemple.txt` / `zinnen_voorbeeld.txt` /
`beispielsaetze.txt` / `example_phrases.txt`).

**Keyboard**: in Exercise 2 the four buttons can also be used with the arrow keys:

| Key | Button | Action |
|---|---|---|
| ← Left (hold) | Record | records while held, stops 0.5 s after release |
| → Right | Play | plays the last recording |
| ↓ Down | Down | previous phrase (on key release) |
| ↑ Up | Up | next phrase (on key release) |

---

## Why

I am retired and have Parkinson’s disease.
In early 2026, I stayed at the Quingey Healthcare Facility (France).
There, I learned the LSVT LOUD method, a speech therapy technique specifically designed for Parkinson’s disease.
This method worked well for me, but when I returned home, I couldn’t find a speech-language pathologist (the waiting list was over a year long). So I set out to create this app.

### The problem

Many people with Parkinson's disease develop speech changes (*hypokinetic dysarthria*):

- a quieter voice, which the speaker often doesn't notice,
- less precise articulation, with word endings and consonants getting blurred,
- a flatter, more monotone delivery and sometimes rushed speech.

Speech therapy (for example LSVT LOUD-style programmes) helps, but it depends on **regular, repeated
practice**, and most of that practice
happens at home without a therapist there to say whether a sentence was clear.

### The idea

**Exercise 1** trains the voice itself: loudness and pitch range. The patient holds an "A" and watches a
level bar that turns **green** above a loudness threshold and **orange** below it, so "loud enough" is
something they can see rather than guess.

**Exercise 2** trains intelligibility. It uses a speech-recognition engine as an **impartial listener**:

> If a machine can understand you, a person across the room probably can too.

The patient reads a known sentence. The app compares what the recogniser understood with what was
supposed to be said. Every word that came through clearly turns green, and every missed word is
underlined in red. The patient gets immediate, objective feedback on *which* words need more effort,
without needing someone else in the room.

### Design choices that follow from this

| Choice | Reason |
|---|---|
| **Fixed rhythm in Exercise 1** | 10 repetitions, each with a 3-second red countdown, then the hold. The patient only has to follow the screen. |
| **Adjustable loudness threshold** | What "loud enough" means depends on the microphone, the room and the patient. The therapist sets it once in *Settings → Audio*. |
| **Hold-to-talk button** | One simple gesture with no menus. Recording continues 0.5 s after release so the last word isn't cut off. |
| **Large text, few buttons (or arrow keys), French, Dutch, German or English UI** | Built for elderly users and users with reduced motor control. |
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
| Exercise icons, button icons | `icons\` | bundled in the program folder |
| Settings | `%APPDATA%\ParkinsonAide\settings.json` | same |
| Last recording | `%APPDATA%\ParkinsonAide\derniere_prise.wav` | same |
| Whisper speech model | Hugging Face cache: `%USERPROFILE%\.cache\huggingface\hub\` | same |
| Installer output | `dist\ParkinsonAide-Setup-<version>.exe` (built with `parkinsonaide\installer\build.ps1`) | — |

### Where to find things in the repository

| Path | Contents |
|---|---|
| `parkinsonaide/` | Application source code (see [How](#how-it-works)) |
| `parkinsonaide/installer/` | PyInstaller spec, Inno Setup script, icon generator, `build.ps1` |
| `phrases/` | Example phrase files (`phrases_exemple.txt` French, `zinnen_voorbeeld.txt` Dutch, `beispielsaetze.txt` German, `example_phrases.txt` English) |
| `icons/`, `pictures/` | Button and Exercise 1 icons (`Asustain`, `AtoneUp`, `AtoneDown`), GUI mock-ups |
| `Docs/FD.md` | Functional specification (both exercises) |
| `requirements.txt` | Python dependencies (optional NVIDIA GPU packages commented out) |
| `ParkinsonAide.bat` | Starts the app from source |
| `Docs/` | Local-only (git-ignored) place for the XVF3800 user guide, `xvf_host` tool and sample scripts and the ReSpeaker Console installer. These are third-party files from Seeed Studio / XMOS and are not part of this repository: download them from Seeed Studio. |

---

## How it works

### Getting started from source

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m parkinsonaide      # or double-click ParkinsonAide.bat
```

### Building the installer

```powershell
.venv\Scripts\pip install pyinstaller
winget install JRSoftware.InnoSetup
powershell -ExecutionPolicy Bypass -File parkinsonaide\installer\build.ps1
```

The version comes from `parkinsonaide/__init__.py` (`__version__`); the result is
`dist\ParkinsonAide-Setup-<version>.exe`.

### Exercise 1: sustained "A": `parkinsonaide/exercise1.py`, `levelbar.py`

- Choose **part 1, 2 or 3** and press **Start**. A series is **10 repetitions** (*Field_Counter*).
- Each repetition starts with a **3-second preparation countdown** (the timer runs −3 → 0 in red, no
  icon). Then the hold starts and an icon shows what to do:

  | Part | Second 1 | From second 2 | Hold ends at |
  |---|---|---|---|
  | 1 | sustain "A" | sustain "A" | 10 s |
  | 2 | sustain "A" | tone **up** | 6 s |
  | 3 | sustain "A" | tone **down** | 6 s |

- **Loudness**: `LevelMeter` (in `audio.py`) opens the chosen microphone and computes the **RMS of each
  50 ms block** (0.0 – 1.0, full scale = 1.0). Ten times a second this updates the level bar
  (*Slider_Audio*, from *Audio_Min* to *Audio_Max*, default 0.000 – 0.350, with a black marker at the threshold) and the number next to it.
  Above the threshold the bar is green, below it orange. During the hold the **timer box** takes the
  same colour, so the patient can see at a glance whether they are loud enough.
- *Settings → Audio* sets and saves the threshold (*Audio_Treshold*, default `0.090`), the bar's
  range (*Audio_Min* `0.000`, *Audio_Max* `0.350`) and the XVF3800 microphone gain (*Audio_Gain*, default `100.00`).
- **XVF3800 at startup**: if the ReSpeaker XVF3800 is connected, the app switches its automatic gain
  control off (`PP_AGCONOFF = 0`) so the level bar shows the patient's real loudness, and sets
  `AUDIO_MGR_MIC_GAIN` to *Audio_Gain*. The gain is sent again whenever it is changed, and whenever a
  microphone is chosen in the menu. If the device is found but cannot be written to (for example when
  Windows has not given libusb access to its control interface), the status bar says
  *XVF3800 settings not applied*.
- Pressing **Stop**, choosing another part or switching to Exercise 2 stops the series.

### Exercise 2: phrases, overview

The same level bar is shown while recording in Exercise 2.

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
using the same protocol as Seeed Studio's `respeaker_get_doa.py` sample. This is only used to confirm the ReSpeaker
is connected and show its version. The audio itself goes through the normal Windows audio stack.
`libusb-package` supplies the libusb DLL on Windows, so no driver installation is needed.

### 3. Speech-to-text: `parkinsonaide/stt.py`

- Engine: **[faster-whisper](https://github.com/SYSTRAN/faster-whisper)** (MIT licence), a
  CTranslate2 port of OpenAI Whisper. Default model is `small` (~460 MB), selectable from `tiny`
  to `large-v3` in *Settings*.
- The model is loaded **in a background thread** at startup and downloaded into the Hugging Face
  cache on first use.
- Settings used: `language="fr"`, `"nl"`, `"de"` or `"en"` (from the *Langue / Taal / Sprache / Language* menu), `beam_size=5`, `vad_filter=True` (skips silence),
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
  and saved from the *File* menu, and the last file is reopened at startup.
- Six phrases are visible. **Up / Down** shift the window by one phrase on button release. Down is
  disabled at the first phrase, Up at the last, and empty rows are shown past the end of the file.
- The result (recognised text + score) is stored **per phrase index** and moves with the phrase.
  **Score total** is the average of all phrases scored so far. This memory is cleared when the app
  restarts or a new file is loaded.

### 6. Settings: `parkinsonaide/settings.py`

`%APPDATA%\ParkinsonAide\settings.json` stores the last phrase file, the chosen microphone, the
model size, the language (`fr` / `nl` / `de` / `en`), whether a donation was made (`donation_done`) and the audio settings
(threshold, bar minimum and maximum, XVF3800 gain). All interface text lives in `parkinsonaide/i18n.py`.

---

## Limitations to keep in mind

- Exercise 1's level is the raw RMS of the microphone signal. It depends on the microphone, its gain,
  the distance to the mouth and the XVF3800's own processing, so the threshold has to be set per setup.
  It is not a calibrated dB SPL measurement, and Exercise 1 does not measure pitch: the up/down icons
  are cues only.
- The score measures **intelligibility to a speech recogniser**, not voice loudness, pitch or
  prosody directly. A loud but slurred phrase and a clear but quiet one can both score badly, for
  different reasons. Use the replay button to listen for those.
- Whisper is a strong language model and sometimes "guesses" a word from context even when it was
  pronounced poorly. Larger models guess more, so a smaller model can actually be a stricter judge.
- Short phrases give coarse scores (one missed word out of four = 75 %).
- This is a practice aid and not a medical device. It supports a speech therapist's programme and
  does not replace it.

---

## Licence

Copyright 2026 Roel Jaspers. Licensed under the [Apache License, Version 2.0](LICENSE); see also
[NOTICE](NOTICE). Third-party libraries keep their own licences (for example PySide6 is LGPL-3.0 and
faster-whisper is MIT). The Seeed Studio / XMOS documents and tools mentioned above are not part of
this repository and are not covered by this licence.
