import time

from Request import Request
from nltk.stem.snowball import FrenchStemmer

stemmer = FrenchStemmer()

SEUIL_MIN = 3
SEUIL_MAX = 4
SEUIL_PROXIMITE = 25


def td4() -> None:
    """
    keyword search with stemming and spell correction against the inverted index.
    """
    print(
        f"  seuilMin={SEUIL_MIN}  seuilMax={SEUIL_MAX}  seuilProximite={SEUIL_PROXIMITE}%"
    )
    print("-" * 55)
    request_content = input("Saisissez votre requête : ")
    debut = time.time()

    stemmer = FrenchStemmer()
    snowball_stem_function = stemmer.stem

    request = Request(request_content, SEUIL_MIN, SEUIL_MAX, SEUIL_PROXIMITE)
    request.search_words(snowball_stem_function)

    fin = time.time()
    print(f"L'opération a pris {fin - debut:.4f} secondes.")


if __name__ == "__main__":
    td4()
