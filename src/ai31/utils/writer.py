import re

from utils.reader import ROOT, read_article, read_articles_from_xml


def substitute(stem_function=None) -> None:
    """
    With the bulletin.xml, removes all meaningless words from anti_dictionary.xml and create bulletins_tokenized.xml
    """
    articles = read_articles_from_xml(stem_function)
    texte = read_article("anti_dictionary.tsv").split("\n")
    anti_dict = {}
    articles_xml = []

    for t in texte:
        row = t.split("\t")
        # If it's a fake column (like an blank line, avoid continue)
        if len(row) < 2:
            continue

        numero_article = row[0]
        word = row[1]
        if numero_article in anti_dict:
            anti_dict[numero_article].append(word)
        else:
            anti_dict[numero_article] = [word]

    for article in articles:
        numero_article = article.numero_article

        if numero_article in anti_dict:
            for word in anti_dict[numero_article]:
                # Remove the word in the title and the text body
                article.titre = re.sub(rf"\b{re.escape(word)}\b", "", article.titre)
                article.texte = re.sub(rf"\b{re.escape(word)}\b", "", article.texte)

            # Remove remaining spaces when words are deleted
            article.titre = re.sub(r"\s+", " ", article.titre).strip()
            article.texte = re.sub(r"\s+", " ", article.texte).strip()

        articles_xml.append(article.convert_to_xml())

    corpus = "<corpus>\n"
    corpus += "\n".join("\t" + doc.replace("\n", "\n\t") for doc in articles_xml)
    corpus += "\n</corpus>\n"

    output_path = ROOT / "bulletins_filtered.xml"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(corpus)


def write_token_evaluator(token_dict, filename: str) -> None:
    """
    Generate a file with Article, Token, tf_td, idf, tf-idf columns
    :param token_dict: The dictionary of token to write
    :param filename: Name of the file to write in
    """
    output_path = ROOT / filename

    result = f"{'Article'}\t{'Token'}\ttf_td\t{'idf'}\ttf-idf\n"
    for (numero, word), (tf, idf, tf_idf) in sorted(token_dict.items(), key=lambda item: (int(item[0][0]), item[0][1])):
        result += f"{numero}\t{word}\t{tf}\t{idf:.4f}\t{tf_idf:.4f}\n"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(result)
