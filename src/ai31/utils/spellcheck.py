from typing import Optional


def proximity_score_utc(m1: str, m2: str, seuil_min: int, seuil_max: int) -> float:
    """
    Proximity score between two word its based on our what we saw in class
    :param m1: first word
    :param m2: second word
    :param seuil_min: minimum threshold of the proximity score
    :param seuil_max: maximum threshold of the proximity score
    Returns the proximity score
    """
    if len(m1) < seuil_min or len(m2) < seuil_min:
        return 0.0
    if abs(len(m1) - len(m2)) > seuil_max:
        return 0.0
    i = 0
    while i < min(len(m1), len(m2)) and m1[i] == m2[i]:
        i += 1
    return i * 100 / max(len(m1), len(m2))


def prefix_search(
    lemme: str,
    lexicon: set,
    seuil_min: int,
    seuil_max: int,
    seuil_proximite: float,
) -> list:
    """
    Return all lemme and their score
    :param lemme: word to correct
    :param lexicon: Set of all words
    :param seuil_min: minimum distance threshold
    :param seuil_max: maximum distance threshold
    :param seuil_proximite: proximity threshold
    """
    candidates = []
    for lex_lemme in lexicon:
        score = proximity_score_utc(lemme, lex_lemme, seuil_min, seuil_max)
        if score >= seuil_proximite:
            candidates.append(lex_lemme)
    return candidates


def levenshtein(word1: str, word2: str) -> int:
    """
    Levenshtein distance between two words, with the following costs, accoding to class implementation
    :param word1: first word
    :param word2: second word
    Returns the cost of the Levenshtein distance
    """
    m = len(word1)
    n = len(word2)

    # Init (m+1) x (n+1) matrix
    dist = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):
        dist[i][0] = i
    for j in range(n + 1):
        dist[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if word1[i - 1] == word2[j - 1]:
                dist[i][j] = min(
                    dist[i - 1][j] + 1,  # delete
                    dist[i][j - 1] + 1,  # insert
                    dist[i - 1][j - 1],  # subsitution ( 0 cost)
                )
            else:  # different char
                dist[i][j] = min(
                    dist[i - 1][j] + 1,  # delete
                    dist[i][j - 1] + 1,  # insert
                    dist[i - 1][j - 1] + 1,  # subsitution (cost 1)
                )

    return dist[m][n]


def correct_lemme(
    lemme: str,
    lexicon: set,
    seuil_min: int,
    seuil_max: int,
    seuil_proximite: float,
) -> Optional[str]:
    """
    With a word lemmed, find all the words near to this with threshold
    :param lemme: word to correct
    :param lexicon: Set of all words
    :param seuil_min: minimum distance threshold
    :param seuil_max: maximum distance threshold
    :param seuil_proximite: proximity threshold
    Returns all words candidates
    """
    candidates = prefix_search(lemme, lexicon, seuil_min, seuil_max, seuil_proximite)
    print(candidates)

    match len(candidates):
        case 0:
            print(f"Aucun candidat trouvé pour {lemme}")
            return None
        case 1:
            print(f"Candidat unique : {candidates[0]}")
            return candidates[0]
        case _:
            best = candidates[0]
            best_dist = levenshtein(lemme, candidates[0])
            for candidate in candidates[1:]:
                dist = levenshtein(lemme, candidate)
                if dist < best_dist:
                    best = candidate
                    best_dist = dist
            print(
                f"{len(candidates)} candidats. Meilleur : {best} (Levenshtein={best_dist})"
            )
            return best
