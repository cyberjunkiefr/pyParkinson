# ParkinsonAide — warum, wo und wie

ParkinsonAide ist eine kleine Windows-Desktop-App für das Sprechtraining zu Hause. Sie bietet zwei Übungen, die
Sie mit den Schaltflächen **ÜBUNG 1 / ÜBUNG 2** oben im Fenster auswählen:

- **Übung 1: Stimme (gehaltenes „A“)**. Halten Sie ein „A“ 10 Sekunden lang (Teil 1), oder halten Sie es kurz und
  gehen Sie dann mit der Stimme nach oben (Teil 2) oder nach unten (Teil 3). Ein Countdown, ein
  Wiederholungszähler und eine Pegelanzeige in Echtzeit zeigen, ob die Stimme laut genug ist.
- **Übung 2: Sätze**. Lesen Sie einen französischen, niederländischen, deutschen oder englischen Satz laut vor. Die
  App schreibt auf, was sie gehört hat, zeigt, welche Wörter angekommen sind, und gibt ein Ergebnis aus.

**Sprache**: Über das Menü *Langue / Taal / Sprache / Language* wechseln Sie zwischen Französisch, Niederländisch,
Deutsch und Englisch. Die Auswahl bestimmt sowohl die Sprache der Oberfläche als auch die der Spracherkennung und
wird gespeichert. Ist die Beispieldatei mit Sätzen geöffnet, wird sie durch das Beispiel in der neuen Sprache
ersetzt (`phrases_exemple.txt` / `zinnen_voorbeeld.txt` / `beispielsaetze.txt` / `example_phrases.txt`).

**Tastatur**: In Übung 2 lassen sich die vier Schaltflächen auch mit den Pfeiltasten bedienen:

| Taste | Schaltfläche | Aktion |
|---|---|---|
| ← Links (gedrückt halten) | Aufnehmen | nimmt auf, solange die Taste gedrückt ist, und stoppt 0,5 s nach dem Loslassen |
| → Rechts | Abspielen | spielt die letzte Aufnahme ab |
| ↓ Ab | Ab | vorheriger Satz (beim Loslassen der Taste) |
| ↑ Auf | Auf | nächster Satz (beim Loslassen der Taste) |

---

## Warum

Ich bin im Ruhestand und habe Parkinson.
Anfang 2026 war ich in der Gesundheitseinrichtung von Quingey (Frankreich).
Dort lernte ich die LSVT-LOUD-Methode kennen, eine speziell für Parkinson entwickelte logopädische Technik.
Diese Methode hat mir gut geholfen, aber wieder zu Hause fand ich keinen Therapieplatz in der Logopädie (die Warteliste war länger als ein Jahr). Deshalb habe ich begonnen, diese App zu entwickeln.

### Das Problem

Bei vielen Menschen mit Parkinson verändert sich das Sprechen (*hypokinetische Dysarthrie*):

- eine leisere Stimme, was die sprechende Person oft selbst nicht bemerkt,
- eine ungenauere Artikulation, bei der Wortendungen und Konsonanten verschwimmen,
- eine flachere, monotonere Sprechweise und manchmal überhastetes Sprechen.

Logopädie (zum Beispiel Programme nach Art von LSVT LOUD) hilft, setzt aber **regelmäßiges, wiederholtes Üben**
voraus. Der größte Teil davon findet zu Hause statt, ohne dass jemand aus der Therapie sagen kann, ob ein Satz
deutlich war.

### Die Idee

**Übung 1** trainiert die Stimme selbst: Lautstärke und Tonumfang. Die übende Person hält ein „A“ und beobachtet
eine Pegelanzeige, die über einer Lautstärkeschwelle **grün** und darunter **orange** wird. So lässt sich „laut
genug“ sehen, statt es erraten zu müssen.

**Übung 2** trainiert die Verständlichkeit. Sie nutzt eine Spracherkennung als **unparteiische Zuhörerin**:

> Wenn eine Maschine Sie verstehen kann, kann es ein Mensch am anderen Ende des Raumes wahrscheinlich auch.

Die übende Person liest einen bekannten Satz vor. Die App vergleicht, was die Spracherkennung verstanden hat, mit
dem, was gesagt werden sollte. Jedes Wort, das deutlich ankam, wird grün, und jedes nicht erkannte Wort wird rot
unterstrichen. So gibt es sofort eine objektive Rückmeldung dazu, *welche* Wörter mehr Anstrengung brauchen, ohne
dass jemand anderes im Raum sein muss.

### Daraus folgende Designentscheidungen

| Entscheidung | Grund |
|---|---|
| **Fester Rhythmus in Übung 1** | 10 Wiederholungen, jeweils mit einem roten Countdown von 3 Sekunden und anschließendem Halten. Man muss nur dem Bildschirm folgen. |
| **Einstellbare Lautstärkeschwelle** | Was „laut genug“ bedeutet, hängt vom Mikrofon, vom Raum und von der übenden Person ab. Die Schwelle wird bei der Therapie einmal unter *Einstellungen → Audio* festgelegt. |
| **Schaltfläche zum Gedrückthalten** | Eine einzige einfache Geste ohne Menüs. Die Aufnahme läuft nach dem Loslassen noch 0,5 s weiter, damit das letzte Wort nicht abgeschnitten wird. |
| **Große Schrift, wenige Schaltflächen (oder Pfeiltasten), Oberfläche auf Französisch, Niederländisch, Deutsch oder Englisch** | Für ältere Menschen und für Menschen mit eingeschränkter Motorik gemacht. |
| **Bekannte Satzliste** | Das Ergebnis ist nur aussagekräftig, wenn der Zielsatz bekannt ist. Fachleute oder Angehörige können Satzdateien schreiben, die bestimmte Laute trainieren. |
| **Kein „Hinweis“ an die Spracherkennung** | Whisper bekommt den erwarteten Satz **nicht** (`initial_prompt`). Mit einem Hinweis würde es Wörter „hören“, die nicht deutlich gesprochen wurden, und das würde den Zweck zunichtemachen. |
| **Offline-Spracherkennung mit Open Source** | Der Ton verlässt den PC nie (Datenschutz), es gibt keine Abonnements, und nach dem ersten Herunterladen des Modells funktioniert alles ohne Internet. |
| **Mikrofon ReSpeaker XVF3800** | Ein Array aus 4 Mikrofonen mit eingebautem Beamforming, Rauschunterdrückung und Echokompensation liefert in einem normalen Wohnzimmer saubereren Ton. Jedes andere Mikrofon funktioniert auch. |
| **Speicher pro Satz + Gesamtergebnis** | In einer Sitzung lassen sich mehrere Sätze üben, und der Gesamtfortschritt bleibt sichtbar. |
| **Schaltfläche zum Anhören** | Sich selbst zu hören gehört zur Therapie. Viele merken dabei, dass sie leiser sprechen, als sie dachten. |

---

## Wo

### Wo die App verwendet wird

- **Zu Hause**, auf dem eigenen Windows-10/11-PC, zwischen den Logopädiesitzungen. Fachleute oder Angehörige können
  Satzdateien dafür vorbereiten.
- **Hardware**: jeder PC, auf dem Windows 10/11 läuft, und ein Mikrofon. Empfohlen wird das
  **Seeed Studio ReSpeaker XVF3800** (USB), das vor der sprechenden Person auf dem Tisch steht. Ein Headset oder das
  Mikrofon eines Laptops funktioniert ebenfalls.
- **Kein Internet nötig** nach dem ersten Start, bei dem das Sprachmodell einmalig heruntergeladen wird. Der
  gesamte Ton wird lokal verarbeitet und verlässt den PC nie.

### Wo alles auf der Festplatte liegt

| Was | Ausführung aus dem Quellcode | Installierte Version |
|---|---|---|
| Programm | dieses Repository (`python -m parkinsonaide` oder `ParkinsonAide.bat`) | `%LOCALAPPDATA%\Programs\ParkinsonAide\` (Installation pro Benutzerkonto, keine Administratorrechte nötig) oder `C:\Program Files\ParkinsonAide\` bei Installation für alle Benutzerkonten |
| Satzdateien (`*.txt`) | `phrases\` im Repository | `Documents\ParkinsonAide\` |
| Symbole der Übungen und Schaltflächen | `icons\` | im Programmordner enthalten |
| Einstellungen | `%APPDATA%\ParkinsonAide\settings.json` | ebenso |
| Letzte Aufnahme | `%APPDATA%\ParkinsonAide\derniere_prise.wav` | ebenso |
| Whisper-Sprachmodell | Hugging-Face-Cache: `%USERPROFILE%\.cache\huggingface\hub\` | ebenso |
| Erzeugtes Installationsprogramm | `dist\ParkinsonAide-Setup-<version>.exe` (erstellt mit `parkinsonaide\installer\build.ps1`) | — |

### Wo Sie was im Repository finden

| Pfad | Inhalt |
|---|---|
| `parkinsonaide/` | Quellcode der App (siehe [Wie es funktioniert](#wie-es-funktioniert)) |
| `parkinsonaide/installer/` | PyInstaller-Spec-Datei, Inno-Setup-Skript, Symbolgenerator, `build.ps1` |
| `phrases/` | Beispieldateien mit Sätzen (`phrases_exemple.txt` Französisch, `zinnen_voorbeeld.txt` Niederländisch, `beispielsaetze.txt` Deutsch, `example_phrases.txt` Englisch) |
| `icons/`, `pictures/` | Symbole der Schaltflächen und von Übung 1 (`Asustain`, `AtoneUp`, `AtoneDown`), Entwürfe der Oberfläche |
| `Docs/FD.md` | Funktionale Spezifikation (beide Übungen) |
| `requirements.txt` | Python-Abhängigkeiten (optionale Pakete für NVIDIA-GPUs sind auskommentiert) |
| `ParkinsonAide.bat` | Startet die App aus dem Quellcode |
| `Docs/` | Nur lokaler (von git ignorierter) Ablageort für das XVF3800-Benutzerhandbuch, das Werkzeug `xvf_host` mit Beispielskripten und das Installationsprogramm der ReSpeaker Console. Diese Dateien stammen von Dritten (Seeed Studio / XMOS) und gehören nicht zu diesem Repository: Laden Sie sie bei Seeed Studio herunter. |

---

## Wie es funktioniert

### Aus dem Quellcode starten

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m parkinsonaide      # oder Doppelklick auf ParkinsonAide.bat
```

### Das Installationsprogramm erstellen

```powershell
.venv\Scripts\pip install pyinstaller
winget install JRSoftware.InnoSetup
powershell -ExecutionPolicy Bypass -File parkinsonaide\installer\build.ps1
```

Die Version stammt aus `parkinsonaide/__init__.py` (`__version__`); das Ergebnis ist
`dist\ParkinsonAide-Setup-<version>.exe`.

### Übung 1, gehaltenes „A“: `parkinsonaide/exercise1.py`, `levelbar.py`

- Wählen Sie **Teil 1, 2 oder 3** und klicken Sie auf **Start**. Eine Serie umfasst **10 Wiederholungen**
  (*Field_Counter*).
- Jede Wiederholung beginnt mit einem **Vorbereitungs-Countdown von 3 Sekunden** (der Timer läuft in Rot von −3 bis
  0, ohne Symbol). Danach beginnt das Halten, und ein Symbol zeigt, was zu tun ist:

  | Teil | Sekunde 1 | Ab Sekunde 2 | Halten endet bei |
  |---|---|---|---|
  | 1 | „A“ halten | „A“ halten | 10 s |
  | 2 | „A“ halten | Ton **nach oben** | 6 s |
  | 3 | „A“ halten | Ton **nach unten** | 6 s |

- **Lautstärke**: `LevelMeter` (in `audio.py`) öffnet das gewählte Mikrofon und berechnet den **Effektivwert (RMS)
  jedes 50-ms-Blocks** (0,0 – 1,0, Vollaussteuerung = 1,0). Zehnmal pro Sekunde aktualisiert dieser Wert die
  Pegelanzeige (*Slider_Audio*, von *Audio_Min* bis *Audio_Max*, standardmäßig 0,000 – 0,350, mit einer schwarzen
  Markierung an der Schwelle) und die Zahl daneben. Über der Schwelle ist die Anzeige grün, darunter orange. Während
  des Haltens nimmt das **Timerfeld** dieselbe Farbe an, sodass auf einen Blick erkennbar ist, ob die Stimme laut
  genug ist.
- *Einstellungen → Audio* legt die Schwelle (*Audio_Treshold*, Standard `0.090`), den Bereich der Anzeige
  (*Audio_Min* `0.000`, *Audio_Max* `0.350`) und die Verstärkung des XVF3800-Mikrofons (*Audio_Gain*, Standard
  `100.00`) fest und speichert sie.
- **XVF3800 beim Start**: Ist das ReSpeaker XVF3800 angeschlossen, schaltet die App dessen automatische
  Verstärkungsregelung aus (`PP_AGCONOFF = 0`), damit die Pegelanzeige die tatsächliche Lautstärke zeigt, und setzt
  `AUDIO_MGR_MIC_GAIN` auf *Audio_Gain*. Die Verstärkung wird bei jeder Änderung erneut gesendet, ebenso jedes Mal,
  wenn im Menü ein Mikrofon gewählt wird. Wird das Gerät gefunden, kann aber nicht beschrieben werden (zum Beispiel,
  weil Windows libusb keinen Zugriff auf die Steuerschnittstelle gegeben hat), meldet die Statusleiste
  *XVF3800-Einstellungen nicht übernommen*.
- Ein Klick auf **Stopp**, die Wahl eines anderen Teils oder der Wechsel zu Übung 2 bricht die Serie ab.

### Übung 2, Sätze: Überblick

Während der Aufnahme in Übung 2 wird dieselbe Pegelanzeige eingeblendet.

```
 ┌───────────┐  halten  ┌───────────────┐ loslassen +0,5 s ┌──────────────┐
 │ Aufnahme- │────────▶ │  Recorder     │─────────────────▶│ WAV gesichert│
 │ taste     │          │ (sounddevice) │                  │ derniere_    │
 └───────────┘          └───────────────┘                  │  prise.wav   │
                               │ mono float32              └──────────────┘
                               │ auf 16 kHz umgerechnet
                               ▼
                    ┌─────────────────────┐   Hintergrund-Thread
                    │  SpeechToText       │   (Oberfläche bleibt bedienbar)
                    │  faster-whisper, fr │
                    └─────────────────────┘
                               │ erkannter Text
                               ▼
                    ┌─────────────────────┐
                    │  score_words()      │  normalisieren → abgleichen → %
                    └─────────────────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │  Oberfläche: farbige│  grün / orange / rot,
                    │  Wörter + Ergebnis  │  fehlende Wörter unterstrichen
                    └─────────────────────┘
```

### 1. Tonaufnahme: `parkinsonaide/audio.py`

- **Geräteauswahl**: Beim Start listet die App die Eingabegeräte auf (unter Windows nur WASAPI, um doppelte Einträge
  und die Kürzung der Namen auf 31 Zeichen bei MME zu vermeiden). Sie wählt in dieser Reihenfolge: das in den
  Einstellungen gespeicherte Mikrofon, dann ein Gerät, dessen Name *ReSpeaker / XVF3800 / Seeed* enthält, dann das
  Standardgerät des Systems.
- **Aufnahme**: Ein `sounddevice.InputStream` schreibt Mono-Blöcke in `float32` in eine Liste, solange die
  Schaltfläche gedrückt ist. Unterstützt das Gerät 16 kHz nicht direkt, nimmt es mit seiner Standardrate auf, und der
  Ton wird am Ende der Aufnahme **linear auf 16 kHz umgerechnet** (was Whisper erwartet).
- **Stoppverzögerung**: Nach dem Loslassen der Schaltfläche wartet ein `QTimer` `STOP_DELAY_MS = 500` ms, bevor die
  Aufnahme stoppt, damit das Ende des letzten Wortes erhalten bleibt.
- Die Aufnahme wird für die Schaltfläche **Abspielen** als 16-Bit-PCM unter
  `%APPDATA%\ParkinsonAide\derniere_prise.wav` gespeichert.

### 2. Erkennung des XVF3800: `parkinsonaide/xvf3800.py`

Die App liest die Firmware-Version über einen USB Vendor Control Transfer aus (VID `0x2886`, PID `0x001A`), mit
demselben Protokoll wie das Beispiel `respeaker_get_doa.py` von Seeed Studio. Das dient nur dazu, den Anschluss des
ReSpeaker zu bestätigen und seine Version anzuzeigen. Der Ton selbst läuft über das normale Audiosystem von Windows.
`libusb-package` liefert unter Windows die libusb-DLL, eine Treiberinstallation ist also nicht nötig.

### 3. Spracherkennung: `parkinsonaide/stt.py`

- Engine: **[faster-whisper](https://github.com/SYSTRAN/faster-whisper)** (MIT-Lizenz), eine CTranslate2-Portierung
  von OpenAI Whisper. Das Standardmodell ist `small` (~460 MB); in den *Einstellungen* stehen Modelle von `tiny` bis
  `large-v3` zur Wahl.
- Das Modell wird beim Start **in einem Hintergrund-Thread** geladen und bei der ersten Verwendung in den
  Hugging-Face-Cache heruntergeladen.
- Verwendete Einstellungen: `language="fr"`, `"nl"`, `"de"` oder `"en"` (je nach Menü *Langue / Taal / Sprache /
  Language*), `beam_size=5`, `vad_filter=True` (überspringt Stille), `condition_on_previous_text=False`,
  `compute_type="int8"`.
- **GPU mit automatischem Wechsel auf die CPU**: `device="auto"` nutzt CUDA, wenn es vorhanden ist. Fehlen die
  NVIDIA-Bibliotheken (cuBLAS / cuDNN), löst das Laden oder Transkribieren einen CUDA/DLL-Fehler aus. Die App fängt
  ihn ab, lädt das Modell auf der CPU neu und versucht es noch einmal, sodass der Fehler nie sichtbar wird. Über pip
  installierte CUDA-DLLs werden automatisch in den DLL-Suchpfad aufgenommen.
- Aufnahmen unter 0,1 s werden ignoriert.

### 4. Auswertung: `parkinsonaide/scoring.py`

1. **Normalisieren** beider Texte zu Wortlisten: Kleinschreibung, Akzente entfernt, `œ`→`oe`, Wörter an Apostrophen
   und Bindestrichen getrennt („L'homme“ → `l homme`, „peut-être“ → `peut etre`), Satzzeichen entfernt. Kleine
   Unterschiede in Schreibweise oder Zeichensetzung durch Whisper zählen dadurch nicht als Fehler.
2. **Abgleichen** der Liste der erwarteten und der Liste der erkannten Wörter mit `difflib.SequenceMatcher`. Dabei
   werden die längsten gemeinsamen Teilfolgen gesucht; Wörter müssen also **in der richtigen Reihenfolge** vorkommen,
   um zu zählen. Zusätzliche Wörter wie „äh“ kosten keine Punkte, bringen aber auch keine.
3. **Ergebnis** = `round(100 × erkannte erwartete Wörter / Gesamtzahl der erwarteten Wörter)`.
4. **Einfärben**: Jedes angezeigte Wort wird seinen normalisierten Teilen zugeordnet. Ein vollständig erkanntes Wort
   ist grün, ein teilweise erkanntes (zum Beispiel nur die Hälfte von „peut-être“) orange und ein nicht erkanntes
   rot. Nicht erkannte erwartete Wörter werden in Phrase1 rot unterstrichen.

### 5. Sätze und Navigation: `parkinsonaide/phrases.py`, `gui.py`

- Eine Satzdatei ist einfacher UTF-8-Text mit **einem Satz pro Zeile**. Sie lässt sich über das Menü *Datei*
  erstellen, öffnen, bearbeiten und speichern, und die letzte Datei wird beim Start wieder geöffnet.
- Sechs Sätze sind sichtbar. **Auf / Ab** verschieben das Fenster beim Loslassen der Schaltfläche um einen Satz. Ab
  ist beim ersten Satz deaktiviert, Auf beim letzten, und nach dem Ende der Datei werden leere Zeilen angezeigt.
- Das Ergebnis (erkannter Text + Prozentwert) wird **pro Satznummer** gespeichert und wandert mit dem Satz mit. Das
  **Gesamtergebnis** ist der Durchschnitt aller bisher ausgewerteten Sätze. Dieser Speicher wird gelöscht, wenn die
  App neu startet oder eine neue Datei geladen wird.

### 6. Einstellungen: `parkinsonaide/settings.py`

`%APPDATA%\ParkinsonAide\settings.json` speichert die letzte Satzdatei, das gewählte Mikrofon, die Modellgröße, die
Sprache (`fr` / `nl` / `de` / `en`), ob gespendet wurde (`donation_done`) und die Audio-Einstellungen (Schwelle, Minimum und
Maximum der Anzeige, XVF3800-Verstärkung). Alle Texte der Oberfläche stehen in `parkinsonaide/i18n.py`.

---

## Einschränkungen, die Sie kennen sollten

- Der Pegel in Übung 1 ist der rohe Effektivwert (RMS) des Mikrofonsignals. Er hängt vom Mikrofon, von dessen
  Verstärkung, vom Abstand zum Mund und von der eigenen Signalverarbeitung des XVF3800 ab, daher muss die Schwelle für
  jeden Aufbau eingestellt werden. Es handelt sich nicht um eine kalibrierte Messung in dB SPL, und Übung 1 misst
  keine Tonhöhe: Die Symbole für oben und unten sind nur Hinweise.
- Das Ergebnis misst die **Verständlichkeit für eine Spracherkennung**, nicht direkt Lautstärke, Tonhöhe oder
  Prosodie der Stimme. Ein lauter, aber undeutlich gesprochener Satz und ein deutlicher, aber zu leiser Satz können
  beide schlecht abschneiden, aus unterschiedlichen Gründen. Achten Sie beim Abspielen der Aufnahme darauf.
- Whisper ist ein starkes Sprachmodell und „errät“ manchmal ein Wort aus dem Zusammenhang, auch wenn es schlecht
  ausgesprochen wurde. Größere Modelle raten mehr, daher kann ein kleineres Modell sogar strenger urteilen.
- Kurze Sätze liefern grobe Ergebnisse (ein fehlendes Wort von vier = 75 %).
- Diese App ist eine Übungshilfe und kein Medizinprodukt. Sie unterstützt ein logopädisches Therapieprogramm und
  ersetzt es nicht.

---

## Lizenz

Copyright 2026 Roel Jaspers. Lizenziert unter der [Apache-Lizenz, Version 2.0](LICENSE); siehe auch
[NOTICE](NOTICE). Bibliotheken von Dritten behalten ihre eigenen Lizenzen (PySide6 steht zum Beispiel unter LGPL-3.0
und faster-whisper unter MIT). Die oben genannten Dokumente und Werkzeuge von Seeed Studio / XMOS gehören nicht zu
diesem Repository und fallen nicht unter diese Lizenz.
