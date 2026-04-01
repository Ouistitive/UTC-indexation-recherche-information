from utils.query import (
    extraire_dates,
    extraire_image,
    extraire_mots_cles,
    extraire_mots_exclus,
    extraire_operateurs,
    extraire_rubrique,
    extraire_titre_contient,
    supprimer_dates,
    supprimer_exclusions,
    supprimer_image,
    supprimer_rubrique,
    supprimer_titre_contient,
)
from utils.reader import read_inverted_index


def analyser_requete(requete: str, inverted_index: dict = None) -> dict:
    if inverted_index is None:
        inverted_index = read_inverted_index()

    texte = requete

    # Étape 1 : extraction des métadonnées (lecture seule sur texte original)
    rubrique = extraire_rubrique(texte)
    has_image = extraire_image(texte)
    titre_contient = extraire_titre_contient(texte)
    date_min, date_max = extraire_dates(texte)

    # Étape 2 : opérateurs & exclusions (lecture seule)
    operateurs = extraire_operateurs(texte)
    mots_exclus = extraire_mots_exclus(texte)

    # Nettoyage du texte pour isoler les mots-clés
    texte = supprimer_rubrique(texte)
    texte = supprimer_image(texte)
    texte = supprimer_titre_contient(texte)
    texte = supprimer_dates(texte)
    texte = supprimer_exclusions(texte)

    # Étape 3 : mots-clés sur le texte nettoyé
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
