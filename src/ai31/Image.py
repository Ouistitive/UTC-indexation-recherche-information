class Image:
    """
    Represents an image of an article
    """

    def __init__(self, url, legende):
        """
        Instantiate an Image object
        :param url: internet url where is stored the image
        :param legende: a quick description of the image
        """
        self.url = url
        self.legende = legende

    def convert_to_xml(self) -> str:
        """
        Convert the image to XML.
        """
        return (
            f"<image>\n"
            f"   <urlImage>{self.url}</urlImage>\n"
            f"   <legendeImage>{self.legende}</legendeImage>\n"
            f"</image>\n"
        )

    def __str__(self) -> str:
        """
        Returns the url and legend of the image
        """
        return f"({self.url}, {self.legende})"
