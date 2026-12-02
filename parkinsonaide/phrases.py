"""Gestion du fichier texte de phrases (une phrase par ligne, UTF-8)."""

from __future__ import annotations

from pathlib import Path

DEFAULT_PHRASES_FR = [
    "Bonjour, je m'appelle Marie et j'habite à Paris.",
    "Il fait beau aujourd'hui, allons nous promener.",
    "Le chat dort tranquillement sur le canapé.",
    "Je voudrais une baguette et deux croissants, s'il vous plaît.",
    "Les enfants jouent dans le jardin après l'école.",
    "Mon frère prend le train tous les matins.",
    "Nous allons au marché le samedi matin.",
    "La soupe de légumes est prête, venez manger.",
    "Pouvez-vous parler plus fort, s'il vous plaît ?",
    "J'aime écouter de la musique en lisant un livre.",
    "Le facteur apporte le courrier à dix heures.",
    "Demain, nous irons voir nos amis à la campagne.",
]

DEFAULT_PHRASES_NL = [
    "Goedemorgen, ik heet Anna en ik woon in Utrecht.",
    "Het is mooi weer vandaag, laten we gaan wandelen.",
    "De kat slaapt rustig op de bank.",
    "Ik wil graag een bruin brood en twee krentenbollen, alstublieft.",
    "De kinderen spelen na school in de tuin.",
    "Mijn broer neemt elke ochtend de trein.",
    "Op zaterdagochtend gaan wij naar de markt.",
    "De groentesoep is klaar, kom maar eten.",
    "Kunt u wat harder praten, alstublieft?",
    "Ik luister graag naar muziek terwijl ik een boek lees.",
    "De postbode brengt de brieven om tien uur.",
    "Morgen gaan we onze vrienden op het platteland bezoeken.",
]

# Phrases d'exemple par langue / Voorbeeldzinnen per taal
DEFAULT_PHRASES = {"fr": DEFAULT_PHRASES_FR, "nl": DEFAULT_PHRASES_NL}


class PhraseFile:
    def __init__(self) -> None:
        self.path: Path | None = None
        self.phrases: list[str] = []
        self.modified = False

    def load(self, path: str | Path) -> None:
        path = Path(path)
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1252")
        self.phrases = [line.strip() for line in text.splitlines() if line.strip()]
        self.path = path
        self.modified = False

    def save(self, path: str | Path | None = None) -> None:
        if path is not None:
            self.path = Path(path)
        if self.path is None:
            raise ValueError("Aucun chemin de fichier")
        self.path.write_text("\n".join(self.phrases) + "\n", encoding="utf-8")
        self.modified = False

    def new(self) -> None:
        self.path = None
        self.phrases = []
        self.modified = False

    def set_phrases(self, phrases: list[str]) -> None:
        cleaned = [p.strip() for p in phrases if p.strip()]
        if cleaned != self.phrases:
            self.phrases = cleaned
            self.modified = True

    def __len__(self) -> int:
        return len(self.phrases)

    def get(self, index: int) -> str:
        return self.phrases[index] if 0 <= index < len(self.phrases) else ""
