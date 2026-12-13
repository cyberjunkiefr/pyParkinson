"""Textes de l'interface en français et en néerlandais / Teksten van de interface in het Frans en Nederlands.

La langue choisie sert aussi de langue pour la reconnaissance vocale.
"""

from __future__ import annotations

from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
from PySide6.QtWidgets import QApplication

LANGUAGES = [("fr", "Français"), ("nl", "Nederlands")]
DEFAULT_LANGUAGE = "fr"

# Fichier d'exemple livré pour chaque langue / Voorbeeldbestand per taal.
EXAMPLE_FILES = {"fr": "phrases_exemple.txt", "nl": "zinnen_voorbeeld.txt"}

_lang = DEFAULT_LANGUAGE
_qt_translator: QTranslator | None = None

TEXTS: dict[str, dict[str, str]] = {
    "fr": {
        # Exercices
        "exercise": "EXERCICE {n}",
        "ex1_part": "Partie {p}",
        "ex1_start": "Démarrer",
        "ex1_stop": "Arrêter",
        "ex1_counter": "Répétition",
        "ex1_timer": "Secondes",
        "ex1_level": "Niveau",
        "ex1_tips": (
            "<b style='font-size:15pt'>Exercice 1 : le son « A »</b><br><br>"
            "Choisissez une partie, puis cliquez sur « Démarrer ». Pendant le compte à rebours "
            "(chiffres gris), inspirez bien. Quand l'icône apparaît, dites « A » fort et tenez-le.<br><br>"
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
        "menu_threshold": "&Seuil du niveau audio…",
        "threshold_title": "Seuil du niveau audio",
        "threshold_label": "Seuil (0.0 – 1.0) de l'exercice 1 :\n"
                           "au-dessus, le fond du chronomètre devient vert, en dessous orange.",
        "menu_language": "&Langue / Taal",
        "menu_help": "&Aide",
        "act_about": "À &propos",
        "mic_auto": "Automatique (ReSpeaker XVF3800 si présent)",
        "model_tiny": "Très rapide (tiny)",
        "model_base": "Rapide (base)",
        "model_small": "Équilibré (small)",
        "model_medium": "Précis (medium)",
        "model_large-v3": "Très précis (large-v3)",
        # Conseils
        "tips": (
            "<b style='font-size:15pt'>Conseils pour l'exercice</b><br><br>"
            "• Inspirez bien avant chaque phrase.<br>"
            "• Parlez plus fort que d'habitude : ce qui vous semble « trop fort » "
            "est souvent juste le bon volume.<br>"
            "• Faites-le tous les jours, 10 à 15 minutes, debout ou bien assis droit.<br>"
            "• Un orthophoniste peut proposer un programme adapté (par exemple la méthode "
            "LSVT LOUD, conçue pour la maladie de Parkinson).<br><br>"
            "<span style='font-size:11pt'>Clavier : ← enregistrer (maintenir) · → écouter · "
            "↓ phrase précédente · ↑ phrase suivante</span>"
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
                 "en français et en néerlandais.<br>"
                 "Microphone conseillé : Seeed Studio ReSpeaker XVF3800.",
    },
    "nl": {
        "exercise": "OEFENING {n}",
        "ex1_part": "Deel {p}",
        "ex1_start": "Start",
        "ex1_stop": "Stop",
        "ex1_counter": "Herhaling",
        "ex1_timer": "Seconden",
        "ex1_level": "Niveau",
        "ex1_tips": (
            "<b style='font-size:15pt'>Oefening 1: de klank „A”</b><br><br>"
            "Kies een deel en klik op „Start”. Adem goed in tijdens het aftellen (grijze cijfers). "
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
        "menu_threshold": "&Drempel geluidsniveau…",
        "threshold_title": "Drempel geluidsniveau",
        "threshold_label": "Drempel (0.0 – 1.0) voor oefening 1:\n"
                           "erboven wordt de achtergrond van de timer groen, eronder oranje.",
        "menu_language": "&Langue / Taal",
        "menu_help": "&Help",
        "act_about": "&Over",
        "mic_auto": "Automatisch (ReSpeaker XVF3800 indien aanwezig)",
        "model_tiny": "Zeer snel (tiny)",
        "model_base": "Snel (base)",
        "model_small": "Evenwichtig (small)",
        "model_medium": "Nauwkeurig (medium)",
        "model_large-v3": "Zeer nauwkeurig (large-v3)",
        "tips": (
            "<b style='font-size:15pt'>Tips voor de oefening</b><br><br>"
            "• Adem goed in voor elke zin.<br>"
            "• Spreek luider dan gewoonlijk: wat u „te luid” vindt, "
            "is vaak precies het juiste volume.<br>"
            "• Oefen elke dag 10 tot 15 minuten, staand of rechtop zittend.<br>"
            "• Een logopedist kan een aangepast programma voorstellen (bijvoorbeeld de "
            "LSVT LOUD-methode, ontwikkeld voor de ziekte van Parkinson).<br><br>"
            "<span style='font-size:11pt'>Toetsenbord: ← opnemen (ingedrukt houden) · → beluisteren · "
            "↓ vorige zin · ↑ volgende zin</span>"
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
                 "in het Frans en het Nederlands.<br>"
                 "Aanbevolen microfoon: Seeed Studio ReSpeaker XVF3800.",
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
    locale = QLocale(QLocale.French, QLocale.France) if _lang == "fr" else QLocale(QLocale.Dutch, QLocale.Netherlands)
    QLocale.setDefault(locale)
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
