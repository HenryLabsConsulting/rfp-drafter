"""BM25-based retrieval of answer-library entries against RFP questions.

Uses ``rank_bm25``'s Okapi BM25 implementation rather than embeddings, so
retrieval needs no API key, no network access, and no model download — it
runs identically for any visitor who clones the repo, and it is fully
deterministic for a fixed library and query.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from rank_bm25 import BM25Okapi

from rfpdraft.library import LibraryEntry

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Lowercase and split on runs of non-alphanumeric characters."""
    return _TOKEN_RE.findall(text.lower())


@dataclass(frozen=True)
class RetrievalHit:
    entry_id: str
    score: float


class Retriever:
    """A BM25 index over a fixed answer library, built once and queried many times."""

    def __init__(self, entries: list[LibraryEntry]):
        if not entries:
            raise ValueError("cannot build a retriever over an empty answer library")
        self._entries = entries
        corpus_tokens = [tokenize(entry.search_text) for entry in entries]
        self._bm25 = BM25Okapi(corpus_tokens)

    def top_k(self, query: str, k: int = 5) -> list[RetrievalHit]:
        """Return the top ``k`` library entries for ``query``, highest score first.

        Ties are broken by entry id (ascending) so results are stable and
        reproducible regardless of any incidental ordering in the underlying
        BM25 score array.
        """
        query_tokens = tokenize(query)
        scores = self._bm25.get_scores(query_tokens)
        ranked = sorted(
            zip(self._entries, scores, strict=True),
            key=lambda pair: (-pair[1], pair[0].id),
        )
        return [RetrievalHit(entry_id=entry.id, score=float(score)) for entry, score in ranked[:k]]
