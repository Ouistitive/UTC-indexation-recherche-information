import re
from html import unescape
from utils.convert import *
from utils.reader import *
from utils.string import *
from Image import *


class Article:
    """
    Represents an article from an HTML bulletin file
    """

    def __init__(self):
        """
        instantiate an article by setting its attributes
        :param path: path object of an article file
        """
        self.path = ""
        self.text_content = ""
        self.numero_article = ""
        self.images = []
        self.numero_bulletin = -1
        self.titre = ""
        self.date = ""
        self.rubrique = ""
        self.auteur = ""
        self.texte = ""
        self.contact = ""

    def from_htm(self, path) -> None:
        """
        Initiate all empty attributes, then fill by reading in HTM file path
        :param path: the path of the HTM to read
        """
        self.path = path
        self.text_content = read_article(path)
        self.numero_article = path.stem
        self.images = []
        self.numero_bulletin = -1
        self.titre = ""
        self.date = ""
        self.rubrique = ""
        self.auteur = ""
        self.texte = ""
        self.contact = ""
        self.__set_all()

    def from_xml(
        self,
        article: str,
        bulletin: str,
        date: str,
        rubrique: str,
        titre: str,
        auteur: str,
        texte: str,
        contact: str,
    ) -> None:
        """
        Initiate Article with value in parameters
        :param article: the article number
        :param bulletin: the bulletin number
        :param date: the redacted date
        :param rubrique: the theme of the page
        :param titre: the title of the article
        :param auteur: the author
        :param texte: the text
        :param contact: the contact
        """
        self.numero_article = article
        self.numero_bulletin = bulletin
        self.date = date
        self.rubrique = rubrique
        self.titre = titre
        self.auteur = auteur
        self.texte = texte
        self.contact = contact

    def __set_numero_bulletin(self) -> None:
        """
        Set the bulletin number attribute
        """
        pos_start = self.text_content.find("<title>")
        pos_end = self.text_content.find("</title>")
        # Relative position of the second '>' in title to find bulletin number
        idx = find_nth(self.text_content[pos_start:pos_end], "&gt", 1)

        self.numero_bulletin = re.search(
            "\\d{3}", (self.text_content[pos_start + idx : pos_end])
        ).group(0)

    def __set_date(self) -> None:
        """
        Set the date attribute
        """
        pos_start = self.text_content.find("<title>")
        pos_end = self.text_content.find("</title>")
        # Regex to extract a date format from a text (pattern used: <4 digits>/<2 digits>/<2 digits> for yyyy/mm/dd)
        unformatted_date = re.search(
            "\\d{4}\\/\\d{2}\\/\\d{2}", self.text_content[pos_start:pos_end]
        ).group(0)
        self.date = convert_date(unformatted_date)

    def __set_titre(self) -> None:
        """
        Set the title attribute
        """
        pos_start = self.text_content.find("<title>")
        pos_end = self.text_content.find("</title>")
        full_title = self.text_content[pos_start:pos_end]
        title_start = find_nth(full_title, "&gt;", 2) + len("&gt;")
        self.titre = unescape(
            full_title[title_start:].strip()
        )  # unescape -> convert éèà... strip -> remove spaces
        self.titre = self.titre.replace("&", "&amp;")

    def __set_rubrique(self) -> None:
        """
        Set the rubrique attribute
        """
        marker = '<p class="style96"><span class="style42">'
        pos_start = self.text_content.find(marker) + len(marker)
        pos_end = self.text_content[pos_start:].find("<br></span>")

        self.rubrique = unescape(
            self.text_content[pos_start : pos_start + pos_end].strip()
        )

    def __set_auteur(self) -> None:
        """
        Set the author attribute
        """
        marker = "R&eacute;dacteur"
        end_marker = "</a></span></p></td>"
        prefix = "ADIT"

        start = self.text_content.find(marker) + len(marker)
        end = self.text_content.find(end_marker, start)

        text = unescape(self.text_content[start:end].strip())
        prefix_pos = text.find(prefix)

        author_start = prefix_pos + len(prefix)
        # Manage "email :", "Emai:", "email" to delimitate the name of the author
        match = re.search(
            r"-\s*(.*?)\s*-\s*emai[lL]?\s*", text[author_start:], re.IGNORECASE
        )
        name = ""
        if match:
            name = match.group(1)
        self.auteur = name

    def __set_images(self) -> None:
        """
        Set the images attribute
        """
        pattern = '<img src="http://www4.utc.fr/~lo17/IMAGESWEB'
        index = 0
        text = self.text_content
        start_marker = '<span class="style21"><strong>'
        end_marker = "</strong><br /></span>"

        # Loop on every <img src="http://www4\.utc\.fr/~lo17/IMAGESWEB/ found in the document (HTML part to avoid <a href...>)
        while index != -1:
            index = text.find(pattern)
            if index == -1:
                break

            # Search for the image url such as it contains http://www4\.utc\.fr/~lo17/IMAGESWEB/ and finishes with .jpg
            image_url = re.search(
                r"http://www4\.utc\.fr/~lo17/IMAGESWEB/[^\s]+\.jpg", text[index:]
            ).group(0)

            # Search for the <span class="style21"><strong> and finishes with </strong><br /></span>
            # Manage if the content is on multiple lines
            raw_legend = re.search(
                r'<span class="style21"><strong>.*?</strong><br /></span>',
                text[index:],
                re.DOTALL,
            ).group(0)
            # Remove the HTML part to keep the text context
            legend = unescape(
                raw_legend[len(start_marker) : len(raw_legend) - len(end_marker)]
            )
            self.images.append(Image(image_url, legend))
            text = text[index + len(pattern) :]

    def __set_texte(self) -> None:
        """
        Set the text attribute
        """
        marker = '<p class="style96"><span class="style95">'
        pos_start = self.text_content.find(marker) + len(marker)
        pos_end = self.text_content[pos_start:].find("</span></p></td>")
        raw_html = unescape(self.text_content[pos_start : pos_start + pos_end]).strip()
        ## Source - https://stackoverflow.com/a/12982689
        clean_r = re.compile("<.*?>")
        clean_text = re.sub(clean_r, "", raw_html)
        self.texte = clean_text.replace("\n", " ").replace("&", "&amp;")

    def __set_contact(self) -> None:
        """
        Set the contact attribute
        """
        marker = "Pour en savoir plus, contacts"
        pos_contacts = self.text_content.find(marker)
        pos_start = self.text_content.find('<p class="style44">', pos_contacts)
        pos_end = self.text_content.find("</p>", pos_start)
        raw = unescape(self.text_content[pos_start:pos_end])
        clean_r = re.compile("<.*?>")
        self.contact = re.sub(clean_r, "", raw).strip().replace("&", "&amp;")

    def convert_to_xml(self) -> str:
        """
        Convert the article to XML
        """
        if not self.images:
            xml_images = ""
        else:
            xml_images = "\t<images>"
        if self.images:
            xml_images += "\n\t\t"
            for image in self.images:
                xml_images += image.convert_to_xml().replace(
                    "\n", "\n\t\t"
                )  # indent image with correct tabulation in our context
            xml_images = xml_images[:-1] + "</images>\n"  # close tag

        return (
            f"<document>\n"
            f"\t<article>{self.numero_article}</article>\n"
            f"\t<bulletin>{self.numero_bulletin}</bulletin>\n"
            f"\t<date>{self.date}</date>\n"
            f"\t<rubrique>{self.rubrique}</rubrique>\n"
            f"\t<title>{self.titre}</title>\n"
            f"\t<auteur>{self.auteur}</auteur>\n"
            f"\t<texte>{self.texte}</texte>\n"
            f"{xml_images}"
            + (
                f"\t<contact>{self.contact}</contact>\n" if self.contact else ""
            )  # sometimes no contact
            + f"</document>"
        )

    def __str__(self) -> str:
        return (
            f"┌─────────────────────────────────┐\n"
            f"│\tArticle #{self.numero_article:<21}│\n"
            f"├─────────────────────────────────┤\n"
            f"│\tBulletin :\t{self.numero_bulletin}\n"
            f"│\tDate     :\t{self.date}\n"
            f"│\tRubrique :\t{self.rubrique}\n"
            f"│\tAuteur   :\t{self.auteur}\n"
            f"│\tContact  :\t{self.contact}\n"
            f"│\tTitre    :\t{self.titre}\n"
            f"└─────────────────────────────────┘"
        )

    def __set_all(self) -> None:
        """
        call every function to extract specific meta-data from article
        """
        self.__set_date()
        self.__set_titre()
        self.__set_numero_bulletin()
        self.__set_rubrique()
        self.__set_auteur()
        self.__set_images()
        self.__set_texte()
        self.__set_contact()
