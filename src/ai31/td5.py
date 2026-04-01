import time

from traitement_requete import analyser_requete
from utils.reader import read_inverted_index

REQUETES_TEST = [
    "Afficher la liste des articles qui parlent des systèmes embarqués dans la rubrique Horizons Enseignement.",
    "Je voudrais les articles qui parlent d'airbus ou du projet Taxibot.",
    "Quels sont les articles parus entre le 3 mars 2013 et le 4 mai 2013 évoquant les Etats-Unis ?",
    "Afficher les articles de la rubrique en direct des laboratoires.",
    "Je veux les articles de la rubrique Focus parlant d'innovation.",
    "Je cherche les recherches sur l'aéronotique.",
    "Quels sont les articles parlant de la Russie ou du Japon ?",
    "Je voudrais les articles de 2011 sur l'enseignement.",
    "Je veux les articles de 2014 et de la rubrique Focus et parlant de la santé.",
    "J'aimerais la liste des articles écrits après janvier 2014 et qui parlent d'informatique ou de télécommunications.",
    "Je voudrais les articles avec des images dont le titre contient le mot croissence.",
    "Articles écrits en Décembre 2012 qui parlent de l'environement ?",
    "Liste des articles qui parlent soit du CNRS, soit des grandes écoles, mais pas de Centrale Paris.",
    "J'aimerais un article qui parle de biologie et qui date d'après le 2 juillet 2012 ?",
    "Quels sont les articles sur la réalité virtelle ?",
    "je voudrais les articles publiés au mois de novembre 2011 portant sur de la recherche.",
    "je voudrais les articles liés à la recherche scientifique publiés en Février 2010.",
    "Chercher les articles dans le domaine industriel et datés à partir de 2012.",
    "Je souhaites avoir tout les articles donc la rubrique est focus ou Actualités Innovations et qui contiennent les mots chercheurs et paris.",
    "Lister tous les articles dont la rubrique est Focus et qui ont des images.",
    'Articles dont la rubrique est "Horizon Enseignement" mais qui ne parlent pas d\'ingénieurs.',
    "Je voudrais tout les articles écrits entre 2012 et 2013 mais pas au mois de juin.",
    "je veux voir les articles de la rubrique Focus et publiés entre 30/08/2011 et 29/09/2011.",
    "Je cherche les articles sur le Changement climatique publiés après 29/09/2011.",
    "Quels sont les articles qui parlent des robots et des chirurgiens ?",
    "Je veux les articles qui parlent des systèmes embarqués et non pas la robotique.",
    "Nous souhaitons obtenir les articles du mois de Juin 2013 et parlant du cervau.",
    "Je veux les articles sans image.",
    "Retournez les articles dont le titre contient le mot nucléaire.",
    "Quels sont les articles contenant les mots voitures et electrque ?",
]


def _afficher_resultat(result: dict) -> None:
    print(f"  mots_cles      : {result['mots_cles']}")
    print(f"  rubrique       : {result['rubrique']}")
    print(f"  date_min       : {result['date_min']}")
    print(f"  date_max       : {result['date_max']}")
    print(f"  operateurs     : {result['operateurs']}")
    print(f"  has_image      : {result['has_image']}")
    print(f"  titre_contient : {result['titre_contient']}")
    print(f"  mots_exclus    : {result['mots_exclus']}")


def _mode_test(inverted_index: dict) -> None:
    print("=" * 70)
    print("TESTS AUTOMATIQUES")
    print("=" * 70)
    for i, requete in enumerate(REQUETES_TEST, 1):
        print(f"\n[{i:02d}] {requete}")
        _afficher_resultat(analyser_requete(requete, inverted_index))


def _mode_interactif(inverted_index: dict) -> None:
    print("\n" + "=" * 70)
    print("MODE INTERACTIF  (Ctrl+C pour quitter)")
    print("=" * 70)
    while True:
        try:
            requete = input("\nRequête : ").strip()
            if not requete:
                continue
            debut = time.time()
            result = analyser_requete(requete, inverted_index)
            print(f"\nRésultat ({time.time() - debut:.4f}s) :")
            _afficher_resultat(result)
        except KeyboardInterrupt:
            print("\nAu revoir.")
            break


def td5() -> None:
    print("Chargement de l'index inversé...")
    inverted_index = read_inverted_index()
    print(f"Index chargé ({len(inverted_index)} termes).\n")

    _mode_test(inverted_index)
    _mode_interactif(inverted_index)


if __name__ == "__main__":
    td5()
