import re
import io
import contextlib
from typing import Optional

from nltk.stem.snowball import FrenchStemmer
from utils.spellcheck import correct_lemme
from utils.vocabulaire import REQUEST_EMPTY_WORDS, RUBRIQUES

_stemmer = FrenchStemmer()
SEUIL_MIN = 3
SEUIL_MAX = 4
SEUIL_PROXIMITE = 25

MONTHS = (
    r"(?:janvier|f[eé]vrier|mars|avril|mai|juin|juillet|ao[uû]t"
    r"|septembre|octobre|novembre|d[eé]cembre)"
)
YEARS = r"(?:19|20)\d{2}"
FR_DATE = rf"\d{{1,2}}\s+{MONTHS}\s+{YEARS}"
DATE_SLASH = rf"\d{{1,2}}/\d{{1,2}}/(?:19|20)\d{{2}}"

DATE_PATTERNS: list[tuple[str, str]] = [
    (rf"entre\s+le\s+({FR_DATE})\s+et\s+le\s+({FR_DATE})", "range"),
    (rf"entre\s+({DATE_SLASH})\s+et\s+({DATE_SLASH})", "range"),
    (rf"entre\s+({YEARS})\s+et\s+({YEARS})", "range"),
    (rf"(?:d[''']après\s+le|après\s+le)\s+({FR_DATE})", "after"),
    (rf"après\s+({DATE_SLASH})", "after"),
    (rf"après\s+({FR_DATE})", "after"),
    (rf"[àa]\s+partir\s+de\s+({YEARS})", "after"),
    (rf"après\s+({MONTHS}\s+{YEARS})", "after"),
    (rf"au\s+mois\s+de\s+({MONTHS}\s+{YEARS})", "exact"),
    (rf"du\s+({FR_DATE})", "exact"),
    (rf"en\s+({MONTHS}\s+{YEARS})", "exact"),
    (rf"de\s+l[''']ann[eé]e\s+({YEARS})", "exact"),
    (rf"\ben\s+({YEARS})\b", "exact"),
    (rf"\bde\s+({YEARS})\b", "exact"),
    (rf"\b({MONTHS}\s+{YEARS})\b", "exact"),
    (rf"\b({YEARS})\b", "exact"),
]

PATTERN_NO_IMAGE = r"\bsans\s+images?\b"
PATTERN_WITH_IMAGE = (
    r"\b(?:avec\s+des?\s+images?|contenant\s+une?\s+images?"
    r"|qui\s+ont\s+des?\s+images?|possédant\s+(?:une?\s+)?images?"
    r"|ayant\s+des?\s+images?|une?\s+image)\b"
)

_PATTERN_NOT = (
    r"(?:mais|non)\s+pas\s+"
    r"(?:(?:au\s+mois\s+de|de|du|la|le|les|d['''])\s+)?(.+?)(?=[,\.?!]|$)"
)


def find_date(text: str) -> tuple[Optional[re.Match], str]:
    """
    Search date pattern in a text
    :param text: the text to search in
    """
    for pattern, kind in DATE_PATTERNS:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            return m, kind
    return None, ""


def find_rubrique(text: str) -> tuple[Optional[re.Match], Optional[str]]:
    """
    Search for known rubrique in a text
    :param text: the text to search in
    """
    for rubrique in sorted(RUBRIQUES, key=len, reverse=True):
        m = re.search(re.escape(rubrique), text, re.IGNORECASE)
        if m:
            return m, rubrique
    return None, None


def find_image(text: str) -> tuple[Optional[re.Match], Optional[bool]]:
    """
    Search image pattern in a text
    :param text: the text to search in
    """
    m = re.search(PATTERN_NO_IMAGE, text, re.IGNORECASE)
    if m:
        return m, False
    m = re.search(PATTERN_WITH_IMAGE, text, re.IGNORECASE)
    if m:
        return m, True
    return None, None


def find_not(texte: str) -> Optional[re.Match]:
    """
    Search not pattern in a text
    :param text: the text to search in
    """
    return re.search(_PATTERN_NOT, texte, re.IGNORECASE)

def extract_dates(text: str) -> tuple[Optional[str], Optional[str]]:
    """
    Extract dates pattern in a text
    :param text: the text to search in
    Returns (minimum date, maximum date)
    """
    m, kind = find_date(text)

    if m is None:
        return None, None
    if kind == "range":
        return m.group(1).strip(), m.group(2).strip()
    if kind == "after":
        return m.group(1).strip(), None
    
    v = m.group(1).strip()
    return v, v


def extract_rubrique(text: str) -> Optional[str]:
    """
    Extract known rubrique in a text
    :param text: the text to search in
    Returns rubrique founed
    """
    _, rubrique = find_rubrique(text)
    return rubrique


def extract_image(text: str) -> Optional[bool]:
    """
    Extract image pattern in a text
    :param text: the text to search in
    Returns if image pattern is found
    """
    _, value = find_image(text)
    return value


def extract_operateurs(text: str) -> list[str]:
    """
    Extract operators pattern in a text
    :param text: the text to search in
    Returns a list of operators found
    """
    operateurs = []

    if find_not(text):
        operateurs.append("NOT")
    if re.search(r"\bou\b|\bsoit\b", text, re.IGNORECASE):
        operateurs.append("OR")
    if re.search(r"\bet\b", text, re.IGNORECASE):
        operateurs.append("AND")
    
    return operateurs


def extract_mots_cles(text: str, inverted_index: dict) -> list[str]:
    """
    Extract keywords pattern in a text
    :param text: the text to search in
    :param inverted_index: dictionary of words in documents
    Returns a list of keywords
    """
    lexicon = set(inverted_index.keys())
    text = re.sub(r"[?!;:,«»\"\(\)]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    mots_cles: list[str] = []
    vus: set[str] = set()

    for mot in re.split(r"[\s/''-]+", text):
        mot = mot.strip(".,?!;:'\"«»()-")
        mot_lower = mot.lower()

        if not mot or mot_lower in REQUEST_EMPTY_WORDS or len(mot) < 2 or mot.isdigit():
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

def remove_match(text: str, m: Optional[re.Match]) -> str:
    """
    Remove a regex pattern in a text
    :param text: the text to search in
    :param m: regex pattern to remove
    Returns str without the regex pattern
    """
    if m is None:
        return text
    return (text[: m.start()] + " " + text[m.end() :]).strip()


def remove_dates(text: str) -> str:
    """
    Remove dates pattern in a text
    :param text: the text to search in
    Returns str without dates pattern
    """
    m, _ = find_date(text)
    return remove_match(text, m)


def remove_rubrique(text: str) -> str:
    """
    Remove rubrique in a text
    :param text: the text to search in
    Returns str without rubrique
    """
    m, _ = find_rubrique(text)
    return remove_match(text, m)


def remove_image(text: str) -> str:
    """
    Remove image pattern in a text
    :param text: the text to search in
    Returns str without image pattern
    """
    m, _ = find_image(text)
    return remove_match(text, m)


def remove_exclusions(text: str) -> str:
    """
    Remove unsignificant words in a text
    :param text: the text to search in
    Returns str without unsignificant words
    """
    return remove_match(text, find_not(text))
