import pytest

from rfpdraft.library import load_library


def test_library_loads_forty_entries_with_unique_ids():
    entries = load_library()
    assert len(entries) == 40
    assert len({entry.id for entry in entries}) == 40


def test_every_entry_has_required_fields():
    entries = load_library()
    for entry in entries:
        assert entry.id
        assert entry.category
        assert entry.title
        assert entry.content


def test_expected_categories_are_present():
    entries = load_library()
    categories = {entry.category for entry in entries}
    assert categories == {
        "company_facts",
        "methodology",
        "security",
        "past_performance",
        "staffing",
        "compliance",
        "data_governance",
        "pricing_approach",
    }


def test_duplicate_ids_raise(tmp_path):
    bad_library = tmp_path / "bad_library.yaml"
    bad_library.write_text(
        """
entries:
  - id: DUP-01
    category: company_facts
    title: First
    content: First entry.
  - id: DUP-01
    category: company_facts
    title: Second
    content: Second entry.
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate answer library id"):
        load_library(bad_library)
