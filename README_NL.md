# ParkinsonAide — waarom, waar en hoe

ParkinsonAide is een kleine Windows-desktopapp om thuis spraak te oefenen. De app heeft twee oefeningen, te
kiezen met de knoppen **OEFENING 1 / OEFENING 2** bovenaan het venster:

- **Oefening 1: stem (aangehouden „A”)**. Houd een „A” 10 seconden aan (deel 1), of houd hem kort aan en ga
  daarna omhoog (deel 2) of omlaag (deel 3) in toon. Een aftelling, een herhalingsteller en een live niveaubalk
  laten zien of de stem luid genoeg is.
- **Oefening 2: zinnen**. Lees een Franse, Nederlandse, Duitse of Engelse zin hardop voor. De app zet om in tekst
  wat hij heeft gehoord, laat zien welke woorden zijn overgekomen en geeft een score.

**Taal**: met het menu *Langue / Taal / Sprache / Language* wisselt u tussen Frans, Nederlands, Duits en Engels.
De keuze bepaalt zowel de taal van de interface als die van de spraakherkenning en wordt onthouden. Als het
voorbeeldbestand met zinnen geopend is, wordt het vervangen door het voorbeeld in de nieuwe taal
(`phrases_exemple.txt` / `zinnen_voorbeeld.txt` / `beispielsaetze.txt` / `example_phrases.txt`).

**Toetsenbord**: in oefening 2 kunt u de vier knoppen ook met de pijltjestoetsen bedienen:

| Toets | Knop | Actie |
|---|---|---|
| ← Links (ingedrukt houden) | Opnemen | neemt op zolang de toets ingedrukt is, stopt 0,5 s na het loslaten |
| → Rechts | Afspelen | speelt de laatste opname af |
| ↓ Omlaag | Omlaag | vorige zin (bij het loslaten van de toets) |
| ↑ Omhoog | Omhoog | volgende zin (bij het loslaten van de toets) |

---

## Waarom

Ik ben met pensioen en heb de ziekte van Parkinson.
Begin 2026 verbleef ik in de zorginstelling van Quingey (Frankrijk).
Daar leerde ik de LSVT LOUD-methode, een logopedische techniek die speciaal is ontwikkeld voor de ziekte van Parkinson.
Deze methode werkte goed voor mij, maar eenmaal thuis kon ik geen logopedist vinden (de wachtlijst was langer dan een jaar). Daarom ben ik deze app gaan maken.

### Het probleem

Bij veel mensen met de ziekte van Parkinson verandert de spraak (*hypokinetische dysartrie*):

- een zachtere stem, wat de spreker vaak zelf niet merkt,
- een minder nauwkeurige articulatie, waarbij woorduitgangen en medeklinkers vervagen,
- een vlakkere, monotonere manier van spreken en soms gehaaste spraak.

Logopedie (bijvoorbeeld programma's in de stijl van LSVT LOUD) helpt, maar staat of valt met **regelmatig en
herhaald oefenen**. Dat oefenen gebeurt grotendeels thuis, zonder therapeut die kan zeggen of een zin duidelijk
was.

### Het idee

**Oefening 1** traint de stem zelf: volume en toonbereik. De patiënt houdt een „A” aan en kijkt naar een
niveaubalk die **groen** wordt boven een volumedrempel en **oranje** eronder. Zo is „luid genoeg” iets wat je kunt
zien in plaats van moet raden.

**Oefening 2** traint de verstaanbaarheid. Een spraakherkenner dient daarbij als **onpartijdige luisteraar**:

> Als een machine u kan verstaan, kan iemand aan de andere kant van de kamer dat waarschijnlijk ook.

De patiënt leest een bekende zin voor. De app vergelijkt wat de spraakherkenner heeft verstaan met wat er gezegd
had moeten worden. Elk woord dat duidelijk overkwam wordt groen, en elk gemist woord wordt rood onderstreept. De
patiënt krijgt direct objectieve feedback over *welke* woorden meer inspanning vragen, zonder dat er iemand anders
in de kamer hoeft te zijn.

### Ontwerpkeuzes die hieruit volgen

| Keuze | Reden |
|---|---|
| **Vast ritme in oefening 1** | 10 herhalingen, elk met een rode aftelling van 3 seconden en daarna het aanhouden. De patiënt hoeft alleen het scherm te volgen. |
| **Instelbare volumedrempel** | Wat „luid genoeg” is, hangt af van de microfoon, de kamer en de patiënt. De therapeut stelt de drempel één keer in via *Instellingen → Audio*. |
| **Knop ingedrukt houden om te spreken** | Eén eenvoudige handeling, zonder menu's. De opname loopt na het loslaten nog 0,5 s door, zodat het laatste woord niet wordt afgekapt. |
| **Grote tekst, weinig knoppen (of pijltjestoetsen), interface in het Frans, Nederlands, Duits of Engels** | Gemaakt voor ouderen en voor mensen met een verminderde motoriek. |
| **Bekende lijst met zinnen** | De score zegt alleen iets als de bedoelde zin bekend is. Therapeuten of familieleden kunnen zinnenbestanden schrijven die op bepaalde klanken gericht zijn. |
| **Geen „hint” voor de spraakherkenner** | Whisper krijgt de verwachte zin **niet** (`initial_prompt`). Met een hint zou het model woorden „horen” die niet duidelijk zijn uitgesproken, en dat zou het doel voorbijschieten. |
| **Offline, opensource spraakherkenning** | Het geluid verlaat de pc nooit (privacy), er zijn geen abonnementen en na de eerste download van het model werkt alles zonder internet. |
| **ReSpeaker XVF3800-microfoon** | Een array van 4 microfoons met ingebouwde beamforming, ruisonderdrukking en echo-onderdrukking geeft helderder geluid in een gewone woonkamer. Elke andere microfoon werkt ook. |
| **Geheugen per zin + totale score** | De patiënt kan in één sessie meerdere zinnen doen en de totale voortgang zien. |
| **Knop om terug te luisteren** | Uzelf horen hoort bij de therapie. Patiënten merken vaak dat ze zachter spreken dan ze dachten. |

---

## Waar

### Waar de app wordt gebruikt

- **Thuis**, op de eigen Windows 10/11-pc van de patiënt, tussen de logopediesessies door. Een therapeut of
  familielid kan er zinnenbestanden voor maken.
- **Hardware**: elke pc waarop Windows 10/11 draait, plus een microfoon. De aanbevolen microfoon is de
  **Seeed Studio ReSpeaker XVF3800** (USB), op tafel voor de patiënt. Een headset of laptopmicrofoon werkt ook.
- **Geen internet nodig** na de eerste start, waarbij het spraakmodel eenmalig wordt gedownload. Al het geluid
  wordt lokaal verwerkt en verlaat de pc nooit.

### Waar alles op de schijf staat

| Wat | Uitvoeren vanuit de broncode | Geïnstalleerde versie |
|---|---|---|
| Programma | deze repository (`python -m parkinsonaide` of `ParkinsonAide.bat`) | `%LOCALAPPDATA%\Programs\ParkinsonAide\` (installatie per gebruiker, geen beheerdersrechten nodig) of `C:\Program Files\ParkinsonAide\` bij installatie voor alle gebruikers |
| Zinnenbestanden (`*.txt`) | `phrases\` in de repository | `Documents\ParkinsonAide\` |
| Pictogrammen van oefeningen en knoppen | `icons\` | meegeleverd in de programmamap |
| Instellingen | `%APPDATA%\ParkinsonAide\settings.json` | idem |
| Laatste opname | `%APPDATA%\ParkinsonAide\derniere_prise.wav` | idem |
| Whisper-spraakmodel | Hugging Face-cache: `%USERPROFILE%\.cache\huggingface\hub\` | idem |
| Gemaakt installatieprogramma | `dist\ParkinsonAide-Setup-<version>.exe` (gemaakt met `parkinsonaide\installer\build.ps1`) | — |

### Waar u alles in de repository vindt

| Pad | Inhoud |
|---|---|
| `parkinsonaide/` | Broncode van de app (zie [Hoe het werkt](#hoe-het-werkt)) |
| `parkinsonaide/installer/` | PyInstaller-specbestand, Inno Setup-script, pictogramgenerator, `build.ps1` |
| `phrases/` | Voorbeeldbestanden met zinnen (`phrases_exemple.txt` Frans, `zinnen_voorbeeld.txt` Nederlands, `beispielsaetze.txt` Duits, `example_phrases.txt` Engels) |
| `icons/`, `pictures/` | Pictogrammen van de knoppen en van oefening 1 (`Asustain`, `AtoneUp`, `AtoneDown`), schetsen van de interface |
| `Docs/FD.md` | Functionele specificatie (beide oefeningen) |
| `requirements.txt` | Python-afhankelijkheden (optionele pakketten voor NVIDIA-GPU's staan als commentaar) |
| `ParkinsonAide.bat` | Start de app vanuit de broncode |
| `Docs/` | Lokale plek (genegeerd door git) voor de gebruikershandleiding van de XVF3800, de tool `xvf_host` met voorbeeldscripts en het installatieprogramma van ReSpeaker Console. Dit zijn bestanden van derden (Seeed Studio / XMOS) die geen deel uitmaken van deze repository: download ze bij Seeed Studio. |

---

## Hoe het werkt

### Starten vanuit de broncode

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m parkinsonaide      # of dubbelklik op ParkinsonAide.bat
```

### Het installatieprogramma maken

```powershell
.venv\Scripts\pip install pyinstaller
winget install JRSoftware.InnoSetup
powershell -ExecutionPolicy Bypass -File parkinsonaide\installer\build.ps1
```

De versie komt uit `parkinsonaide/__init__.py` (`__version__`); het resultaat is
`dist\ParkinsonAide-Setup-<version>.exe`.

### Oefening 1, aangehouden „A”: `parkinsonaide/exercise1.py`, `levelbar.py`

- Kies **deel 1, 2 of 3** en klik op **Start**. Een reeks bestaat uit **10 herhalingen** (*Field_Counter*).
- Elke herhaling begint met een **voorbereidende aftelling van 3 seconden** (de timer loopt in het rood van −3
  naar 0, zonder pictogram). Daarna begint het aanhouden en laat een pictogram zien wat u moet doen:

  | Deel | Seconde 1 | Vanaf seconde 2 | Aanhouden stopt bij |
  |---|---|---|---|
  | 1 | „A” aanhouden | „A” aanhouden | 10 s |
  | 2 | „A” aanhouden | toon **omhoog** | 6 s |
  | 3 | „A” aanhouden | toon **omlaag** | 6 s |

- **Volume**: `LevelMeter` (in `audio.py`) opent de gekozen microfoon en berekent de **RMS van elk blok van
  50 ms** (0,0 – 1,0, volle schaal = 1,0). Tien keer per seconde werkt dit de niveaubalk bij (*Slider_Audio*, van
  *Audio_Min* tot *Audio_Max*, standaard 0,000 – 0,350, met een zwarte markering bij de drempel) en het getal
  ernaast. Boven de drempel is de balk groen, eronder oranje. Tijdens het aanhouden krijgt het **timervak**
  dezelfde kleur, zodat de patiënt in één oogopslag ziet of de stem luid genoeg is.
- *Instellingen → Audio* bepaalt en bewaart de drempel (*Audio_Treshold*, standaard `0.090`), het bereik van de
  balk (*Audio_Min* `0.000`, *Audio_Max* `0.350`) en de versterking van de XVF3800-microfoon (*Audio_Gain*,
  standaard `100.00`).
- **XVF3800 bij het opstarten**: als de ReSpeaker XVF3800 is aangesloten, schakelt de app de automatische
  versterkingsregeling uit (`PP_AGCONOFF = 0`), zodat de niveaubalk het werkelijke volume van de patiënt toont, en
  zet de app `AUDIO_MGR_MIC_GAIN` op *Audio_Gain*. De versterking wordt opnieuw verstuurd bij elke wijziging en
  telkens wanneer in het menu een microfoon wordt gekozen. Als het apparaat wel wordt gevonden maar er niet naar
  geschreven kan worden (bijvoorbeeld omdat Windows libusb geen toegang heeft gegeven tot de besturingsinterface),
  meldt de statusbalk *XVF3800-instellingen niet toegepast*.
- Op **Stop** klikken, een ander deel kiezen of naar oefening 2 gaan stopt de reeks.

### Oefening 2, zinnen: overzicht

Tijdens het opnemen in oefening 2 wordt dezelfde niveaubalk getoond.

```
 ┌───────────┐ vasthouden ┌───────────────┐ loslaten +0,5 s ┌──────────────┐
 │  Opname-  │──────────▶ │  Recorder     │────────────────▶│ WAV bewaard  │
 │  knop     │            │ (sounddevice) │                 │ derniere_    │
 └───────────┘            └───────────────┘                 │  prise.wav   │
                                 │ mono float32             └──────────────┘
                                 │ omgezet naar 16 kHz
                                 ▼
                      ┌─────────────────────┐   achtergrondthread
                      │  SpeechToText       │   (interface blijft reageren)
                      │  faster-whisper, fr │
                      └─────────────────────┘
                                 │ herkende tekst
                                 ▼
                      ┌─────────────────────┐
                      │  score_words()      │  normaliseren → uitlijnen → %
                      └─────────────────────┘
                                 │
                                 ▼
                      ┌─────────────────────┐
                      │  Interface: woorden │  groen / oranje / rood,
                      │  in kleur + score   │  gemiste woorden onderstreept
                      └─────────────────────┘
```

### 1. Geluidsopname: `parkinsonaide/audio.py`

- **Apparaatkeuze**: bij het opstarten maakt de app een lijst van invoerapparaten (onder Windows alleen WASAPI, om
  dubbele vermeldingen en de door MME op 31 tekens afgekapte namen te vermijden). De app kiest in deze volgorde: de
  microfoon uit de instellingen, dan een apparaat met *ReSpeaker / XVF3800 / Seeed* in de naam, dan het
  standaardapparaat van het systeem.
- **Opnemen**: een `sounddevice.InputStream` schrijft mono `float32`-blokken naar een lijst zolang de knop
  ingedrukt is. Als het apparaat 16 kHz niet rechtstreeks ondersteunt, neemt het op met zijn standaardfrequentie en
  wordt het geluid na afloop **lineair omgezet naar 16 kHz** (wat Whisper verwacht).
- **Stopvertraging**: bij het loslaten van de knop wacht een `QTimer` `STOP_DELAY_MS = 500` ms voordat de opname
  stopt, zodat het einde van het laatste woord behouden blijft.
- De opname wordt als 16-bits PCM opgeslagen in `%APPDATA%\ParkinsonAide\derniere_prise.wav` voor de knop
  **Afspelen**.

### 2. Detectie van de XVF3800: `parkinsonaide/xvf3800.py`

De app leest de firmwareversie via een USB vendor control transfer (VID `0x2886`, PID `0x001A`), met hetzelfde
protocol als het voorbeeld `respeaker_get_doa.py` van Seeed Studio. Dit dient alleen om te bevestigen dat de
ReSpeaker is aangesloten en om de versie te tonen. Het geluid zelf loopt via de normale audiostack van Windows.
`libusb-package` levert de libusb-DLL onder Windows, dus er hoeft geen stuurprogramma geïnstalleerd te worden.

### 3. Spraakherkenning: `parkinsonaide/stt.py`

- Engine: **[faster-whisper](https://github.com/SYSTRAN/faster-whisper)** (MIT-licentie), een CTranslate2-versie
  van OpenAI Whisper. Het standaardmodel is `small` (~460 MB); in *Instellingen* kunt u kiezen van `tiny` tot
  `large-v3`.
- Het model wordt bij het opstarten **in een achtergrondthread** geladen en bij het eerste gebruik gedownload naar
  de Hugging Face-cache.
- Gebruikte instellingen: `language="fr"`, `"nl"`, `"de"` of `"en"` (volgens het menu *Langue / Taal / Sprache /
  Language*), `beam_size=5`, `vad_filter=True` (slaat stiltes over), `condition_on_previous_text=False`,
  `compute_type="int8"`.
- **GPU met automatische terugval op de CPU**: `device="auto"` gebruikt CUDA als dat aanwezig is. Ontbreken de
  NVIDIA-bibliotheken (cuBLAS / cuDNN), dan geeft het laden of transcriberen een CUDA/DLL-fout. De app vangt die
  op, laadt het model opnieuw op de CPU en probeert het nog eens, zodat de gebruiker de fout nooit ziet.
  CUDA-DLL's die via pip zijn geïnstalleerd, worden automatisch aan het DLL-zoekpad toegevoegd.
- Opnamen korter dan 0,1 s worden genegeerd.

### 4. Scoreberekening: `parkinsonaide/scoring.py`

1. **Normaliseren** van beide teksten tot woordenlijsten: kleine letters, accenten verwijderd, `œ`→`oe`, woorden
   gesplitst bij apostroffen en koppeltekens („L'homme” → `l homme`, „peut-être” → `peut etre`), leestekens
   weggelaten. Zo tellen kleine verschillen in spelling of interpunctie door Whisper niet als fouten.
2. **Uitlijnen** van de lijst met verwachte woorden en die met herkende woorden met `difflib.SequenceMatcher`. Dit
   vindt de langste gemeenschappelijke deelreeksen; woorden moeten dus **in de juiste volgorde** staan om mee te
   tellen. Extra woorden zoals „eh” kosten geen punten, maar leveren er ook geen op.
3. **Score** = `round(100 × herkende verwachte woorden / totaal aantal verwachte woorden)`.
4. **Kleuren**: elk getoond woord wordt gekoppeld aan zijn genormaliseerde delen. Een volledig herkend woord is
   groen, een gedeeltelijk herkend woord (bijvoorbeeld maar de helft van „peut-être”) is oranje en een niet herkend
   woord is rood. Gemiste verwachte woorden worden rood onderstreept in Phrase1.

### 5. Zinnen en navigatie: `parkinsonaide/phrases.py`, `gui.py`

- Een zinnenbestand is gewone UTF-8-tekst met **één zin per regel**. U kunt het maken, openen, bewerken en opslaan
  via het menu *Bestand*, en het laatste bestand wordt bij het opstarten opnieuw geopend.
- Er zijn zes zinnen zichtbaar. **Omhoog / Omlaag** verschuiven het venster één zin bij het loslaten van de knop.
  Omlaag is uitgeschakeld bij de eerste zin, Omhoog bij de laatste, en na het einde van het bestand worden lege
  regels getoond.
- Het resultaat (herkende tekst + score) wordt **per zinsnummer** bewaard en schuift met de zin mee. **Totale
  score** is het gemiddelde van alle zinnen die tot dan toe een score hebben. Dit geheugen wordt gewist als de app
  opnieuw start of een nieuw bestand wordt geladen.

### 6. Instellingen: `parkinsonaide/settings.py`

`%APPDATA%\ParkinsonAide\settings.json` bewaart het laatste zinnenbestand, de gekozen microfoon, de modelgrootte, de
taal (`fr` / `nl` / `de` / `en`), of er gedoneerd is (`donation_done`) en de audio-instellingen (drempel, minimum en maximum
van de balk, XVF3800-versterking). Alle teksten van de interface staan in `parkinsonaide/i18n.py`.

---

## Beperkingen om rekening mee te houden

- Het niveau in oefening 1 is de ruwe RMS van het microfoonsignaal. Het hangt af van de microfoon, de versterking,
  de afstand tot de mond en de eigen signaalverwerking van de XVF3800, dus de drempel moet per opstelling worden
  ingesteld. Het is geen gekalibreerde meting in dB SPL, en oefening 1 meet geen toonhoogte: de pictogrammen voor
  omhoog en omlaag zijn alleen aanwijzingen.
- De score meet de **verstaanbaarheid voor een spraakherkenner**, en niet rechtstreeks het volume, de toonhoogte of
  de prosodie van de stem. Een luide maar onduidelijk uitgesproken zin en een duidelijke maar te zachte zin kunnen
  allebei slecht scoren, om verschillende redenen. Gebruik de afspeelknop om daarnaar te luisteren.
- Whisper is een sterk taalmodel en „raadt” soms een woord uit de context, ook als het slecht is uitgesproken.
  Grotere modellen raden meer, dus een kleiner model kan juist een strengere beoordelaar zijn.
- Korte zinnen geven grove scores (één gemist woord op vier = 75 %).
- Dit is een oefenhulpmiddel en geen medisch hulpmiddel. Het ondersteunt het programma van een logopedist en
  vervangt dat niet.

---

## Licentie

Copyright 2026 Roel Jaspers. Gelicentieerd onder de [Apache-licentie, versie 2.0](LICENSE); zie ook
[NOTICE](NOTICE). Bibliotheken van derden behouden hun eigen licentie (PySide6 valt bijvoorbeeld onder LGPL-3.0 en
faster-whisper onder MIT). De hierboven genoemde documenten en tools van Seeed Studio / XMOS maken geen deel uit van
deze repository en vallen niet onder deze licentie.
