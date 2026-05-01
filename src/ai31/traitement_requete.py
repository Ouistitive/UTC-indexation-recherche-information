from utils.query import *


def analyze_request(requete: str, inverted_index: dict) -> dict:
    texte = requete

    rubrique = extract_rubrique(texte)
    has_image = extract_image(texte)
    date_min, date_max = extract_dates(texte)
    operateurs = extract_operateurs(texte)

    texte = remove_rubrique(texte)
    texte = remove_image(texte)
    texte = remove_dates(texte)
    texte = remove_exclusions(texte)

    mots_cles = extract_mots_cles(texte, inverted_index)

    return {
        "mots_cles": mots_cles,
        "rubrique": rubrique,
        "date_min": date_min,
        "date_max": date_max,
        "operateurs": operateurs,
        "has_image": has_image,
    }
