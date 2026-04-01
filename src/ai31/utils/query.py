import re
import io
import contextlib
from typing import Optional

from nltk.stem.snowball import FrenchStemmer
from utils.spellcheck import correct_lemme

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

_DATE_PATTERNS = [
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

RUBRIQUES_CONNUES = [
    "Horizons Enseignement",
    "Horizon Enseignement",
    "En direct des laboratoires",
    "Actualités Innovations",
    "Actualité Innovation",
    "Focus",
    "A lire",
    "événement",
    "évènement",
]

MOTS_VIDES_REQUETE = {
    # verbes introducteurs
    "afficher",
    "affiche",
    "cherche",
    "chercher",
    "donner",
    "donne",
    "lister",
    "listez",
    "rechercher",
    "recherche",
    "retourner",
    "retournez",
    "trouver",
    "trouve",
    "obtenir",
    "veux",
    "voudrais",
    "aimerais",
    "souhaite",
    "souhaites",
    "souhaitons",
    # pronoms
    "je",
    "nous",
    "vous",
    "il",
    "ils",
    "elle",
    "elles",
    "ce",
    "cet",
    "cette",
    "ces",
    # articles
    "un",
    "une",
    "des",
    "le",
    "la",
    "les",
    "du",
    "de",
    "d",
    "l",
    # prépositions / conjonctions
    "au",
    "aux",
    "en",
    "dans",
    "sur",
    "pour",
    "par",
    "avec",
    "entre",
    "après",
    "avant",
    "que",
    "qui",
    "quoi",
    "dont",
    "où",
    "si",
    "car",
    "donc",
    # interrogatifs
    "quels",
    "quelles",
    "quel",
    "quelle",
    # noms génériques de requête
    "articles",
    "article",
    "bulletins",
    "bulletin",
    "rubriques",
    "rubrique",
    "liste",
    "listes",
    "tous",
    "tout",
    "toutes",
    "toute",
    # participes liés aux articles
    "parus",
    "paru",
    "parue",
    "publiés",
    "publiée",
    "publié",
    "écrits",
    "écrit",
    "écrite",
    "datés",
    "daté",
    "liés",
    "lié",
    # verbes relatifs
    "parlant",
    "parlent",
    "parle",
    "traitant",
    "traite",
    "évoquant",
    "évoque",
    "évoquent",
    "mentionnant",
    "mentionne",
    "contenant",
    "contient",
    "contiennent",
    "concernant",
    "concerne",
    "impliquant",
    "possédant",
    "possède",
    "portant",
    "porte",
    # titre / contenu
    "titre",
    "contenu",
    "mot",
    "mots",
    "terme",
    "termes",
    # opérateurs (ne doivent pas être des mots-clés)
    "ou",
    "et",
    "mais",
    "ni",
    "non",
    "pas",
    "aucun",
    "aucune",
    # auxiliaires et divers
    "avoir",
    "être",
    "est",
    "sont",
    "ont",
    "soit",
    "voir",
    "ne",
    "mois",
    "date",
    "dates",
    "domaine",
    "propos",
    "sujet",
    "fois",
    "résultats",
    "cités",
    "cité",
    "voici",
    "voilà",
    "même",
    "aussi",
    "plus",
    "moins",
    "focus",
    "horizon",
}


def extraire_dates(texte: str) -> tuple[str, Optional[str], Optional[str]]:
    for pattern, kind in _DATE_PATTERNS:
        m = re.search(pattern, texte, re.IGNORECASE)
        if m:
            if kind == "range":
                d_min, d_max = m.group(1).strip(), m.group(2).strip()
            elif kind == "after":
                d_min, d_max = m.group(1).strip(), None
            else:
                d_min = d_max = m.group(1).strip()
            texte = texte[: m.start()] + " " + texte[m.end() :]
            return texte.strip(), d_min, d_max
    return texte, None, None


def extraire_rubrique(texte: str) -> tuple[str, Optional[str]]:
    for rubrique in sorted(RUBRIQUES_CONNUES, key=len, reverse=True):
        m = re.search(re.escape(rubrique), texte, re.IGNORECASE)
        if m:
            texte = texte[: m.start()] + " " + texte[m.end() :]
            return texte.strip(), rubrique
    return texte, None


def extraire_image(texte: str) -> tuple[str, Optional[bool]]:
    m = re.search(r"\bsans\s+images?\b", texte, re.IGNORECASE)
    if m:
        return texte[: m.start()] + " " + texte[m.end() :], False

    m = re.search(
        r"\b(?:avec\s+des?\s+images?|contenant\s+une?\s+images?"
        r"|qui\s+ont\s+des?\s+images?|possédant\s+(?:une?\s+)?images?"
        r"|ayant\s+des?\s+images?|une?\s+image)\b",
        texte,
        re.IGNORECASE,
    )
    if m:
        return texte[: m.start()] + " " + texte[m.end() :], True

    return texte, None


def extraire_titre_contient(texte: str) -> tuple[str, list[str]]:
    patterns = [
        rf"dont\s+le\s+titre\s+contient\s+les?\s+(?:mots?|termes?)\s+[«\"]?([\w\s]+?)[»\"]?"
        rf"(?:\s+et\s+le\s+(?:mot|terme)\s+[«\"]?([\w\s]+?)[»\"]?)?(?=[,\.?!\s]|$)",
        r"dont\s+le\s+titre\s+(?:évoque|mentionne|contient)\s+[«\"]?([\w\s]+?)[»\"]?(?=[,\.?!\s]|$)",
        r"contenant\s+le\s+mot\s+[«\"]?([\w]+)[»\"]?",
    ]
    for pattern in patterns:
        m = re.search(pattern, texte, re.IGNORECASE)
        if m:
            mots = [
                w
                for grp in m.groups()
                if grp
                for w in grp.strip().split()
                if w.lower() not in MOTS_VIDES_REQUETE and len(w) > 1
            ]
            texte = texte[: m.start()] + " " + texte[m.end() :]
            return texte.strip(), mots
    return texte, []


def extraire_operateurs_exclusions(texte: str) -> tuple[str, list[str], list[str]]:
    operateurs: list[str] = []
    mots_exclus: list[str] = []

    m = re.search(
        r"(?:mais|non)\s+pas\s+(?:(?:au\s+mois\s+de|de|du|la|le|les|d['''])\s+)?(.+?)(?=[,\.?!]|$)",
        texte,
        re.IGNORECASE,
    )
    if m:
        mots_exclus = [
            w.strip(".,?!'\"«»")
            for w in m.group(1).strip().split()
            if w.lower() not in MOTS_VIDES_REQUETE and len(w) > 1
        ]
        texte = texte[: m.start()] + " " + texte[m.end() :]
        operateurs.append("NOT")

    if re.search(r"\bou\b|\bsoit\b", texte, re.IGNORECASE):
        operateurs.append("OR")
    if re.search(r"\bet\b", texte, re.IGNORECASE):
        operateurs.append("AND")
    if not operateurs:
        operateurs.append("AND")

    return texte.strip(), operateurs, mots_exclus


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
