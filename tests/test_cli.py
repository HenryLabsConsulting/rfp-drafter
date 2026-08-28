from pathlib import Path

from rfpdraft.cli import main
from rfpdraft.library import load_library

FIXTURE_PATH = Path(__file__).resolve().parent.parent / "fixtures" / "lakeshore_rfp.md"


def test_parse_command_prints_all_eighteen_questions(capsys):
    exit_code = main(["parse", str(FIXTURE_PATH)])
    captured = capsys.readouterr()

    assert exit_code == 0
    for number in range(1, 19):
        assert f"Q{number}\t[" in captured.out
    assert "18 questions parsed" in captured.err


def test_retrieve_command_prints_requested_top_k(capsys):
    exit_code = main(["retrieve", "data encryption at rest and in transit", "--top-k", "3"])
    captured = capsys.readouterr()

    assert exit_code == 0
    lines = [line for line in captured.out.splitlines() if line.strip()]
    assert len(lines) == 3
    top_entry_id = lines[0].split()[1]
    entries = load_library()
    top_entry = next(entry for entry in entries if entry.id == top_entry_id)
    assert top_entry.category == "security"
