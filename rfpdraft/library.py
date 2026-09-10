"""Load and validate the synthetic answer library used for retrieval and drafting.

The library is a hand-authored YAML file of citable entries (see
``rfpdraft/data/answer_library.yaml``). Each entry has a stable id that later
pipeline stages cite directly, so id uniqueness is enforced at load time.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

# Ships inside the package so non-editable installs resolve it too.
_DEFAULT_LIBRARY_PATH = Path(__file__).resolve().parent / "data" / "answer_library.yaml"


@dataclass(frozen=True)
class LibraryEntry:
    """A single citable fact/vignette in the answer library."""

    id: str
    category: str
    title: str
    content: str
    tags: tuple[str, ...]

    @property
    def search_text(self) -> str:
        """Text blob used for BM25 indexing.

        The title and tags are repeated to give them extra weight relative
        to body content, since they tend to carry the most query-relevant
        keywords.
        """
        return " ".join([self.title, self.title, " ".join(self.tags), self.content])


def load_library(path: str | Path | None = None) -> list[LibraryEntry]:
    """Load and validate the answer library from ``path`` (defaults to the
    bundled ``rfpdraft/data/answer_library.yaml``).
    """
    library_path = Path(path) if path is not None else _DEFAULT_LIBRARY_PATH
    raw = yaml.safe_load(library_path.read_text(encoding="utf-8"))
    raw_entries: list[dict[str, Any]] = raw["entries"]

    entries: list[LibraryEntry] = []
    seen_ids: set[str] = set()
    for item in raw_entries:
        entry_id = item["id"]
        if entry_id in seen_ids:
            raise ValueError(f"duplicate answer library id: {entry_id}")
        seen_ids.add(entry_id)
        entries.append(
            LibraryEntry(
                id=entry_id,
                category=item["category"],
                title=item["title"],
                content=item["content"],
                tags=tuple(item.get("tags", [])),
            )
        )
    return entries
