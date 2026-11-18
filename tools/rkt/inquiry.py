"""An inquiry, from its `inquiry.yaml`, and the tree of inquiries it belongs to.

A tree is one repository. An inquiry is a folder holding `inquiry.yaml`; its sub-inquiries
are the folders `inquiries/<name>/` that hold one, so the folder tree is the knowledge tree
and a parent is two folders up. The root holds what the tree shares (the kit, the
bibliography, the resources, the rule packs); a sub-inquiry holds only its own work.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

FILENAME = "inquiry.yaml"
CHILDREN = "inquiries"

NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


class InquiryError(Exception):
    """An inquiry's files are missing or malformed."""


@dataclass(frozen=True)
class Open:
    """A sub-question no sub-inquiry owns yet."""

    question: str
    note: str = ""


@dataclass(frozen=True)
class Inquiry:
    """One inquiry, as its `inquiry.yaml` describes it."""

    path: Path
    question: str
    open: tuple[Open, ...] = ()
    rule_packs: tuple[str, ...] = ()
    # The root only: the Zotero collection of the tree's bibliography, and the kit.
    zotero_collection: str | None = None
    kit: dict = field(default_factory=dict)
    # How the inquiry is named in reports: its path of names from the top of the tree.
    label: str = ""

    @property
    def name(self) -> str:
        return self.path.name

    @property
    def parent_path(self) -> Path | None:
        """The parent's folder, when this inquiry sits in one's `inquiries/`."""
        return parent_of(self.path)

    @property
    def is_root(self) -> bool:
        return self.parent_path is None

    @property
    def children(self) -> tuple[Path, ...]:
        """The folders of the sub-inquiries, by name."""
        folder = self.path / CHILDREN
        if not folder.is_dir():
            return ()
        return tuple(
            child for child in sorted(folder.iterdir()) if (child / FILENAME).is_file()
        )


def parent_of(folder: Path) -> Path | None:
    above = folder.parent
    if above.name == CHILDREN and (above.parent / FILENAME).is_file():
        return above.parent
    return None


def find(start: Path) -> Path:
    """The inquiry holding `start`: the nearest folder at or above it with `inquiry.yaml`."""
    start = start.resolve()
    for folder in (start, *start.parents):
        if (folder / FILENAME).is_file():
            return folder
    raise InquiryError(
        f"no {FILENAME} in {start} or above it: run rkt in an inquiry, or `rkt init`"
    )


def root(start: Path) -> Path:
    """The root of the tree holding `start`."""
    folder = find(start)
    while (parent := parent_of(folder)) is not None:
        folder = parent
    return folder


def _text(path: Path, data: dict, key: str) -> str | None:
    value = data.get(key)
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise InquiryError(f"{path}: {key} must be text")
    return value


def _open(path: Path, data: object) -> tuple[Open, ...]:
    if data is None:
        return ()
    if not isinstance(data, list):
        raise InquiryError(f"{path}: open must be a list")
    found = []
    for index, entry in enumerate(data):
        if not (isinstance(entry, dict) and isinstance(entry.get("question"), str)):
            raise InquiryError(f"{path}: open[{index}] needs a question")
        note = entry.get("note") or ""
        if not isinstance(note, str):
            raise InquiryError(f"{path}: open[{index}].note must be text")
        found.append(Open(entry["question"], note))
    return tuple(found)


_KEYS = {"question", "open", "rule_packs", "zotero_collection", "kit"}
# What only the root holds: a sub-inquiry shares the root's.
ROOT_ONLY = ("zotero_collection", "kit")


def load(folder: Path, label: str | None = None) -> Inquiry:
    """The inquiry at `folder`. Raises `InquiryError` if its `inquiry.yaml` is malformed."""
    path = folder / FILENAME
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as error:
        raise InquiryError(f"{path}: {error}") from error
    if not isinstance(data, dict):
        raise InquiryError(f"{path}: expected a mapping")
    if unknown := sorted(set(data) - _KEYS):
        raise InquiryError(f"{path}: unknown keys: {', '.join(unknown)}")
    if not NAME.fullmatch(folder.name) and parent_of(folder) is not None:
        raise InquiryError(
            f"{path}: sub-inquiry name {folder.name!r} is not lowercase letters "
            "and digits joined by dashes"
        )
    misplaced = [key for key in ROOT_ONLY if data.get(key) not in (None, "", {})]
    if parent_of(folder) is not None and misplaced:
        raise InquiryError(
            f"{path}: {', '.join(misplaced)} belong to the root's {FILENAME} only"
        )
    packs = data.get("rule_packs") or []
    if not isinstance(packs, list) or not all(isinstance(pack, str) for pack in packs):
        raise InquiryError(f"{path}: rule_packs must be a list of pack names")
    kit = data.get("kit") or {}
    if not isinstance(kit, dict):
        raise InquiryError(f"{path}: kit must be a mapping")
    return Inquiry(
        path=folder,
        question=_text(path, data, "question") or "",
        open=_open(path, data.get("open")),
        rule_packs=tuple(packs),
        zotero_collection=_text(path, data, "zotero_collection"),
        kit=kit,
        label=label or folder.name,
    )


def tree(top: Inquiry) -> list[Inquiry]:
    """`top` and every sub-inquiry below it, depth first."""
    found = [top]
    for child in top.children:
        found += tree(load(child, f"{top.label}/{child.name}"))
    return found
