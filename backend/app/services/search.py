"""
Search — wiki page search with jieba tokenization.

MVP uses glob + frontmatter parsing + weighted keyword matching.
"""


class Search:
    """
    Searches wiki pages by keyword.

    MVP implementation:
    - Match filename (weight 3)
    - Match frontmatter title and tags (weight 2)
    - Match first paragraph of body (weight 1)
    - Chinese word segmentation via jieba

    Phase 2 upgrade path: Whoosh full-text index.
    Phase 3 upgrade path: sentence-transformers + FAISS semantic search.
    """

    def __init__(self, wiki_root: str):
        self.wiki_root = wiki_root

    def search(self, query: str,
               page_types: list[str] | None = None,
               limit: int = 10) -> list[dict]:
        """
        Search and return ranked results.

        Returns:
            [
                {
                    "path": "facts/dog-max.md",
                    "type": "fact",
                    "title": "Dog Max",
                    "score": 8,
                    "snippet": "Max is a golden retriever..."
                }
            ]
        """
        raise NotImplementedError
