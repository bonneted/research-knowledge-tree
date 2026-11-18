"""`rkt map`: the tree as one page, built from its files alone."""

import json
import re

from conftest import Tree, write_yaml
from rkt import map as tree_map

FINDING = """---
status: {status}
tried: 2
negative: {negative}
evidence:
  - kind: source
    citekey: smith2020
    page: 7
---

# {title}
"""


def data(page: str) -> dict:
    found = re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.DOTALL)
    assert found
    return json.loads(found[1])


def test_the_map_holds_each_inquiry_with_its_phases_findings_and_open_questions(
    tree: Tree,
) -> None:
    (tree.child / "docs/findings/the-frame-fails.md").write_text(
        FINDING.format(status="hint", negative="true", title="The frame fails at the pole")
    )
    plan = tree.child / "PLAN.md"
    plan.write_text(plan.read_text(encoding="utf-8").replace(
        "|---|---|---|---|---|---|---|\n",
        "|---|---|---|---|---|---|---|\n| 01-pole | explore | scout | 1 M | — | Does it? | done, see |\n",
    ), encoding="utf-8")
    write_yaml(tree.root / "inquiry.yaml", open=[{"question": "Does the dome hold?"}])

    lines, ok = tree_map.build(tree.child)

    assert ok, lines
    page = (tree.root / "build/map.html").read_text(encoding="utf-8")
    found = data(page)
    root = found["tree"]
    assert root["question"] == "What does the demo show?"
    assert root["open"] == [{"question": "Does the dome hold?", "note": ""}]
    child = root["children"][0]
    assert child["path"] == "inquiries/framework"
    assert child["phases"] == [{"phase": "01-pole", "type": "explore", "level": "scout",
                                "status": "done", "question": "Does it?"}]
    assert child["findings"] == [{
        "slug": "the-frame-fails", "title": "The frame fails at the pole", "status": "hint",
        "tried": 2, "negative": True,
        "path": "inquiries/framework/docs/findings/the-frame-fails.md",
    }]
    assert lines == [f"demo: map of 2 inquiries and 1 findings in {tree.root / 'build/map.html'}"]


def test_links_go_to_the_forge_page_of_origin_on_its_branch(tree: Tree) -> None:
    assert tree_map.forge(tree.root) is None  # a file:// remote has no web page

    tree_map.git("remote", "set-url", "origin", "git@gitlab.example.org:group/demo.git", cwd=tree.root)
    branch = tree_map.git("rev-parse", "--abbrev-ref", "HEAD", cwd=tree.root).strip()

    assert tree_map.forge(tree.root) == f"https://gitlab.example.org/group/demo/-/blob/{branch}/{{path}}"


def test_text_from_the_tree_cannot_close_the_data_script(tree: Tree) -> None:
    write_yaml(tree.root / "inquiry.yaml", question="Does </script><b>x</b> break it?")

    tree_map.build(tree.root)

    page = (tree.root / "build/map.html").read_text(encoding="utf-8")
    assert data(page)["tree"]["question"] == "Does </script><b>x</b> break it?"
