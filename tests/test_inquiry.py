"""`inquiry`: an inquiry from its `inquiry.yaml`, and the tree of folders it belongs to."""

from pathlib import Path

import pytest
from conftest import Tree, write_yaml
from rkt import inquiry


def test_the_tree_is_the_root_then_its_sub_inquiry_folders(tree: Tree) -> None:
    members = inquiry.tree(inquiry.load(tree.root))

    assert [member.label for member in members] == ["demo", "demo/framework"]
    assert members[1].parent_path == tree.root
    assert members[0].is_root and not members[1].is_root
    assert members[0].zotero_collection == "demo"


def test_a_folder_without_inquiry_yaml_is_no_sub_inquiry(tree: Tree) -> None:
    (tree.root / "inquiries" / "notes").mkdir()

    members = inquiry.tree(inquiry.load(tree.root))

    assert [member.name for member in members] == ["demo", "framework"]


def test_find_walks_up_to_the_nearest_inquiry_and_root_to_the_top(tree: Tree) -> None:
    assert inquiry.find(tree.child / "docs" / "wiki") == tree.child.resolve()
    assert inquiry.find(tree.root / "docs") == tree.root.resolve()
    assert inquiry.root(tree.child / "docs") == tree.root.resolve()


def test_find_outside_any_inquiry_says_how_to_start_one(tmp_path: Path) -> None:
    with pytest.raises(inquiry.InquiryError, match="rkt init"):
        inquiry.find(tmp_path)


def test_open_sub_questions_are_read(tree: Tree) -> None:
    write_yaml(
        tree.root / "inquiry.yaml",
        open=[{"question": "Does the dome hold?", "note": "waits for data"}],
    )

    assert inquiry.load(tree.root).open == (inquiry.Open("Does the dome hold?", "waits for data"),)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"colour": "blue"}, "unknown keys: colour"),
        ({"inquiries": [{"name": "a", "url": "x"}]}, "unknown keys: inquiries"),
        ({"rule_packs": "rigour"}, "rule_packs must be a list"),
        ({"open": [{"note": "no question"}]}, "needs a question"),
    ],
)
def test_a_malformed_inquiry_yaml_is_refused(
    tree: Tree, changes: dict, message: str
) -> None:
    write_yaml(tree.root / "inquiry.yaml", **changes)

    with pytest.raises(inquiry.InquiryError, match=message):
        inquiry.load(tree.root)


def test_the_root_settings_in_a_sub_inquiry_are_refused(tree: Tree) -> None:
    write_yaml(tree.child / "inquiry.yaml", zotero_collection="demo/framework")

    with pytest.raises(inquiry.InquiryError, match="root's inquiry.yaml only"):
        inquiry.load(tree.child)
