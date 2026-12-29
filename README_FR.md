# ParkinsonAide — pourquoi, où et comment

ParkinsonAide est une petite application de bureau Windows pour s'entraîner à parler chez soi. Elle propose
deux exercices, à choisir avec les boutons **EXERCICE 1 / EXERCICE 2** en haut de la fenêtre :

- **Exercice 1 : la voix (« A » tenu)**. Tenez un « A » pendant 10 secondes (partie 1), ou tenez-le brièvement
  puis montez le ton (partie 2) ou descendez-le (partie 3). Un compte à rebours, un compteur de répétitions et
  une barre de niveau en temps réel indiquent si la voix est assez forte.
- **Exercice 2 : les phrases**. Lisez à voix haute une phrase en français, néerlandais, allemand ou anglais.
  L'application transcrit ce qu'elle a entendu, montre quels mots ont été compris et donne un score.

**Langue** : le menu *Langue / Taal / Sprache / Language* permet de passer du français au néerlandais, à
l'allemand ou à l'anglais. Ce choix détermine à la fois la langue de l'interface et celle de la reconnaissance
vocale, et il est mémorisé. Si le fichier de phrases d'exemple est ouvert, il est remplacé par l'exemple dans la
nouvelle langue (`phrases_exemple.txt` / `zinnen_voorbeeld.txt` / `beispielsaetze.txt` / `example_phrases.txt`).

**Clavier** : dans l'exercice 2, les quatre boutons peuvent aussi être commandés avec les touches fléchées :

| Touche | Bouton | Action |
|---|---|---|
| ← Gauche (maintenir) | Enregistrer | enregistre tant que la touche est maintenue, s'arrête 0,5 s après le relâchement |
| → Droite | Écouter | lit le dernier enregistrement |
| ↓ Bas | Bas | phrase précédente (au relâchement de la touche) |
| ↑ Haut | Haut | phrase suivante (au relâchement de la touche) |

---

## Pourquoi

Je suis à la retraite et j'ai la maladie de Parkinson.
Début 2026, j'ai séjourné à l'établissement de santé de Quingey (France).
J'y ai appris la méthode LSVT LOUD, une technique d'orthophonie conçue spécialement pour la maladie de Parkinson.
Cette méthode m'a bien réussi, mais, de retour chez moi, je n'ai pas trouvé d'orthophoniste (la liste d'attente dépassait un an). J'ai donc entrepris de créer cette application.

### Le problème

Chez de nombreuses personnes atteintes de la maladie de Parkinson, la parole se modifie (*dysarthrie hypokinétique*) :

- une voix plus faible, souvent sans que la personne s'en rende compte,
- une articulation moins précise, avec des fins de mots et des consonnes qui s'estompent,
- une élocution plus plate, plus monotone, et parfois un débit précipité.

L'orthophonie (par exemple les programmes de type LSVT LOUD) aide, mais elle repose sur un **entraînement
régulier et répété**, et l'essentiel de cet entraînement se fait à la maison, sans thérapeute pour dire si une
phrase était claire.

### L'idée

**L'exercice 1** travaille la voix elle-même : le volume et l'étendue vocale. Le patient tient un « A » en
regardant une barre de niveau qui devient **verte** au-dessus d'un seuil de volume et **orange** en dessous.
« Assez fort » devient ainsi quelque chose qu'il peut voir au lieu de le deviner.

**L'exercice 2** travaille l'intelligibilité. Il utilise un moteur de reconnaissance vocale comme **auditeur
impartial** :

> Si une machine peut vous comprendre, une personne à l'autre bout de la pièce le peut probablement aussi.

Le patient lit une phrase connue. L'application compare ce que le moteur a compris avec ce qui devait être dit.
Chaque mot clairement compris devient vert, et chaque mot manqué est souligné en rouge. Le patient sait
immédiatement et objectivement *quels* mots demandent plus d'effort, sans avoir besoin de quelqu'un d'autre dans
la pièce.

### Les choix de conception qui en découlent

| Choix | Raison |
|---|---|
| **Rythme fixe dans l'exercice 1** | 10 répétitions, chacune avec un compte à rebours rouge de 3 secondes, puis la tenue du son. Le patient n'a qu'à suivre l'écran. |
| **Seuil de volume réglable** | Ce que « assez fort » veut dire dépend du microphone, de la pièce et du patient. Le thérapeute le règle une fois dans *Réglages → Audio*. |
| **Bouton à maintenir pour parler** | Un seul geste simple, sans menus. L'enregistrement continue 0,5 s après le relâchement pour ne pas couper le dernier mot. |
| **Grands caractères, peu de boutons (ou touches fléchées), interface en français, néerlandais, allemand ou anglais** | Conçu pour les personnes âgées et celles dont la motricité est réduite. |
| **Liste de phrases connues** | Le score n'a de sens que si la phrase attendue est connue. Les thérapeutes ou les proches peuvent écrire des fichiers de phrases qui ciblent certains sons. |
| **Aucun « indice » donné au moteur** | Whisper ne reçoit **pas** la phrase attendue (`initial_prompt`). Avec un indice, il « entendrait » des mots qui n'ont pas été prononcés clairement, ce qui irait à l'encontre du but recherché. |
| **Reconnaissance vocale hors ligne et open source** | Le son ne quitte jamais le PC (confidentialité), il n'y a pas d'abonnement, et tout fonctionne sans Internet après le premier téléchargement du modèle. |
| **Microphone ReSpeaker XVF3800** | Un réseau de 4 microphones avec formation de faisceaux, réduction du bruit et annulation d'écho intégrées donne un son plus net dans un salon ordinaire. Tout autre microphone fonctionne aussi. |
| **Mémoire par phrase + score total** | Le patient peut enchaîner plusieurs phrases au cours d'une séance et voir sa progression globale. |
| **Bouton de réécoute** | S'entendre fait partie de la thérapie. Les patients découvrent souvent qu'ils parlent moins fort qu'ils ne le pensaient. |

---

## Où

### Où l'application s'utilise

- **À la maison**, sur le PC Windows 10/11 du patient, entre les séances d'orthophonie. Un thérapeute ou un
  proche peut préparer des fichiers de phrases.
- **Matériel** : tout PC capable de faire tourner Windows 10/11, plus un microphone. Le microphone recommandé est
  le **Seeed Studio ReSpeaker XVF3800** (USB), posé sur la table devant le patient. Un micro-casque ou le
  microphone d'un ordinateur portable convient aussi.
- **Pas besoin d'Internet** après le premier démarrage, qui télécharge le modèle vocal une fois pour toutes. Tout
  le son est traité localement et ne quitte jamais le PC.

### Où se trouvent les fichiers sur le disque

| Quoi | Exécution depuis les sources | Version installée |
|---|---|---|
| Programme | ce dépôt (`python -m parkinsonaide` ou `ParkinsonAide.bat`) | `%LOCALAPPDATA%\Programs\ParkinsonAide\` (installation par utilisateur, sans droits d'administrateur) ou `C:\Program Files\ParkinsonAide\` si installé pour tous les utilisateurs |
| Fichiers de phrases (`*.txt`) | `phrases\` dans le dépôt | `Documents\ParkinsonAide\` |
| Icônes des exercices et des boutons | `icons\` | incluses dans le dossier du programme |
| Réglages | `%APPDATA%\ParkinsonAide\settings.json` | idem |
| Dernier enregistrement | `%APPDATA%\ParkinsonAide\derniere_prise.wav` | idem |
| Modèle vocal Whisper | cache Hugging Face : `%USERPROFILE%\.cache\huggingface\hub\` | idem |
| Installateur généré | `dist\ParkinsonAide-Setup-<version>.exe` (créé avec `parkinsonaide\installer\build.ps1`) | — |

### Où trouver les éléments dans le dépôt

| Chemin | Contenu |
|---|---|
| `parkinsonaide/` | Code source de l'application (voir [Comment ça marche](#comment-ça-marche)) |
| `parkinsonaide/installer/` | Fichier spec PyInstaller, script Inno Setup, générateur d'icône, `build.ps1` |
| `phrases/` | Fichiers de phrases d'exemple (`phrases_exemple.txt` français, `zinnen_voorbeeld.txt` néerlandais, `beispielsaetze.txt` allemand, `example_phrases.txt` anglais) |
| `icons/`, `pictures/` | Icônes des boutons et de l'exercice 1 (`Asustain`, `AtoneUp`, `AtoneDown`), maquettes de l'interface |
| `Docs/FD.md` | Spécification fonctionnelle (les deux exercices) |
| `requirements.txt` | Dépendances Python (paquets optionnels pour GPU NVIDIA en commentaire) |
| `ParkinsonAide.bat` | Lance l'application depuis les sources |
| `Docs/` | Emplacement local (ignoré par git) pour le guide d'utilisation du XVF3800, l'outil `xvf_host` et ses scripts d'exemple, ainsi que l'installateur de ReSpeaker Console. Ce sont des fichiers tiers de Seeed Studio / XMOS qui ne font pas partie de ce dépôt : téléchargez-les auprès de Seeed Studio. |

---

## Comment ça marche

### Démarrer depuis les sources

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m parkinsonaide      # ou double-cliquez sur ParkinsonAide.bat
```

### Créer l'installateur

```powershell
.venv\Scripts\pip install pyinstaller
winget install JRSoftware.InnoSetup
powershell -ExecutionPolicy Bypass -File parkinsonaide\installer\build.ps1
```

La version provient de `parkinsonaide/__init__.py` (`__version__`) ; le résultat est
`dist\ParkinsonAide-Setup-<version>.exe`.

### Exercice 1, « A » tenu : `parkinsonaide/exercise1.py`, `levelbar.py`

- Choisissez la **partie 1, 2 ou 3** et cliquez sur **Démarrer**. Une série compte **10 répétitions** (*Field_Counter*).
- Chaque répétition commence par un **compte à rebours de préparation de 3 secondes** (le minuteur va de −3 à 0
  en rouge, sans icône). La tenue du son commence ensuite et une icône montre ce qu'il faut faire :

  | Partie | Seconde 1 | À partir de la seconde 2 | Fin de la tenue |
  |---|---|---|---|
  | 1 | tenir le « A » | tenir le « A » | 10 s |
  | 2 | tenir le « A » | **monter** le ton | 6 s |
  | 3 | tenir le « A » | **descendre** le ton | 6 s |

- **Volume** : `LevelMeter` (dans `audio.py`) ouvre le microphone choisi et calcule la **valeur efficace (RMS) de
  chaque bloc de 50 ms** (0,0 – 1,0, pleine échelle = 1,0). Dix fois par seconde, cette valeur met à jour la barre
  de niveau (*Slider_Audio*, de *Audio_Min* à *Audio_Max*, par défaut 0,000 – 0,350, avec un repère noir au niveau
  du seuil) et le nombre affiché à côté. Au-dessus du seuil, la barre est verte ; en dessous, elle est orange.
  Pendant la tenue, la **case du minuteur** prend la même couleur : le patient voit d'un coup d'œil s'il parle
  assez fort.
- *Réglages → Audio* définit et enregistre le seuil (*Audio_Treshold*, par défaut `0.090`), la plage de la barre
  (*Audio_Min* `0.000`, *Audio_Max* `0.350`) et le gain du microphone XVF3800 (*Audio_Gain*, par défaut `100.00`).
- **XVF3800 au démarrage** : si le ReSpeaker XVF3800 est connecté, l'application désactive son contrôle automatique
  de gain (`PP_AGCONOFF = 0`) pour que la barre de niveau montre le volume réel du patient, et règle
  `AUDIO_MGR_MIC_GAIN` sur *Audio_Gain*. Le gain est renvoyé à chaque modification et chaque fois qu'un microphone
  est choisi dans le menu. Si l'appareil est détecté mais qu'il est impossible d'y écrire (par exemple quand
  Windows n'a pas donné à libusb l'accès à son interface de contrôle), la barre d'état affiche
  *réglages XVF3800 non appliqués*.
- Cliquer sur **Arrêter**, choisir une autre partie ou passer à l'exercice 2 interrompt la série.

### Exercice 2, les phrases : vue d'ensemble

La même barre de niveau est affichée pendant l'enregistrement dans l'exercice 2.

```
 ┌───────────┐ maintenir ┌───────────────┐ relâcher +0,5 s ┌──────────────┐
 │  Bouton   │─────────▶ │  Recorder     │────────────────▶│ WAV enregis- │
 │  Enreg.   │           │ (sounddevice) │                 │ tré derniere_│
 └───────────┘           └───────────────┘                 │  prise.wav   │
                                │ float32 mono             └──────────────┘
                                │ rééchantillonné à 16 kHz
                                ▼
                     ┌─────────────────────┐   thread d'arrière-plan
                     │  SpeechToText       │   (l'interface reste réactive)
                     │  faster-whisper, fr │
                     └─────────────────────┘
                                │ texte reconnu
                                ▼
                     ┌─────────────────────┐
                     │  score_words()      │  normaliser → aligner → %
                     └─────────────────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │  Interface : mots   │  vert / orange / rouge,
                     │  colorés + score    │  mots manqués soulignés
                     └─────────────────────┘
```

### 1. Capture audio : `parkinsonaide/audio.py`

- **Choix du périphérique** : au démarrage, l'application liste les périphériques d'entrée (WASAPI uniquement sous
  Windows, pour éviter les doublons et la troncature des noms à 31 caractères de MME). Elle choisit, dans cet
  ordre : le microphone enregistré dans les réglages, puis tout périphérique dont le nom contient *ReSpeaker /
  XVF3800 / Seeed*, puis le périphérique par défaut du système.
- **Enregistrement** : un `sounddevice.InputStream` écrit des blocs mono `float32` dans une liste tant que le
  bouton est maintenu. Si le périphérique ne prend pas en charge 16 kHz nativement, il enregistre à sa fréquence
  par défaut et le son est **rééchantillonné linéairement à 16 kHz** (ce qu'attend Whisper) à la fin de
  l'enregistrement.
- **Délai d'arrêt** : quand le bouton est relâché, un `QTimer` attend `STOP_DELAY_MS = 500` ms avant l'arrêt, afin
  de conserver la fin du dernier mot.
- La prise est enregistrée en PCM 16 bits dans `%APPDATA%\ParkinsonAide\derniere_prise.wav` pour le bouton
  **Écouter**.

### 2. Détection du XVF3800 : `parkinsonaide/xvf3800.py`

L'application lit la version du firmware par un transfert de contrôle USB « vendor » (VID `0x2886`, PID `0x001A`),
avec le même protocole que l'exemple `respeaker_get_doa.py` de Seeed Studio. Cela sert uniquement à confirmer que
le ReSpeaker est connecté et à afficher sa version. Le son lui-même passe par la pile audio normale de Windows.
`libusb-package` fournit la DLL libusb sous Windows : aucune installation de pilote n'est nécessaire.

### 3. Reconnaissance vocale : `parkinsonaide/stt.py`

- Moteur : **[faster-whisper](https://github.com/SYSTRAN/faster-whisper)** (licence MIT), un portage CTranslate2
  d'OpenAI Whisper. Le modèle par défaut est `small` (~460 Mo) ; on peut choisir de `tiny` à `large-v3` dans
  *Réglages*.
- Le modèle est chargé **dans un thread d'arrière-plan** au démarrage et téléchargé dans le cache Hugging Face à la
  première utilisation.
- Paramètres utilisés : `language="fr"`, `"nl"`, `"de"` ou `"en"` (selon le menu *Langue / Taal / Sprache /
  Language*), `beam_size=5`, `vad_filter=True` (ignore les silences), `condition_on_previous_text=False`,
  `compute_type="int8"`.
- **GPU avec repli automatique sur le CPU** : `device="auto"` utilise CUDA s'il est présent. Si les bibliothèques
  NVIDIA (cuBLAS / cuDNN) sont absentes, le chargement ou la transcription déclenche une erreur CUDA/DLL.
  L'application l'intercepte, recharge le modèle sur le CPU et réessaie : l'utilisateur ne voit jamais l'erreur.
  Les DLL CUDA installées via pip sont ajoutées automatiquement au chemin de recherche des DLL.
- Les enregistrements de moins de 0,1 s sont ignorés.

### 4. Calcul du score : `parkinsonaide/scoring.py`

1. **Normaliser** les deux textes en listes de mots : minuscules, accents supprimés, `œ`→`oe`, mots séparés aux
   apostrophes et aux traits d'union (« L'homme » → `l homme`, « peut-être » → `peut etre`), ponctuation
   supprimée. Ainsi, les petites différences d'orthographe ou de ponctuation de Whisper ne comptent pas comme des
   erreurs.
2. **Aligner** la liste des mots de référence et celle des mots reconnus avec `difflib.SequenceMatcher`. Cette
   méthode trouve les plus longues sous-séquences communes : les mots doivent donc apparaître **dans l'ordre** pour
   compter. Les mots en trop comme « euh » ne font pas perdre de points, mais n'en rapportent pas non plus.
3. **Score** = `round(100 × mots de référence reconnus / total des mots de référence)`.
4. **Coloration** : chaque mot affiché est relié à ses parties normalisées. Un mot entièrement reconnu est vert, un
   mot partiellement reconnu (par exemple seulement la moitié de « peut-être ») est orange, et un mot non reconnu
   est rouge. Les mots de référence manqués sont soulignés en rouge dans Phrase1.

### 5. Phrases et navigation : `parkinsonaide/phrases.py`, `gui.py`

- Un fichier de phrases est un simple texte UTF-8 avec **une phrase par ligne**. On peut le créer, l'ouvrir, le
  modifier et l'enregistrer depuis le menu *Fichier*, et le dernier fichier est rouvert au démarrage.
- Six phrases sont visibles. **Haut / Bas** décalent la fenêtre d'une phrase au relâchement du bouton. Bas est
  désactivé à la première phrase, Haut à la dernière, et des lignes vides sont affichées après la fin du fichier.
- Le résultat (texte reconnu + score) est conservé **par numéro de phrase** et se déplace avec la phrase.
  **Score total** est la moyenne de toutes les phrases notées jusque-là. Cette mémoire est effacée quand
  l'application redémarre ou qu'un nouveau fichier est chargé.

### 6. Réglages : `parkinsonaide/settings.py`

`%APPDATA%\ParkinsonAide\settings.json` conserve le dernier fichier de phrases, le microphone choisi, la taille du
modèle, la langue (`fr` / `nl` / `de` / `en`), l'indication qu'un don a été fait (`donation_done`) et les réglages audio (seuil, minimum et
maximum de la barre, gain du XVF3800). Tous les textes de l'interface se trouvent dans `parkinsonaide/i18n.py`.

---

## Limites à garder à l'esprit

- Le niveau de l'exercice 1 est la valeur RMS brute du signal du microphone. Il dépend du microphone, de son gain,
  de la distance à la bouche et du traitement propre au XVF3800 : le seuil doit donc être réglé pour chaque
  installation. Ce n'est pas une mesure étalonnée en dB SPL, et l'exercice 1 ne mesure pas la hauteur de la voix :
  les icônes de montée et de descente sont de simples indications.
- Le score mesure **l'intelligibilité pour un moteur de reconnaissance vocale**, et non directement le volume, la
  hauteur ou la prosodie de la voix. Une phrase forte mais mal articulée et une phrase claire mais trop faible
  peuvent toutes deux obtenir un mauvais score, pour des raisons différentes. Utilisez le bouton de réécoute pour
  repérer ces défauts.
- Whisper est un puissant modèle de langage et « devine » parfois un mot d'après le contexte, même s'il a été mal
  prononcé. Les grands modèles devinent davantage : un modèle plus petit peut donc être un juge plus sévère.
- Les phrases courtes donnent des scores peu précis (un mot manqué sur quatre = 75 %).
- Cette application est une aide à l'entraînement et non un dispositif médical. Elle accompagne le programme d'un
  orthophoniste et ne le remplace pas.

---

## Licence

Copyright 2026 Roel Jaspers. Distribué sous la [licence Apache, version 2.0](LICENSE) ; voir aussi
[NOTICE](NOTICE). Les bibliothèques tierces conservent leurs propres licences (par exemple, PySide6 est sous
LGPL-3.0 et faster-whisper sous MIT). Les documents et outils de Seeed Studio / XMOS mentionnés plus haut ne font
pas partie de ce dépôt et ne sont pas couverts par cette licence.
