"""Textes de l'interface en français, néerlandais, allemand et anglais /
Teksten van de interface in het Frans, Nederlands, Duits en Engels.

La langue choisie sert aussi de langue pour la reconnaissance vocale.
"""

from __future__ import annotations

from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
from PySide6.QtWidgets import QApplication

LANGUAGES = [("fr", "Français"), ("nl", "Nederlands"), ("de", "Deutsch"), ("en", "English")]
DEFAULT_LANGUAGE = "fr"

# Fichier d'exemple livré pour chaque langue / Voorbeeldbestand per taal.
EXAMPLE_FILES = {"fr": "phrases_exemple.txt", "nl": "zinnen_voorbeeld.txt",
                 "de": "beispielsaetze.txt", "en": "example_phrases.txt"}

# Locale Qt de chaque langue (boîtes de dialogue standard, séparateur décimal…).
QT_LOCALES = {"fr": (QLocale.French, QLocale.France), "nl": (QLocale.Dutch, QLocale.Netherlands),
              "de": (QLocale.German, QLocale.Germany), "en": (QLocale.English, QLocale.UnitedKingdom)}

_lang = DEFAULT_LANGUAGE
_qt_translator: QTranslator | None = None

TEXTS: dict[str, dict[str, str]] = {
    "fr": {
        # Exercices
        "exercise": "EXERCICE {n}",
        # Écran Donation
        "donation_title": "Soutenez ParkinsonAide",
        "donation": (
            "ParkinsonAide est une application gratuite et open source. Si vous l'utilisez et souhaitez faire un don, je vous dis un grand MERCI : cela m'aide à la faire vivre.<br>"
            "Je vous enverrai un fichier, Donation.Done, à placer dans le dossier « Documents\\ParkinsonAide » de votre ordinateur. Au redémarrage, quatre nouvelles commandes apparaîtront dans le menu « Fichier » pour gérer plus facilement le fichier contenant le texte à lire, et cette première page de demande de don ne s'affichera plus.<br><br>"
            "Le don est facultatif : choisissez un exercice ci-dessus pour continuer."
        ),
        "donation_donate": "Faire\nun don",
        "ex1_part": "Partie {p}",
        "ex1_start": "Démarrer",
        "ex1_stop": "Arrêter",
        "ex1_counter": "Répétition",
        "ex1_timer": "Secondes",
        "ex1_level": "Niveau",
        "ex1_tips": (
            "<b style='font-size:15pt'>Exercice 1 : le son « A »</b><br><br>"
            "Choisissez une partie, puis cliquez sur « Démarrer ». Pendant le compte à rebours "
            "(chiffres rouges), inspirez bien. Quand l'icône apparaît, dites « A » fort et tenez-le.<br><br>"
            "• Partie 1 : tenez le « A » au même ton.<br>"
            "• Partie 2 : tenez le « A », puis montez le ton quand la flèche vers le haut apparaît.<br>"
            "• Partie 3 : tenez le « A », puis descendez le ton quand la flèche vers le bas apparaît.<br><br>"
            "<span style='font-size:11pt'>Choisir une autre partie ou cliquer sur « Arrêter » "
            "interrompt la série.</span>"
        ),
        # Boutons
        "tip_record": "Maintenir appuyé pendant la lecture de la phrase (touche ←)",
        "tip_play": "Écouter le dernier enregistrement (touche →)",
        "tip_down": "Phrase précédente (touche ↓)",
        "tip_up": "Phrase suivante (touche ↑)",
        # Menus
        "menu_file": "&Fichier",
        "act_new": "&Nouveau…",
        "act_open": "&Ouvrir…",
        "act_save": "&Enregistrer",
        "act_save_as": "Enregistrer &sous…",
        "act_edit": "&Modifier les phrases…",
        "act_quit": "&Quitter",
        "menu_settings": "&Réglages",
        "menu_mic": "&Microphone",
        "menu_model": "Modèle de &reconnaissance vocale",
        "menu_audio": "&Audio…",
        "audio_title": "Réglages audio",
        "audio_threshold": "Seuil (Audio_Treshold)",
        "audio_threshold_tip": "Au-dessus du seuil, le niveau est vert ; en dessous, orange.",
        "audio_min": "Minimum de la barre de niveau",
        "audio_max": "Maximum de la barre de niveau",
        "audio_gain": "Gain du micro XVF3800",
        "audio_gain_tip": "AUDIO_MGR_MIC_GAIN, envoyé au ReSpeaker XVF3800 au démarrage "
                          "et à chaque modification.",
        "audio_range_error": "Le maximum doit être plus grand que le minimum.",
        "menu_language": "&Langue / Taal / Sprache / Language",
        "menu_help": "&Aide",
        "act_guide": "&Guide d'utilisation",
        "guide_title": "Guide d'utilisation",
        "err_guide": "Impossible d'ouvrir le guide d'utilisation :\n{err}",
        "act_manual": "&Manuel",
        "manual_title": "Manuel",
        "err_manual": "Impossible d'ouvrir le manuel :\n{err}",
        "act_about": "À &propos",
        "mic_auto": "Automatique (ReSpeaker XVF3800 si présent)",
        "model_tiny": "Très rapide (tiny)",
        "model_base": "Rapide (base)",
        "model_small": "Équilibré (small)",
        "model_medium": "Précis (medium)",
        "model_large-v3": "Très précis (large-v3)",
        # Conseils
        "tips": (
            "Exercice inspiré de l'entraînement vocal intensif, sans lien avec LSVT Global.<br><br>"
            "<b>Conseils pour l'exercice</b><br>"
            "• Inspirez bien avant chaque phrase.<br>"
            "• Parlez plus fort que d'habitude : ce qui vous semble « trop fort » est souvent juste le bon volume.<br>"
            "• Faites-le tous les jours, 10 à 15 minutes, debout ou bien assis droit."
        ),
        # Dialogue de modification
        "edit_title": "Modifier les phrases",
        "edit_new_title": "Nouveau fichier de phrases",
        "edit_hint": "Une phrase par ligne. Les lignes vides sont ignorées.",
        "ok": "Valider",
        "cancel": "Annuler",
        # Fichiers
        "error": "Erreur",
        "err_open": "Impossible d'ouvrir le fichier :\n{path}\n\n{err}",
        "err_save": "Impossible d'enregistrer :\n{err}",
        "loaded": "Fichier chargé : {name} ({n} phrases)",
        "saved": "Fichier enregistré : {name}",
        "unsaved_title": "Modifications non enregistrées",
        "unsaved_text": "Le fichier de phrases a été modifié. Voulez-vous l'enregistrer ?",
        "new_unsaved": "Nouveau fichier non enregistré",
        "open_title": "Ouvrir un fichier de phrases",
        "save_title": "Enregistrer le fichier de phrases",
        "txt_filter": "Fichiers texte (*.txt);;Tous les fichiers (*)",
        "new_file_name": "nouvelles_phrases.txt",
        "edited": "Phrases modifiées (pensez à enregistrer)",
        "untitled": "Sans titre",
        # Affichage
        "phrase_pos": "Phrase {i} / {n}",
        "empty_file": "Le fichier ne contient aucune phrase. Utilisez Fichier → Modifier les phrases.",
        "instructions": "Maintenez le bouton rouge (ou la touche ←) appuyé "
                        "et lisez la première phrase à voix haute.",
        "no_speech": "(aucune parole reconnue)",
        "score": "Score : {s} %",
        "total": "Score total",
        "total_count": "{n} phrase(s) lue(s)",
        # Enregistrement
        "mic_title": "Microphone",
        "err_record": "Impossible de démarrer l'enregistrement :\n{err}",
        "recording": "● Enregistrement en cours…",
        "recording_hint": "Lisez la première phrase à voix haute, puis relâchez le bouton.",
        "err_wav": "Impossible d'enregistrer le fichier audio : {err}",
        "analysing": "Analyse de la parole en cours{wait}…",
        "analysing_wait": " (chargement du modèle, patientez…)",
        "stt_title": "Reconnaissance vocale",
        "err_stt": "Erreur pendant l'analyse :\n{err}",
        "play_title": "Lecture",
        "err_play": "Impossible de lire l'enregistrement :\n{err}",
        # Micro / modèle
        "default_device": "périphérique par défaut",
        "unavailable": "indisponible ({err})",
        "xvf_found": " — XVF3800 détecté (firmware {v})",
        "xvf_config_failed": " — réglages XVF3800 non appliqués",
        "xvf_missing": " — XVF3800 non détecté",
        "mic_info": "Microphone : {name}{xvf}",
        "model_loading": "Chargement du modèle de reconnaissance vocale « {size} »… "
                         "(le premier lancement télécharge le modèle)",
        "model_failed": "Échec du chargement du modèle de reconnaissance vocale",
        "err_model": "Impossible de charger le modèle « {size} » :\n{err}",
        "ready": "Prêt. {info}",
        "model_title": "Modèle",
        "wait_busy": "Attendez la fin de l'analyse en cours.",
        "language_set": "Langue : français (interface et reconnaissance vocale)",
        # À propos
        "about_title": "À propos de ParkinsonAide",
        "about": "<b>ParkinsonAide</b><br>Aide à l'entraînement de la parole pour les personnes "
                 "atteintes de la maladie de Parkinson.<br><br>"
                 "Reconnaissance vocale : faster-whisper (OpenAI Whisper, open source, licence MIT), "
                 "en français, néerlandais, allemand et anglais.<br>"
                 "Microphone conseillé : Seeed Studio ReSpeaker XVF3800.",
        "affiliate_note": "Les liens vers le ReSpeaker XVF3800 sont des liens affiliés : je peux toucher une commission.",
    },
    "nl": {
        "exercise": "OEFENING {n}",
        # Écran Donation
        "donation_title": "Steun ParkinsonAide",
        "donation": (
            "ParkinsonAide is een gratis opensource-app. Als u de app gebruikt en een donatie wilt doen, zeg ik u: heel hartelijk DANK! Zo kan ik de app in stand houden.<br>"
            "Ik stuur u een bestand, Donation.Done, dat u in de map „Documenten\\ParkinsonAide” op uw computer plaatst. Als u de app opnieuw start, komen er vier nieuwe opdrachten in het menu „Bestand” waarmee u het bestand met de voor te lezen tekst makkelijker beheert, en verschijnt deze eerste pagina met het donatieverzoek niet meer.<br><br>"
            "Doneren is niet verplicht: kies hierboven een oefening om verder te gaan."
        ),
        "donation_donate": "Doe een\ndonatie",
        "ex1_part": "Deel {p}",
        "ex1_start": "Start",
        "ex1_stop": "Stop",
        "ex1_counter": "Herhaling",
        "ex1_timer": "Seconden",
        "ex1_level": "Niveau",
        "ex1_tips": (
            "<b style='font-size:15pt'>Oefening 1: de klank „A”</b><br><br>"
            "Kies een deel en klik op „Start”. Adem goed in tijdens het aftellen (rode cijfers). "
            "Zodra het pictogram verschijnt, zegt u luid „A” en houdt u die vast.<br><br>"
            "• Deel 1: houd de „A” vast op dezelfde toon.<br>"
            "• Deel 2: houd de „A” vast en ga omhoog in toon zodra de pijl omhoog verschijnt.<br>"
            "• Deel 3: houd de „A” vast en ga omlaag in toon zodra de pijl omlaag verschijnt.<br><br>"
            "<span style='font-size:11pt'>Een ander deel kiezen of op „Stop” klikken "
            "onderbreekt de reeks.</span>"
        ),
        "tip_record": "Ingedrukt houden tijdens het voorlezen van de zin (toets ←)",
        "tip_play": "Laatste opname beluisteren (toets →)",
        "tip_down": "Vorige zin (toets ↓)",
        "tip_up": "Volgende zin (toets ↑)",
        "menu_file": "&Bestand",
        "act_new": "&Nieuw…",
        "act_open": "&Openen…",
        "act_save": "Op&slaan",
        "act_save_as": "Opslaan &als…",
        "act_edit": "Zinnen &bewerken…",
        "act_quit": "&Afsluiten",
        "menu_settings": "&Instellingen",
        "menu_mic": "&Microfoon",
        "menu_model": "&Spraakherkenningsmodel",
        "menu_audio": "&Audio…",
        "audio_title": "Audio-instellingen",
        "audio_threshold": "Drempel (Audio_Treshold)",
        "audio_threshold_tip": "Boven de drempel is het niveau groen, eronder oranje.",
        "audio_min": "Minimum van de niveaubalk",
        "audio_max": "Maximum van de niveaubalk",
        "audio_gain": "Versterking XVF3800-microfoon",
        "audio_gain_tip": "AUDIO_MGR_MIC_GAIN, naar de ReSpeaker XVF3800 gestuurd bij het opstarten "
                          "en bij elke wijziging.",
        "audio_range_error": "Het maximum moet groter zijn dan het minimum.",
        "menu_language": "&Langue / Taal / Sprache / Language",
        "menu_help": "&Help",
        "act_guide": "&Gebruikershandleiding",
        "guide_title": "Gebruikershandleiding",
        "err_guide": "Kan de gebruikershandleiding niet openen:\n{err}",
        "act_manual": "&Handleiding",
        "manual_title": "Handleiding",
        "err_manual": "Kan de handleiding niet openen:\n{err}",
        "act_about": "&Over",
        "mic_auto": "Automatisch (ReSpeaker XVF3800 indien aanwezig)",
        "model_tiny": "Zeer snel (tiny)",
        "model_base": "Snel (base)",
        "model_small": "Evenwichtig (small)",
        "model_medium": "Nauwkeurig (medium)",
        "model_large-v3": "Zeer nauwkeurig (large-v3)",
        "tips": (
            "Oefening geïnspireerd op intensieve stemtraining, niet verbonden aan LSVT Global.<br><br>"
            "<b>Tips voor de oefening</b><br>"
            "• Adem goed in voor elke zin.<br>"
            "• Spreek luider dan gewoonlijk: wat u „te luid” vindt, is vaak precies het juiste volume.<br>"
            "• Oefen elke dag 10 tot 15 minuten, staand of rechtop zittend."
        ),
        "edit_title": "Zinnen bewerken",
        "edit_new_title": "Nieuw zinnenbestand",
        "edit_hint": "Eén zin per regel. Lege regels worden genegeerd.",
        "ok": "OK",
        "cancel": "Annuleren",
        "error": "Fout",
        "err_open": "Kan het bestand niet openen:\n{path}\n\n{err}",
        "err_save": "Kan niet opslaan:\n{err}",
        "loaded": "Bestand geladen: {name} ({n} zinnen)",
        "saved": "Bestand opgeslagen: {name}",
        "unsaved_title": "Niet-opgeslagen wijzigingen",
        "unsaved_text": "Het zinnenbestand is gewijzigd. Wilt u het opslaan?",
        "new_unsaved": "Nieuw bestand niet opgeslagen",
        "open_title": "Zinnenbestand openen",
        "save_title": "Zinnenbestand opslaan",
        "txt_filter": "Tekstbestanden (*.txt);;Alle bestanden (*)",
        "new_file_name": "nieuwe_zinnen.txt",
        "edited": "Zinnen gewijzigd (vergeet niet op te slaan)",
        "untitled": "Naamloos",
        "phrase_pos": "Zin {i} / {n}",
        "empty_file": "Het bestand bevat geen zinnen. Gebruik Bestand → Zinnen bewerken.",
        "instructions": "Houd de rode knop (of de toets ←) ingedrukt "
                        "en lees de eerste zin hardop voor.",
        "no_speech": "(geen spraak herkend)",
        "score": "Score: {s} %",
        "total": "Totale score",
        "total_count": "{n} zin(nen) gelezen",
        "mic_title": "Microfoon",
        "err_record": "Kan de opname niet starten:\n{err}",
        "recording": "● Bezig met opnemen…",
        "recording_hint": "Lees de eerste zin hardop voor en laat dan de knop los.",
        "err_wav": "Kan het audiobestand niet opslaan: {err}",
        "analysing": "Spraak wordt geanalyseerd{wait}…",
        "analysing_wait": " (model wordt geladen, even geduld…)",
        "stt_title": "Spraakherkenning",
        "err_stt": "Fout tijdens de analyse:\n{err}",
        "play_title": "Afspelen",
        "err_play": "Kan de opname niet afspelen:\n{err}",
        "default_device": "standaardapparaat",
        "unavailable": "niet beschikbaar ({err})",
        "xvf_found": " — XVF3800 gevonden (firmware {v})",
        "xvf_config_failed": " — XVF3800-instellingen niet toegepast",
        "xvf_missing": " — XVF3800 niet gevonden",
        "mic_info": "Microfoon: {name}{xvf}",
        "model_loading": "Spraakherkenningsmodel „{size}” wordt geladen… "
                         "(bij de eerste start wordt het model gedownload)",
        "model_failed": "Laden van het spraakherkenningsmodel mislukt",
        "err_model": "Kan het model „{size}” niet laden:\n{err}",
        "ready": "Klaar. {info}",
        "model_title": "Model",
        "wait_busy": "Wacht tot de huidige analyse klaar is.",
        "language_set": "Taal: Nederlands (interface en spraakherkenning)",
        "about_title": "Over ParkinsonAide",
        "about": "<b>ParkinsonAide</b><br>Hulpmiddel om spraak te oefenen voor mensen "
                 "met de ziekte van Parkinson.<br><br>"
                 "Spraakherkenning: faster-whisper (OpenAI Whisper, open source, MIT-licentie), "
                 "in het Frans, Nederlands, Duits en Engels.<br>"
                 "Aanbevolen microfoon: Seeed Studio ReSpeaker XVF3800.",
        "affiliate_note": "De links naar de ReSpeaker XVF3800 zijn affiliatelinks: ik kan een commissie ontvangen.",
    },
    "de": {
        "exercise": "ÜBUNG {n}",
        # Écran Donation
        "donation_title": "Unterstützen Sie ParkinsonAide",
        "donation": (
            "ParkinsonAide ist eine kostenlose Open-Source-App. Wenn Sie sie nutzen und spenden möchten, sage ich: ein großes DANKESCHÖN! Das hilft mir, die App am Leben zu erhalten.<br>"
            "Ich schicke Ihnen eine Datei, Donation.Done, die Sie im Ordner „Dokumente\\ParkinsonAide“ auf Ihrem Computer ablegen. Nach einem Neustart der App gibt es im Menü „Datei“ vier neue Befehle, mit denen Sie die Datei mit dem vorzulesenden Text einfacher verwalten, und diese erste Seite mit der Spendenbitte erscheint nicht mehr.<br><br>"
            "Spenden ist freiwillig: Wählen Sie oben eine Übung, um fortzufahren."
        ),
        "donation_donate": "Jetzt\nspenden",
        "ex1_part": "Teil {p}",
        "ex1_start": "Start",
        "ex1_stop": "Stopp",
        "ex1_counter": "Wiederholung",
        "ex1_timer": "Sekunden",
        "ex1_level": "Pegel",
        "ex1_tips": (
            "<b style='font-size:15pt'>Übung 1: der Laut „A“</b><br><br>"
            "Wählen Sie einen Teil und klicken Sie auf „Start“. Atmen Sie während des Countdowns "
            "(rote Zahlen) tief ein. Sobald das Symbol erscheint, sagen Sie laut „A“ und halten es.<br><br>"
            "• Teil 1: Halten Sie das „A“ auf derselben Tonhöhe.<br>"
            "• Teil 2: Halten Sie das „A“ und gehen Sie mit der Stimme nach oben, sobald der Pfeil nach oben erscheint.<br>"
            "• Teil 3: Halten Sie das „A“ und gehen Sie mit der Stimme nach unten, sobald der Pfeil nach unten erscheint.<br><br>"
            "<span style='font-size:11pt'>Ein anderer Teil oder ein Klick auf „Stopp“ "
            "bricht die Serie ab.</span>"
        ),
        "tip_record": "Gedrückt halten, während Sie den Satz vorlesen (Taste ←)",
        "tip_play": "Letzte Aufnahme anhören (Taste →)",
        "tip_down": "Vorheriger Satz (Taste ↓)",
        "tip_up": "Nächster Satz (Taste ↑)",
        "menu_file": "&Datei",
        "act_new": "&Neu…",
        "act_open": "Ö&ffnen…",
        "act_save": "&Speichern",
        "act_save_as": "Speichern &unter…",
        "act_edit": "Sätze &bearbeiten…",
        "act_quit": "&Beenden",
        "menu_settings": "&Einstellungen",
        "menu_mic": "&Mikrofon",
        "menu_model": "&Spracherkennungsmodell",
        "menu_audio": "&Audio…",
        "audio_title": "Audio-Einstellungen",
        "audio_threshold": "Schwelle (Audio_Treshold)",
        "audio_threshold_tip": "Über der Schwelle ist der Pegel grün, darunter orange.",
        "audio_min": "Minimum der Pegelanzeige",
        "audio_max": "Maximum der Pegelanzeige",
        "audio_gain": "Verstärkung des XVF3800-Mikrofons",
        "audio_gain_tip": "AUDIO_MGR_MIC_GAIN, wird beim Start und bei jeder Änderung "
                          "an das ReSpeaker XVF3800 gesendet.",
        "audio_range_error": "Das Maximum muss größer als das Minimum sein.",
        "menu_language": "&Langue / Taal / Sprache / Language",
        "menu_help": "&Hilfe",
        "act_guide": "&Benutzerhandbuch",
        "guide_title": "Benutzerhandbuch",
        "err_guide": "Das Benutzerhandbuch kann nicht geöffnet werden:\n{err}",
        "act_manual": "&Handbuch",
        "manual_title": "Handbuch",
        "err_manual": "Das Handbuch kann nicht geöffnet werden:\n{err}",
        "act_about": "Ü&ber",
        "mic_auto": "Automatisch (ReSpeaker XVF3800, falls vorhanden)",
        "model_tiny": "Sehr schnell (tiny)",
        "model_base": "Schnell (base)",
        "model_small": "Ausgewogen (small)",
        "model_medium": "Genau (medium)",
        "model_large-v3": "Sehr genau (large-v3)",
        "tips": (
            "Übung nach dem Vorbild intensiven Stimmtrainings, ohne Verbindung zu LSVT Global.<br><br>"
            "<b>Tipps für die Übung</b><br>"
            "• Atmen Sie vor jedem Satz tief ein.<br>"
            "• Sprechen Sie lauter als gewohnt: Was Ihnen „zu laut“ vorkommt, ist oft genau die richtige Lautstärke.<br>"
            "• Üben Sie jeden Tag 10 bis 15 Minuten, im Stehen oder aufrecht sitzend."
        ),
        "edit_title": "Sätze bearbeiten",
        "edit_new_title": "Neue Satzdatei",
        "edit_hint": "Ein Satz pro Zeile. Leere Zeilen werden ignoriert.",
        "ok": "OK",
        "cancel": "Abbrechen",
        "error": "Fehler",
        "err_open": "Die Datei kann nicht geöffnet werden:\n{path}\n\n{err}",
        "err_save": "Speichern nicht möglich:\n{err}",
        "loaded": "Datei geladen: {name} ({n} Sätze)",
        "saved": "Datei gespeichert: {name}",
        "unsaved_title": "Ungespeicherte Änderungen",
        "unsaved_text": "Die Satzdatei wurde geändert. Möchten Sie sie speichern?",
        "new_unsaved": "Neue Datei nicht gespeichert",
        "open_title": "Satzdatei öffnen",
        "save_title": "Satzdatei speichern",
        "txt_filter": "Textdateien (*.txt);;Alle Dateien (*)",
        "new_file_name": "neue_saetze.txt",
        "edited": "Sätze geändert (bitte speichern)",
        "untitled": "Unbenannt",
        "phrase_pos": "Satz {i} / {n}",
        "empty_file": "Die Datei enthält keine Sätze. Verwenden Sie Datei → Sätze bearbeiten.",
        "instructions": "Halten Sie die rote Taste (oder die Taste ←) gedrückt "
                        "und lesen Sie den ersten Satz laut vor.",
        "no_speech": "(keine Sprache erkannt)",
        "score": "Ergebnis: {s} %",
        "total": "Gesamtergebnis",
        "total_count": "{n} Satz/Sätze gelesen",
        "mic_title": "Mikrofon",
        "err_record": "Die Aufnahme kann nicht gestartet werden:\n{err}",
        "recording": "● Aufnahme läuft…",
        "recording_hint": "Lesen Sie den ersten Satz laut vor und lassen Sie dann die Taste los.",
        "err_wav": "Die Audiodatei kann nicht gespeichert werden: {err}",
        "analysing": "Sprache wird analysiert{wait}…",
        "analysing_wait": " (Modell wird geladen, bitte warten…)",
        "stt_title": "Spracherkennung",
        "err_stt": "Fehler bei der Analyse:\n{err}",
        "play_title": "Wiedergabe",
        "err_play": "Die Aufnahme kann nicht abgespielt werden:\n{err}",
        "default_device": "Standardgerät",
        "unavailable": "nicht verfügbar ({err})",
        "xvf_found": " — XVF3800 gefunden (Firmware {v})",
        "xvf_config_failed": " — XVF3800-Einstellungen nicht übernommen",
        "xvf_missing": " — XVF3800 nicht gefunden",
        "mic_info": "Mikrofon: {name}{xvf}",
        "model_loading": "Spracherkennungsmodell „{size}“ wird geladen… "
                         "(beim ersten Start wird das Modell heruntergeladen)",
        "model_failed": "Laden des Spracherkennungsmodells fehlgeschlagen",
        "err_model": "Das Modell „{size}“ kann nicht geladen werden:\n{err}",
        "ready": "Bereit. {info}",
        "model_title": "Modell",
        "wait_busy": "Warten Sie, bis die laufende Analyse beendet ist.",
        "language_set": "Sprache: Deutsch (Oberfläche und Spracherkennung)",
        "about_title": "Über ParkinsonAide",
        "about": "<b>ParkinsonAide</b><br>Sprechtraining für Menschen "
                 "mit Parkinson.<br><br>"
                 "Spracherkennung: faster-whisper (OpenAI Whisper, Open Source, MIT-Lizenz), "
                 "auf Französisch, Niederländisch, Deutsch und Englisch.<br>"
                 "Empfohlenes Mikrofon: Seeed Studio ReSpeaker XVF3800.",
        "affiliate_note": "Die Links zum ReSpeaker XVF3800 sind Affiliate-Links: Ich erhalte eventuell eine Provision.",
    },
    "en": {
        "exercise": "EXERCISE {n}",
        # Écran Donation
        "donation_title": "Support ParkinsonAide",
        "donation": (
            "ParkinsonAide is a free, open-source app. If you've used it and would like to make a donation, I'd like to say: a big THANK YOU! It helps me keep the app running.<br>"
            "I'll send you a file, Donation.Done, which you'll need to place in the “Documents\\ParkinsonAide” folder on your computer. When you restart the app, it will add four new commands to the “File” menu, which will make it easier to manage the file containing the text to be read, and this first page with the donation request will no longer appear.<br><br>"
            "Donations are optional: choose an exercise from the list above to continue."
        ),
        "donation_donate": "Make a\ndonation",
        "ex1_part": "Part {p}",
        "ex1_start": "Start",
        "ex1_stop": "Stop",
        "ex1_counter": "Repetition",
        "ex1_timer": "Seconds",
        "ex1_level": "Level",
        "ex1_tips": (
            "<b style='font-size:15pt'>Exercise 1: the sound “A”</b><br><br>"
            "Choose a part, then click “Start”. Breathe in well during the countdown "
            "(red numbers). When the icon appears, say “A” loudly and hold it.<br><br>"
            "• Part 1: hold the “A” on the same pitch.<br>"
            "• Part 2: hold the “A”, then raise the pitch when the up arrow appears.<br>"
            "• Part 3: hold the “A”, then lower the pitch when the down arrow appears.<br><br>"
            "<span style='font-size:11pt'>Choosing another part or clicking “Stop” "
            "ends the series.</span>"
        ),
        "tip_record": "Hold down while reading the sentence aloud (← key)",
        "tip_play": "Listen to the last recording (→ key)",
        "tip_down": "Previous sentence (↓ key)",
        "tip_up": "Next sentence (↑ key)",
        "menu_file": "&File",
        "act_new": "&New…",
        "act_open": "&Open…",
        "act_save": "&Save",
        "act_save_as": "Save &as…",
        "act_edit": "&Edit sentences…",
        "act_quit": "&Quit",
        "menu_settings": "&Settings",
        "menu_mic": "&Microphone",
        "menu_model": "Speech &recognition model",
        "menu_audio": "&Audio…",
        "audio_title": "Audio settings",
        "audio_threshold": "Threshold (Audio_Treshold)",
        "audio_threshold_tip": "Above the threshold the level is green, below it orange.",
        "audio_min": "Level bar minimum",
        "audio_max": "Level bar maximum",
        "audio_gain": "XVF3800 microphone gain",
        "audio_gain_tip": "AUDIO_MGR_MIC_GAIN, sent to the ReSpeaker XVF3800 at startup "
                          "and on every change.",
        "audio_range_error": "The maximum must be greater than the minimum.",
        "menu_language": "&Langue / Taal / Sprache / Language",
        "menu_help": "&Help",
        "act_guide": "&User guide",
        "guide_title": "User guide",
        "err_guide": "Cannot open the user guide:\n{err}",
        "act_manual": "&Manual",
        "manual_title": "Manual",
        "err_manual": "Cannot open the manual:\n{err}",
        "act_about": "&About",
        "mic_auto": "Automatic (ReSpeaker XVF3800 if present)",
        "model_tiny": "Very fast (tiny)",
        "model_base": "Fast (base)",
        "model_small": "Balanced (small)",
        "model_medium": "Accurate (medium)",
        "model_large-v3": "Very accurate (large-v3)",
        "tips": (
            "Exercise inspired by intensive voice training, not affiliated with LSVT Global.<br><br>"
            "<b>Tips for the exercise</b><br>"
            "• Take a good breath before each sentence.<br>"
            "• Speak louder than usual: what feels “too loud” is often just the right volume.<br>"
            "• Practise every day for 10 to 15 minutes, standing or sitting up straight."
        ),
        "edit_title": "Edit sentences",
        "edit_new_title": "New sentence file",
        "edit_hint": "One sentence per line. Empty lines are ignored.",
        "ok": "OK",
        "cancel": "Cancel",
        "error": "Error",
        "err_open": "Cannot open the file:\n{path}\n\n{err}",
        "err_save": "Cannot save:\n{err}",
        "loaded": "File loaded: {name} ({n} sentences)",
        "saved": "File saved: {name}",
        "unsaved_title": "Unsaved changes",
        "unsaved_text": "The sentence file has been changed. Do you want to save it?",
        "new_unsaved": "New file not saved",
        "open_title": "Open a sentence file",
        "save_title": "Save the sentence file",
        "txt_filter": "Text files (*.txt);;All files (*)",
        "new_file_name": "new_sentences.txt",
        "edited": "Sentences changed (remember to save)",
        "untitled": "Untitled",
        "phrase_pos": "Sentence {i} / {n}",
        "empty_file": "The file contains no sentences. Use File → Edit sentences.",
        "instructions": "Hold down the red button (or the ← key) "
                        "and read the first sentence aloud.",
        "no_speech": "(no speech recognised)",
        "score": "Score: {s} %",
        "total": "Total score",
        "total_count": "{n} sentence(s) read",
        "mic_title": "Microphone",
        "err_record": "Cannot start recording:\n{err}",
        "recording": "● Recording…",
        "recording_hint": "Read the first sentence aloud, then release the button.",
        "err_wav": "Cannot save the audio file: {err}",
        "analysing": "Analysing speech{wait}…",
        "analysing_wait": " (loading the model, please wait…)",
        "stt_title": "Speech recognition",
        "err_stt": "Error during analysis:\n{err}",
        "play_title": "Playback",
        "err_play": "Cannot play the recording:\n{err}",
        "default_device": "default device",
        "unavailable": "unavailable ({err})",
        "xvf_found": " — XVF3800 found (firmware {v})",
        "xvf_config_failed": " — XVF3800 settings not applied",
        "xvf_missing": " — XVF3800 not found",
        "mic_info": "Microphone: {name}{xvf}",
        "model_loading": "Loading speech recognition model “{size}”… "
                         "(the first start downloads the model)",
        "model_failed": "Failed to load the speech recognition model",
        "err_model": "Cannot load the model “{size}”:\n{err}",
        "ready": "Ready. {info}",
        "model_title": "Model",
        "wait_busy": "Wait until the current analysis has finished.",
        "language_set": "Language: English (interface and speech recognition)",
        "about_title": "About ParkinsonAide",
        "about": "<b>ParkinsonAide</b><br>Speech practice for people "
                 "with Parkinson's disease.<br><br>"
                 "Speech recognition: faster-whisper (OpenAI Whisper, open source, MIT licence), "
                 "in French, Dutch, German and English.<br>"
                 "Recommended microphone: Seeed Studio ReSpeaker XVF3800.",
        "affiliate_note": "The ReSpeaker XVF3800 links are affiliate links: I may earn a commission.",
    },
}


def language() -> str:
    return _lang


def tr(key: str, **kwargs: object) -> str:
    """Texte dans la langue courante / Tekst in de huidige taal."""
    text = TEXTS.get(_lang, TEXTS[DEFAULT_LANGUAGE]).get(key) or TEXTS[DEFAULT_LANGUAGE][key]
    return text.format(**kwargs) if kwargs else text


def set_language(lang: str) -> str:
    """Change la langue (interface, boîtes de dialogue Qt) et renvoie la langue effective."""
    global _lang, _qt_translator
    _lang = lang if lang in TEXTS else DEFAULT_LANGUAGE
    QLocale.setDefault(QLocale(*QT_LOCALES[_lang]))
    app = QApplication.instance()
    if app is not None:
        if _qt_translator is not None:
            app.removeTranslator(_qt_translator)
        _qt_translator = QTranslator(app)
        if _qt_translator.load(f"qtbase_{_lang}", QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
            app.installTranslator(_qt_translator)
        else:
            _qt_translator = None
    return _lang
