# rfp-drafter

[![CI](https://github.com/HenryLabsConsulting/rfp-drafter/actions/workflows/ci.yml/badge.svg)](https://github.com/HenryLabsConsulting/rfp-drafter/actions/workflows/ci.yml)

Respond to RFPs in hours, not weeks, without letting the AI ship a claim your firm can't back up.

`rfpdraft` is a Python CLI pipeline that takes an RFP document and a curated answer
library, retrieves the most relevant supporting material for each question, drafts
citation-backed responses with Claude, and refuses to export anything a human hasn't
reviewed and approved.

Built as a standalone, synthetic-data demo, modeled on the kind of system I build for clients.

## Why this exists

Proposal teams either copy-paste from old responses (stale, inconsistent, easy to
miscite) or hand the whole thing to a chatbot (fast, but nothing stops it from
inventing a certification the firm doesn't hold). This pipeline sits in between:
retrieval keeps drafts grounded in an actual source library, every claim carries a
citation back to that library, and a review gate means nothing reaches the client
without a human sign-off.

## Pipeline

| Stage | Status | What it does |
|---|---|---|
| `parse` | Shipped | Extract numbered questions/requirements from an RFP (markdown headings + numbered-list heuristics; deterministic, tested). |
| `retrieve` | Shipped | Rank answer-library entries per question with BM25 (`rank-bm25`, no embeddings — keyless, deterministic). |
| `draft` | Coming next sitting | Claude structured output: draft answer + citations + confidence + gaps per question. Demo mode runs keyless with committed sample drafts. |
| `review` | Coming next sitting | Renders an HTML review sheet; nothing exports unreviewed. |
| `export` | Coming next sitting | Approved answers only → clean markdown + DOCX response document with a citations appendix. |

This repo is being built in public across several sittings. Sitting 1 (this one)
ships `parse` and `retrieve` end to end, with the module boundaries in place for the
rest of the pipeline to slot in without rework.

## Synthetic scenario

Everything in this repo — the company, the RFP, the answer library — is invented for
the demo. **Meridian Data Works**, a fictional boutique data consultancy, is
responding to **Lakeshore County RFP 2026-14: Countywide Data Analytics & Reporting
Platform**. The answer library (`rfpdraft/data/answer_library.yaml`) holds ~40 hand-authored
entries covering company facts, delivery methodology, security posture, and past
performance. The RFP fixture (`fixtures/lakeshore_rfp.md`) has 18 questions across 5
sections — a few of them deliberately unanswerable from the library, so the
confidence/gap handling in later sittings has something real to work with.

## Quickstart

```bash
git clone https://github.com/HenryLabsConsulting/rfp-drafter.git
cd rfp-drafter
pip install -e .[dev]

# Parse the sample RFP into its numbered questions
rfpdraft parse fixtures/lakeshore_rfp.md

# Retrieve the best-supporting answer-library entries for a question
rfpdraft retrieve "Describe your data encryption standards, both at rest and in transit."
```

## Development

```bash
pip install -e .[dev]
ruff check .
pytest
```

CI runs the same lint and test suite on every push and pull request against
`main`, plus two CLI smoke checks: `rfpdraft parse` against the sample RFP
must find all 18 questions, and two independent `rfpdraft retrieve` runs on
the same query must produce byte-identical output — the retrieval
determinism guarantee, checked at the CLI boundary rather than just in unit
tests.

## Project layout

```
rfpdraft/
  parse.py      # RFP markdown -> structured Question objects
  library.py    # loads/validates the synthetic answer library
  retrieve.py   # BM25 retrieval over the answer library
  cli.py        # `rfpdraft <command>` entry point
  data/
    answer_library.yaml # ~40 synthetic answer-library entries (ships with the package)
fixtures/
  lakeshore_rfp.md       # synthetic RFP fixture (18 questions, 5 sections)
tests/
```

## License

MIT — see [LICENSE](LICENSE).
