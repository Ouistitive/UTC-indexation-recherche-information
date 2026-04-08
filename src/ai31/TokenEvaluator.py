from utils.corpus import build_df_corpus, build_tokenized_articles
from utils.token import calculate_tf, calculate_tf_idf


class TokenEvaluator:
    """
    dictionary : {(numero_article, token): (tf, idf, tf_idf)}
    """

    def __init__(self, articles: list, threshold: float):
        """
        Initiate TokenEvaluator to build an anti dictionary
        :param articles: all articles objects
        :param threshold: threshold to consider a word as meaningless
        """
        self.threshold = threshold
        n = len(articles)
        tokenized_articles = build_tokenized_articles(articles)
        # tokenized_articles = [(article1, [token1, token2, ...]), (article2, [token1,...])...]
        df_corpus = build_df_corpus(tokenized_articles)
        # df_corpus = {token1: number of documents containing this token, token2: ...}
        self.__set_dictionary(tokenized_articles, n, df_corpus)
        self.__filter_dictionary()

    def __set_dictionary(
        self, tokenized_articles: list, n: int, df_corpus: dict
    ) -> None:
        """
        Calculate (tf, idf, tf_idf) for every token of the document
        :param tokenized_articles: article objects with tokenized text content
        :param n: the number of articles
        :param df_corpus: dictionary with a token and its number of occurrence
        """
        self.dictionary = {}
        for numero, tokenized in tokenized_articles:
            for token in set(tokenized):
                tf = calculate_tf(token, tokenized)
                self.dictionary[(numero, token)] = calculate_tf_idf(
                    tf, n, df_corpus[token]
                )

    def __filter_dictionary(self) -> None:
        """
        Set an anti_dictionary based on the threshold and the tf_idf
        """
        self.anti_dictionary = {}
        for num, token in self.dictionary:
            if self.dictionary[(num, token)][2] <= self.threshold:
                self.anti_dictionary[(num, token)] = self.dictionary[(num, token)]

    def __str__(self) -> str:
        """
        Returns the token, TF, IDF, TF-IDF values
        """
        result = f"{'Article':<10}\t{'Mot':<21}\tTF\t{'IDF':<7}\tTF-IDF\n"
        for (numero, word), (tf, idf, tf_idf) in self.dictionary.items():
            result += f"{numero:<10}\t{word:<21}\t{tf}\t{idf:.4f}\t{tf_idf:.4f}\n"
        return result
