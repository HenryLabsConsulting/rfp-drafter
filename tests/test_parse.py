from pathlib import Path

from rfpdraft.parse import parse_file, parse_questions

FIXTURE_PATH = Path(__file__).resolve().parent.parent / "fixtures" / "lakeshore_rfp.md"


def test_parses_all_eighteen_questions():
    questions = parse_file(FIXTURE_PATH)
    assert len(questions) == 18
    assert [q.number for q in questions] == list(range(1, 19))


def test_questions_are_assigned_to_five_sections():
    questions = parse_file(FIXTURE_PATH)
    sections = [q.section for q in questions]
    assert len(set(sections)) == 5
    assert questions[0].section == "Section 1: Company Background & Qualifications"
    assert questions[-1].section == "Section 5: Pricing & Contract Terms"


def test_question_text_has_no_embedded_newlines_or_leading_number():
    questions = parse_file(FIXTURE_PATH)
    for question in questions:
        assert question.text
        assert "\n" not in question.text
        assert not question.text.startswith(f"{question.number}.")


def test_multiline_question_is_joined_into_one_line():
    markdown = """## Section 1: Test

1. This is a question that
   continues onto a second physical line.
2. Second question, single line.
"""
    questions = parse_questions(markdown)
    assert len(questions) == 2
    assert questions[0].text == "This is a question that continues onto a second physical line."
    assert questions[0].id == "Q1"
    assert questions[1].text == "Second question, single line."


def test_question_immediately_followed_by_next_question_with_no_blank_line():
    markdown = """## Section

1. First question.
2. Second question.
"""
    questions = parse_questions(markdown)
    assert [q.text for q in questions] == ["First question.", "Second question."]


def test_text_before_first_heading_falls_back_to_general_section():
    markdown = "1. A question with no heading above it.\n"
    questions = parse_questions(markdown)
    assert len(questions) == 1
    assert questions[0].section == "General"


def test_empty_document_yields_no_questions():
    assert parse_questions("") == []


def test_level_one_heading_is_not_treated_as_a_section_boundary():
    markdown = "# Title\n\n## Real Section\n\n1. Only question.\n"
    questions = parse_questions(markdown)
    assert len(questions) == 1
    assert questions[0].section == "Real Section"


def test_question_ids_are_unique_when_sections_restart_numbering():
    markdown = (
        "## Section A\n\n1. First A.\n2. Second A.\n\n"
        "## Section B\n\n1. First B.\n2. Second B.\n"
    )
    questions = parse_questions(markdown)
    assert len(questions) == 4
    ids = [q.id for q in questions]
    assert ids == ["Q1", "Q2", "Q3", "Q4"]
    assert len(set(ids)) == 4, "question ids must be globally unique"
