"""Every entry of the experiment log opens with the same record, and the record says what the index says."""
import re
from pathlib import Path

D = Path(__file__).parent.parent / "docs/experiments"
FIELDS = ["Question", "Dates", "Asked", "Rule set", "Data", "Outcome", "Not shown"]


def test_entries_share_one_record():
    index = {m[1]: m.groups()[1:] for m in re.finditer(r"^\| \[(E\d+)\]\(([^)]+)\) \| (.*) \| (.*) \|$", (D / "README.md").read_text(), re.M)}
    assert {p for p, _, _ in index.values()} == {str(p.relative_to(D)) for p in D.glob("*/E*.md")}
    for e, (path, question, outcome) in index.items():
        head, _, body = (D / path).read_text().partition("| Record | |\n|---|---|\n")
        assert re.fullmatch(rf"# {e}: .+\n\n", head), path
        rows = [l[2:-2].split(" | ", 1) for l in body.split("\n\n")[0].splitlines()]
        assert [r[0] for r in rows] == FIELDS and all(len(r) == 2 and r[1].strip() for r in rows), path
        record = dict(rows)
        assert (record["Question"], record["Outcome"]) == (question, outcome), path
        assert re.match(r"20\d\d-\d\d-\d\d( to 20\d\d-\d\d-\d\d|, open)?$", record["Dates"]), path
