"""Command-line entry point for the rfpdraft pipeline.

Sitting 1 ships the ``parse`` and ``retrieve`` stages. ``draft``, ``review``,
and ``export`` land in later sittings; the subparser structure below is
where each one attaches as it ships.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rfpdraft.library import load_library
from rfpdraft.parse import parse_file
from rfpdraft.retrieve import Retriever


def _cmd_parse(args: argparse.Namespace) -> int:
    questions = parse_file(args.rfp_path)
    for question in questions:
        print(f"{question.id}\t[{question.section}]\t{question.text}")
    print(f"\n{len(questions)} questions parsed from {args.rfp_path}", file=sys.stderr)
    return 0


def _cmd_retrieve(args: argparse.Namespace) -> int:
    entries = load_library(args.library_path)
    retriever = Retriever(entries)
    hits = retriever.top_k(args.query, k=args.top_k)
    for rank, hit in enumerate(hits, start=1):
        print(f"{rank}. {hit.entry_id}\t{hit.score:.4f}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rfpdraft", description="RFP response drafting pipeline."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    parse_cmd = subparsers.add_parser(
        "parse", help="Parse an RFP document into its numbered questions."
    )
    parse_cmd.add_argument("rfp_path", type=Path, help="Path to the RFP markdown file.")
    parse_cmd.set_defaults(func=_cmd_parse)

    retrieve_cmd = subparsers.add_parser(
        "retrieve", help="Retrieve the top-k answer-library entries for a query."
    )
    retrieve_cmd.add_argument("query", help="Query text, typically an RFP question.")
    retrieve_cmd.add_argument(
        "--library-path",
        type=Path,
        default=None,
        help="Override the default answer library path.",
    )
    retrieve_cmd.add_argument("--top-k", type=int, default=5)
    retrieve_cmd.set_defaults(func=_cmd_retrieve)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
