import time

from TokenEvaluator import TokenEvaluator
from utils.writer import (
    substitute,
    write_token_evaluator,
    words_stats,
    write_inverted_index,
)
from utils.reader import read_articles_from_xml
from utils.corpus import build_inverted_index


def td3() -> None:
    """
    Lemmatize the corpus and build the inverted index.
    """
    debut = time.time()
    from nltk.stem.snowball import FrenchStemmer

    stemmer = FrenchStemmer()
    snowball_stem_function = stemmer.stem

    import spacy

    nlp = spacy.load("fr_core_news_sm", disable=["parser", "ner"])
    # spacy_stem_function = lambda word: nlp(word)[0].lemma_ if word else word
    # nlp(word) est appelé une fois PAR MOT (soit 160 000 fois sur tout le corpus).
    # Or spaCy est conçu pour traiter des textes entiers, pas mot à mot. DONC SUPER LENT

    articles = read_articles_from_xml()
    articles_snowball = read_articles_from_xml(snowball_stem_function)
    # articles_spacy = read_articles_from_xml(spacy_stem_function)
    words_stats(articles, articles_snowball, "td3-Snowball")
    # words_stats(articles, articles_spacy, "td3-Spacy")

    index = build_inverted_index(articles_snowball, snowball_stem_function)
    write_inverted_index(index, "td3-inverted_index.tsv")

    fin = time.time()
    print(f"L'opération a pris {fin - debut:.4f} secondes.")


if __name__ == "__main__":
    td3()
