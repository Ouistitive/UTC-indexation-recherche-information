import time

from TokenEvaluator import TokenEvaluator
from utils.writer import substitute, write_token_evaluator
from utils.reader import read_articles_from_xml


def td2() -> None:
    """
    Compute TF-IDF scores, build anti-dictionary, and generate the filtered XML corpus.
    """
    debut = time.time()
    from nltk.stem.snowball import FrenchStemmer

    stemmer = FrenchStemmer()
    stem_function = stemmer.stem
    articles = read_articles_from_xml(stem_function)
    anti_dictionary_threshold = 1.8142  # 3e quartile
    token_evaluator = TokenEvaluator(articles, anti_dictionary_threshold)

    write_token_evaluator(token_evaluator.dictionary, "td2-token_evaluator.tsv")
    write_token_evaluator(token_evaluator.anti_dictionary, "td2-anti_dictionary.tsv")
    substitute(stem_function)

    fin = time.time()
    print(f"L'opération a pris {fin - debut:.4f} secondes.")


if __name__ == "__main__":
    td2()
