from utils.reader import *
from Article import Article


def corpus_to_xml() -> None:
    """
    Convert all articles to XML
    """
    articles_xml = []
    for path in iterate_articles():
        article = Article()
        article.from_htm(path)
        articles_xml.append(article.convert_to_xml())

    corpus = "<corpus>\n"
    corpus += "\n".join("\t" + doc.replace("\n", "\n\t") for doc in articles_xml)
    corpus += "\n</corpus>\n"

    output_path = ROOT / "td1-bulletins.xml"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(corpus)


def td1() -> None:
    """
    Print all articles and generate the XML file.
    """
    for path in iterate_articles():
        article = Article()
        article.from_htm(path)
        print(article)
    corpus_to_xml()


if __name__ == "__main__":
    td1()
