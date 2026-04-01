from utils.query import (
    extraire_dates,
    extraire_image,
    extraire_mots_cles,
    extraire_operateurs_exclusions,
    extraire_rubrique,
    extraire_titre_contient,
)
from utils.reader import read_inverted_index


def analyser_requete(requete: str, inverted_index: dict = None) -> dict:
    if inverted_index is None:
        inverted_index = read_inverted_index()

    texte = requete

    # Étape 1 : extraction des métadonnées
    texte, rubrique = extraire_rubrique(texte)
    texte, has_image = extraire_image(texte)
    texte, titre_contient = extraire_titre_contient(texte)
    texte, date_min, date_max = extraire_dates(texte)

    # Étape 2 : opérateurs logiques et exclusions
    texte, operateurs, mots_exclus = extraire_operateurs_exclusions(texte)

    # Étape 3 : mots-clés (tokenisation + correction orthographique TD4)
    mots_cles = extraire_mots_cles(texte, inverted_index)

    return {
        "mots_cles": mots_cles,
        "rubrique": rubrique,
        "date_min": date_min,
        "date_max": date_max,
        "operateurs": operateurs,
        "has_image": has_image,
        "titre_contient": titre_contient,
        "mots_exclus": mots_exclus,
    }
