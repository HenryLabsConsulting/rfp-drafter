from rfpdraft.library import load_library
from rfpdraft.retrieve import Retriever, tokenize


def test_tokenize_lowercases_and_strips_punctuation():
    assert tokenize("Data Encryption, At-Rest & In-Transit!") == [
        "data",
        "encryption",
        "at",
        "rest",
        "in",
        "transit",
    ]


def test_top_k_returns_requested_count():
    entries = load_library()
    retriever = Retriever(entries)
    hits = retriever.top_k("data encryption at rest and in transit", k=5)
    assert len(hits) == 5


def test_top_result_is_topically_relevant_to_encryption_question():
    entries = load_library()
    retriever = Retriever(entries)
    hits = retriever.top_k("Describe your data encryption standards, both at rest and in transit.", k=1)
    top_entry = next(entry for entry in entries if entry.id == hits[0].entry_id)
    assert top_entry.category == "security"
    assert top_entry.id == "SEC-01"


def test_top_result_is_topically_relevant_to_past_performance_question():
    entries = load_library()
    retriever = Retriever(entries)
    hits = retriever.top_k(
        "Describe at least two past engagements of similar scope, ideally with county government clients.",
        k=5,
    )
    top_categories = {
        entry.category for entry in entries if entry.id in {hit.entry_id for hit in hits}
    }
    assert "past_performance" in top_categories


def test_retrieval_is_deterministic_across_separate_retriever_instances():
    query = "Describe your data encryption standards, both at rest and in transit."

    retriever_a = Retriever(load_library())
    retriever_b = Retriever(load_library())

    hits_a = retriever_a.top_k(query, k=5)
    hits_b = retriever_b.top_k(query, k=5)

    assert hits_a == hits_b


def test_retrieval_is_deterministic_across_repeated_calls_on_same_instance():
    retriever = Retriever(load_library())
    query = "Describe your incident response plan in the event of a data breach."

    first = retriever.top_k(query, k=5)
    second = retriever.top_k(query, k=5)
    third = retriever.top_k(query, k=5)

    assert first == second == third


def test_retrieval_is_deterministic_across_all_eighteen_rfp_questions():
    """Every RFP question should retrieve the exact same ranked ids across
    two independently-built retrievers, not just a couple of hand-picked
    queries."""
    from pathlib import Path

    from rfpdraft.parse import parse_file

    fixture_path = Path(__file__).resolve().parent.parent / "fixtures" / "lakeshore_rfp.md"
    questions = parse_file(fixture_path)

    retriever_a = Retriever(load_library())
    retriever_b = Retriever(load_library())

    for question in questions:
        hits_a = retriever_a.top_k(question.text, k=5)
        hits_b = retriever_b.top_k(question.text, k=5)
        assert hits_a == hits_b, f"non-deterministic retrieval for {question.id}"
