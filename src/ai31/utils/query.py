"""
Extraction des composantes d'une requête en langage naturel.

Chaque domaine expose :
- _trouver_*()  : localise le match (privé, partagé entre extraire et supprimer)
- extraire_*()  : retourne uniquement la valeur extraite
- supprimer_*() : retourne uniquement le texte nettoyé
"""

import re
import io
import contextlib
from typing import Optional

from nltk.stem.snowball import FrenchStemmer
from utils.spellcheck import correct_lemme
from utils.vocabulaire import MOTS_VIDES_REQUETE, RUBRIQUES_CONNUES

_stemmer = FrenchStemmer()
SEUIL_MIN = 3
SEUIL_MAX = 4
SEUIL_PROXIMITE = 25

_MOIS = (
    r"(?:janvier|f[eé]vrier|mars|avril|mai|juin|juillet|ao[uû]t"
    r"|septembre|octobre|novembre|d[eé]cembre)"
)
_ANNEE = r"(?:19|20)\d{2}"
_DATE_FR = rf"\d{{1,2}}\s+{_MOIS}\s+{_ANNEE}"
_DATE_SLASH = rf"\d{{1,2}}/\d{{1,2}}/(?:19|20)\d{{2}}"

_DATE_PATTERNS: list[tuple[str, str]] = [
    (rf"entre\s+le\s+({_DATE_FR})\s+et\s+le\s+({_DATE_FR})", "range"),
    (rf"entre\s+({_DATE_SLASH})\s+et\s+({_DATE_SLASH})", "range"),
    (rf"entre\s+({_ANNEE})\s+et\s+({_ANNEE})", "range"),
    (rf"(?:d[''']après\s+le|après\s+le)\s+({_DATE_FR})", "after"),
    (rf"après\s+({_DATE_SLASH})", "after"),
    (rf"après\s+({_DATE_FR})", "after"),
    (rf"[àa]\s+partir\s+de\s+({_ANNEE})", "after"),
    (rf"après\s+({_MOIS}\s+{_ANNEE})", "after"),
    (rf"au\s+mois\s+de\s+({_MOIS}\s+{_ANNEE})", "exact"),
    (rf"du\s+({_DATE_FR})", "exact"),
    (rf"en\s+({_MOIS}\s+{_ANNEE})", "exact"),
    (rf"de\s+l[''']ann[eé]e\s+({_ANNEE})", "exact"),
    (rf"\ben\s+({_ANNEE})\b", "exact"),
    (rf"\bde\s+({_ANNEE})\b", "exact"),
    (rf"\b({_MOIS}\s+{_ANNEE})\b", "exact"),
    (rf"\b({_ANNEE})\b", "exact"),
]

_PATTERN_SANS_IMAGE = r"\bsans\s+images?\b"
_PATTERN_AVEC_IMAGE = (
    r"\b(?:avec\s+des?\s+images?|contenant\s+une?\s+images?"
    r"|qui\s+ont\s+des?\s+images?|possédant\s+(?:une?\s+)?images?"
    r"|ayant\s+des?\s+images?|une?\s+image)\b"
)

_PATTERNS_TITRE = [
    rf"dont\s+le\s+titre\s+contient\s+les?\s+(?:mots?|termes?)\s+[«\"]?([\w\s]+?)[»\"]?"
    rf"(?:\s+et\s+le\s+(?:mot|terme)\s+[«\"]?([\w\s]+?)[»\"]?)?(?=[,\.?!\s]|$)",
    r"dont\s+le\s+titre\s+(?:évoque|mentionne|contient)\s+[«\"]?([\w\s]+?)[»\"]?(?=[,\.?!\s]|$)",
    r"contenant\s+le\s+mot\s+[«\"]?([\w]+)[»\"]?",
]

_PATTERN_NOT = (
    r"(?:mais|non)\s+pas\s+"
    r"(?:(?:au\s+mois\s+de|de|du|la|le|les|d['''])\s+)?(.+?)(?=[,\.?!]|$)"
)


def _trouver_date(texte: str) -> tuple[Optional[re.Match], str]:
    for pattern, kind in _DATE_PATTERNS:
        m = re.search(pattern, texte, re.IGNORECASE)
        if m:
            return m, kind
    return None, ""


def _trouver_rubrique(texte: str) -> tuple[Optional[re.Match], Optional[str]]:
    for rubrique in sorted(RUBRIQUES_CONNUES, key=len, reverse=True):
        m = re.search(re.escape(rubrique), texte, re.IGNORECASE)
        if m:
            return m, rubrique
    return None, None


def _trouver_image(texte: str) -> tuple[Optional[re.Match], Optional[bool]]:
    m = re.search(_PATTERN_SANS_IMAGE, texte, re.IGNORECASE)
    if m:
        return m, False
    m = re.search(_PATTERN_AVEC_IMAGE, texte, re.IGNORECASE)
    if m:
        return m, True
    return None, None


def _trouver_titre(texte: str) -> Optional[re.Match]:
    for pattern in _PATTERNS_TITRE:
        m = re.search(pattern, texte, re.IGNORECASE)
        if m:
            return m
    return None


def _trouver_not(texte: str) -> Optional[re.Match]:
    return re.search(_PATTERN_NOT, texte, re.IGNORECASE)

def extraire_dates(texte: str) -> tuple[Optional[str], Optional[str]]:
    m, kind = _trouver_date(texte)
    if m is None:
        return None, None
    if kind == "range":
        return m.group(1).strip(), m.group(2).strip()
    if kind == "after":
        return m.group(1).strip(), None
    v = m.group(1).strip()
    return v, v


def extraire_rubrique(texte: str) -> Optional[str]:
    _, rubrique = _trouver_rubrique(texte)
    return rubrique


def extraire_image(texte: str) -> Optional[bool]:
    _, value = _trouver_image(texte)
    return value


def extraire_titre_contient(texte: str) -> list[str]:
    m = _trouver_titre(texte)
    if m is None:
        return []
    return [
        w
        for grp in m.groups()
        if grp
        for w in grp.strip().split()
        if w.lower() not in MOTS_VIDES_REQUETE and len(w) > 1
    ]


def extraire_operateurs(texte: str) -> list[str]:
    operateurs = []
    if _trouver_not(texte):
        operateurs.append("NOT")
    if re.search(r"\bou\b|\bsoit\b", texte, re.IGNORECASE):
        operateurs.append("OR")
    if re.search(r"\bet\b", texte, re.IGNORECASE):
        operateurs.append("AND")
    return operateurs or ["AND"]


def extraire_mots_exclus(texte: str) -> list[str]:
    m = _trouver_not(texte)
    if m is None:
        return []
    return [
        w.strip(".,?!'\"«»")
        for w in m.group(1).strip().split()
        if w.lower() not in MOTS_VIDES_REQUETE and len(w) > 1
    ]


def extraire_mots_cles(texte: str, inverted_index: dict) -> list[str]:
    lexicon = set(inverted_index.keys())
    texte = re.sub(r"[?!;:,«»\"\(\)]", " ", texte)
    texte = re.sub(r"\s+", " ", texte).strip()

    mots_cles: list[str] = []
    vus: set[str] = set()

    for mot in re.split(r"[\s/''-]+", texte):
        mot = mot.strip(".,?!;:'\"«»()-")
        mot_lower = mot.lower()

        if not mot or mot_lower in MOTS_VIDES_REQUETE or len(mot) < 2 or mot.isdigit():
            continue

        lemme = _stemmer.stem(mot_lower)
        if not lemme or len(lemme) < 2 or lemme in vus:
            continue

        vus.add(lemme)

        if lemme in lexicon:
            mots_cles.append(mot_lower)
        else:
            with contextlib.redirect_stdout(io.StringIO()):
                corrected = correct_lemme(
                    lemme, lexicon, SEUIL_MIN, SEUIL_MAX, SEUIL_PROXIMITE
                )
            if corrected:
                mots_cles.append(mot_lower)

    return mots_cles

def _supprimer_match(texte: str, m: Optional[re.Match]) -> str:
    if m is None:
        return texte
    return (texte[: m.start()] + " " + texte[m.end() :]).strip()


def supprimer_dates(texte: str) -> str:
    m, _ = _trouver_date(texte)
    return _supprimer_match(texte, m)


def supprimer_rubrique(texte: str) -> str:
    m, _ = _trouver_rubrique(texte)
    return _supprimer_match(texte, m)


def supprimer_image(texte: str) -> str:
    m, _ = _trouver_image(texte)
    return _supprimer_match(texte, m)


def supprimer_titre_contient(texte: str) -> str:
    return _supprimer_match(texte, _trouver_titre(texte))


def supprimer_exclusions(texte: str) -> str:
    return _supprimer_match(texte, _trouver_not(texte))
