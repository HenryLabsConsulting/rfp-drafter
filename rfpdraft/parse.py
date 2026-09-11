"""Parse an RFP markdown document into a structured list of numbered questions.

The parser is a deterministic heuristic, not a general markdown parser: it
recognizes ATX-style level 2/3 headings ("## Section Name") as section
boundaries and numbered-list lines ("1. Question text") as questions, and
joins any indented continuation lines onto the question they follow. This is
enough to cover the RFP formats this pipeline targets while staying simple
and fully testable.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_HEADING_RE = re.compile(r"^#{2,3}\s+(.*\S)\s*$")
_QUESTION_RE = re.compile(r"^(\d+)\.\s+(\S.*)$")

_DEFAULT_SECTION = "General"


@dataclass(frozen=True)
class Question:
    """A single numbered requirement/question extracted from an RFP."""

    number: int
    section: str
    text: str
    seq: int = 0

    @property
    def id(self) -> str:
        return f"Q{self.seq}"


def parse_questions(markdown_text: str) -> list[Question]:
    """Extract numbered questions from RFP markdown text.

    Question numbers are taken verbatim from the source numbering rather
    than re-numbered sequentially, so gaps or a non-standard start number in
    the source document are preserved as-is. Each Question receives a
    document-wide sequential ``seq`` that drives its ``id``, preventing
    collisions when multiple sections restart numbering from 1.
    """
    questions: list[Question] = []
    current_section = _DEFAULT_SECTION
    pending: tuple[int, str] | None = None
    buffer: list[str] = []
    seq = 0

    def flush() -> None:
        nonlocal pending, buffer, seq
        if pending is not None:
            number, first_line = pending
            text_lines = [first_line, *buffer]
            text = " ".join(line.strip() for line in text_lines if line.strip())
            seq += 1
            questions.append(Question(number=number, section=current_section, text=text, seq=seq))
        pending = None
        buffer = []

    for raw_line in markdown_text.splitlines():
        line = raw_line.rstrip()

        heading_match = _HEADING_RE.match(line)
        if heading_match:
            flush()
            current_section = heading_match.group(1)
            continue

        question_match = _QUESTION_RE.match(line)
        if question_match:
            flush()
            pending = (int(question_match.group(1)), question_match.group(2))
            continue

        if pending is not None:
            if line.strip():
                buffer.append(line)
            else:
                flush()

    flush()
    return questions


def parse_file(path: str | Path) -> list[Question]:
    """Read an RFP markdown file from disk and parse its questions."""
    text = Path(path).read_text(encoding="utf-8")
    return parse_questions(text)
