# Source - https://stackoverflow.com/a/1884277
# Posted by Todd Gamblin, modified by community. See post 'Timeline' for change history
# Retrieved 2026-03-04, License - CC BY-SA 4.0


import re


def find_nth(haystack: str, needle: str, n: int) -> int:
    """
    haystack = whole text, needle = what you need to find
    """
    start = haystack.find(needle)
    while start >= 0 and n > 1:
        start = haystack.find(needle, start + len(needle))
        n -= 1
    return start


def get_article_content(article) -> str:
    """
    Get the full content of an article, including text and titles
    :param article: article to get content
    Returns the context (text and title) of the article
    """
    return article.texte + " " + article.titre


def is_specific_word(word: str) -> bool:
    """
    Check if the word is a number or a date
    :param word: the word to check
    Returns if the word is a date
    """
    if word.isdigit():
        return True

    # Check if string is a date
    unformatted_date = re.search("\\d{2}\\/\\d{2}\\/\\d{4}", word)
    if unformatted_date == None:
        return False
    else:
        return True
