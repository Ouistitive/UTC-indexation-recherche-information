from utils.spellcheck import correct_lemme
from utils.reader import read_inverted_index


class Request:
    def search_words(self, stem_function):
        """
        Search if words in self.words_dictionary are in the dictionary
        :param stem_function: the stemming function
        """
        for mot in self.words_dictionary:
            lemme = stem_function(mot)

            print(f"\n{mot} → {lemme}")

            if lemme in self.inverted_index:
                self.words_dictionary[mot] = self.inverted_index[lemme]
                print(f"{lemme} est bien dans le lexique")
            else:
                lemme_corrige = correct_lemme(
                    lemme,
                    sorted(self.inverted_index.keys()),
                    self.seuil_min,
                    self.seuil_max,
                    self.seuil_proximite,
                )
                if lemme_corrige:
                    self.words_dictionary[mot] = self.inverted_index[lemme_corrige]

    def __init__(self, request, seuil_min, seuil_max, seuil_proximite):
        """
        Initiate the request with threshold values
        """
        self.seuil_min = seuil_min
        self.seuil_max = seuil_max
        self.seuil_proximite = seuil_proximite

        self.inverted_index = read_inverted_index()
        self.stemmed_request = ""
        self.words_dictionary = {}

        for word in request.split():
            self.words_dictionary[word] = []
