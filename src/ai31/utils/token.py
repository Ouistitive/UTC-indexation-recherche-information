import re
import math
from nltk.stem.snowball import FrenchStemmer

# Initialize the French stemmer
stemmer = FrenchStemmer()


def tokenize(word, stem_function=None) -> str:
    """
    Lower + stem a word using the Snowball algorithm for French
    and remove punctuation.
    """
    # 1. Lowercase
    word = word.lower()

    # 2. Remove punctuation using regex (keeps only alphanumeric characters)
    # This strips punctuation like ?, . ! ; : from the word
    word = re.sub(r"[^\w\s]", "", word)

    # 3. Stem the word (only if it's not empty after stripping punctuation)
    if stem_function is None:
        return word
    return stem_function(word)


def segmente(article_content, stem_function=None) -> list:
    """
    Call tokenize for every word in an article
    """
    tokenized_article_content = []
    for word in re.split(" |/|'", article_content):
        tokenized_word = tokenize(word, stem_function)
        # tokenized_word = word
        if tokenized_word:  # Only add if it's not an empty string
            tokenized_article_content.append(tokenized_word)
    return tokenized_article_content


def calculate_tf(token, tokenized_doc: list) -> int:
    """
    Calculate the term frequency (tf) of a token in a tokenized document
    """
    return tokenized_doc.count(token)


def calculate_idf(N: int, df: int) -> float:
    """
    idf_i = log10(N / df_i)
    N  : total number documents in corpus
    df : number of documents containing the term
    """
    return math.log10(N / df)


def calculate_tf_idf(tf: int, N: int, df: int) -> tuple:
    """
    Return a tuple (tf, idf, tf_idf)
    tf_idf = tf * idf
    """
    idf = calculate_idf(N, df)
    return tf, idf, tf * idf
