from utils.string import get_article_content


def build_tokenized_articles(articles: list) -> list:
    """
    Returns a list of tuples (numero_article, tokens).
    Articles already stemmed, so just split.
    """
    tokenized_articles = []
    for article in articles:
        numero = article.numero_article
        tokenized = get_article_content(article).split()
        tokenized_articles.append((numero, tokenized))
    return tokenized_articles


def build_df_corpus(tokenized_articles: list) -> dict:
    """
    Returns {token: number of documents containing this token}
    """
    df_corpus = {}
    for _, tokenized in tokenized_articles:  # tokenized -> list of tokens in an article
        for token in set(tokenized):  # set(tokenized) -> unique tokens in the article
            if token in df_corpus:
                df_corpus[token] += 1
            else:
                df_corpus[token] = 1
    return df_corpus
