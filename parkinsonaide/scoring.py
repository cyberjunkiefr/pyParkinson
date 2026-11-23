"""Comparaison mot à mot entre la phrase de référence et le texte reconnu."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher

_APOSTROPHES = "'’`´ʼ"
_WORD_RE = re.compile(r"[a-z0-9]+")


def _strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn")


def normalize_words(text: str) -> list[str]:
    """Découpe un texte en mots normalisés (minuscules, sans accents ni ponctuation).

    « L'homme » donne ["l", "homme"] ; « peut-être » donne ["peut", "etre"].
    """
    text = text.lower()
    for a in _APOSTROPHES:
        text = text.replace(a, " ")
    text = text.replace("œ", "oe").replace("æ", "ae")
    text = _strip_accents(text)
    return _WORD_RE.findall(text)


def token_status(text: str, matched: list[bool]) -> list[tuple[str, float]]:
    """Associe chaque mot affiché (séparé par des espaces) à sa part de mots retrouvés.

    Retourne [(mot_affiché, fraction 0..1 ou -1 si aucun mot normalisé)].
    """
    out: list[tuple[str, float]] = []
    pos = 0
    for token in text.split():
        n = len(normalize_words(token))
        if n == 0:
            out.append((token, -1.0))
            continue
        flags = matched[pos:pos + n]
        pos += n
        out.append((token, sum(flags) / n if flags else 0.0))
    return out


@dataclass
class ScoreResult:
    score: int                    # 0 .. 100
    reference_matched: list[bool]  # pour chaque mot de la référence
    hypothesis_matched: list[bool]  # pour chaque mot reconnu


def score_words(reference: str, hypothesis: str) -> ScoreResult:
    """Pourcentage des mots de la référence retrouvés (dans l'ordre) dans le texte reconnu."""
    ref = normalize_words(reference)
    hyp = normalize_words(hypothesis)
    ref_ok = [False] * len(ref)
    hyp_ok = [False] * len(hyp)
    if not ref:
        return ScoreResult(0, ref_ok, hyp_ok)

    matcher = SequenceMatcher(a=ref, b=hyp, autojunk=False)
    for block in matcher.get_matching_blocks():
        for k in range(block.size):
            ref_ok[block.a + k] = True
            hyp_ok[block.b + k] = True

    score = round(100 * sum(ref_ok) / len(ref))
    return ScoreResult(score, ref_ok, hyp_ok)
