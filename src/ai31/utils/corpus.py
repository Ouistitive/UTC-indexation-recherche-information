from utils.string import get_article_content
from utils.token import calculate_tf, segmente


def build_tokenized_articles(articles: list) -> list:
    """
    Returns a list of tuples (numero_article, tokens).
    Articles already stemmed, so just split.
    :param articles: List of articles to tokenize
    """
    tokenized_articles = []
    for article in articles:
        numero = article.numero_article
        tokenized = get_article_content(article).split()
        tokenized_articles.append((numero, tokenized))
    return tokenized_articles


def build_inverted_index(articles: list, stem_function=None) -> dict:
    """
    Build an inverted index from a list of articles.
    Returns {term: {(doc_id, field): tf}} for fields: titre, texte, rubrique, date.
    """
    FIELDS = {
        "titre": lambda a: a.titre.split(),
        "texte": lambda a: a.texte.split(),
        "rubrique": lambda a: segmente(a.rubrique, stem_function),
        "date": lambda a: [a.date],
        "auteur": lambda a: segmente(a.auteur),
        "bulletin": lambda a: [a.numero_bulletin],
    }
    # index = {
    #     "innov": {(67068, "titre"): 2, (67068, "texte"): 5, (67071, "texte"): 3, ...},
    #     "robot": {(67383, "titre"): 1, (67383, "texte"): 4, ...},
    #     ...
    # }
    index = {}
    for article in articles:
        doc_id = article.numero_article
        for field_name, get_tokens in FIELDS.items():
            tokens = get_tokens(
                article
            )  # token list for this field (e.g. ["innov", "robot", ...])
            for term in set(
                tokens
            ):  # set() to avoid recomputing tf for a term already seen
                tf = calculate_tf(
                    term, tokens
                )  # number of occurrences of the term in this field
                if term not in index:
                    index[term] = {}  # first occurrence of the term: create its entry
                index[term][
                    (doc_id, field_name)
                ] = tf  # e.g. index["innov"][(67068, "titre")] = 3
    return index


def build_df_corpus(tokenized_articles: list) -> dict:
    """
    Returns {token: number of documents containing this token}
    :param tokenized_articles: tokenized articles to count
    """
    df_corpus = {}
    for _, tokenized in tokenized_articles:  # tokenized -> list of tokens in an article
        for token in set(tokenized):  # set(tokenized) -> unique tokens in the article
            if token in df_corpus:
                df_corpus[token] += 1
            else:
                df_corpus[token] = 1
    return df_corpus
