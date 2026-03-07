from pathlib import Path

ROOT = Path(__file__).parents[3] / "data"


def read_article(path: str) -> str:
    """
    Read and return the full content of a article file
    """
    with open(ROOT / path, "r") as f:
        return f.read()


def iterate_articles():
    """
    Yield each .htm article file
    """
    for file in (ROOT / "BULLETINS").glob("*.htm"):
        yield file
