import xml.etree.ElementTree as ET

from pathlib import Path
from Image import Image
from utils.token import segmente

ROOT = Path(__file__).parents[3] / "data"


def read_article(path: str) -> str:
    """
    Read and return the full content of a article file
    :param path: the path to the article
    Returns str the content of the file
    """
    with open(ROOT / path, "r") as f:
        return f.read()


def iterate_articles():
    """
    Yield each .htm article file
    """
    for file in sorted((ROOT / "BULLETINS").glob("*.htm"), key=lambda f: int(f.stem)):
        yield file


def read_articles_from_xml(stem_function=None) -> list:
    """
    Read the XML file to build all the article objects and returns it
    :param stem_function: stemming function to stem articles when reading
    Returns a list of articles
    """
    from Article import Article

    path = ROOT / "td1-bulletins.xml"
    tree = ET.parse(path)
    root = tree.getroot()
    articles = []
    for document in root.findall("document"):
        num_article = document.find("article").text
        bulletin = document.find("bulletin").text
        date = document.find("date").text
        rubrique = document.find("rubrique").text
        titre = " ".join(segmente(document.find("title").text, stem_function))
        auteur = document.find("auteur").text
        texte = " ".join(segmente(document.find("texte").text, stem_function))
        contact = ""
        images = []
        if document.find("contact") != None:
            contact = document.find("contact").text
        if document.find("images") != None:
            images_node = document.find("images")
            for image in images_node.findall("image"):
                url_image = image.find("urlImage").text
                legende_image = image.find("legendeImage").text
                images.append(Image(url_image, legende_image))

        article = Article()
        article.from_xml(
            num_article, bulletin, date, rubrique, titre, auteur, texte, contact
        )
        articles.append(article)
    return articles


def read_inverted_index() -> dict:
    """
    Read the inverted index file
    """
    path = ROOT / "td3-inverted_index.tsv"
    dictionary = {}
    with open(path, "r") as f:
        file_content = f.read()
        file_content_splitted = file_content.split("\n")
        file_content_splitted = file_content_splitted
        for line in file_content_splitted:
            words = line.split("\t")
            if not words[0] in dictionary and len(words) > 2:
                dictionary[words[0]] = words[1]

    return dictionary
