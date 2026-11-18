"""The kit: the files every new inquiry starts from, and `rkt init`, which copies them.

A root gets the whole kit. A sub-inquiry, made in a parent's `inquiries/`, gets only the
files of its own work: the tree's instructions, skills, rules and resources stay at the root.
"""

import importlib.metadata
import re
import shutil
from pathlib import Path

from rkt import inquiry, links

# Claude Code reads skills from `.claude/skills`; the kit keeps them in `.agents/skills`.
SKILLS_LINK = Path(".claude/skills")
SKILLS = Path(".agents/skills")

PACKAGE = "research-knowledge-tree"

# The kit's files that only the root holds, by path prefix.
ROOT_ONLY = (
    ".agents/",
    ".claude/",
    ".gitignore",
    "AGENTS.md",
    "CLAUDE.md",
    "references.bib",
    "resources.yaml",
    "rules/",
    "docs/adr/",
    "docs/findings/finding-format.md",
)

CHILD_MANIFEST = """# This sub-inquiry's question, and what it adds to the tree. The tree's shared settings
# (the kit, the Zotero collection) are in the root's inquiry.yaml.

question: ""            # one question, part of the parent's, in one sentence

open: []                # sub-questions no sub-inquiry of this one owns yet
#  - question: How sensitive is burst to winding-angle scatter?
#    note: why it is open, or what it waits for

rule_packs: []          # at least the parent's; packs are in the root's rules/
"""


def version() -> str:
    try:
        return importlib.metadata.version(PACKAGE)
    except importlib.metadata.PackageNotFoundError:
        return "0+unknown"


def folder() -> Path:
    """The kit's files: in the installed package, or `kit/` of the template's checkout."""
    installed = Path(__file__).with_name("kit")
    return installed if installed.is_dir() else Path(__file__).resolve().parents[2] / "kit"


def files() -> list[Path]:
    """The kit's files, relative to its folder."""
    root = folder()
    return sorted(
        path.relative_to(root)
        for path in root.rglob("*")
        if path.is_file() and not path.is_symlink() and "__pycache__" not in path.parts
    )


def init(target: Path, question: str = "") -> tuple[list[str], bool]:
    """Make `target` an inquiry from the kit, without overwriting a file already there.

    Returns the report lines and success.
    """
    if (target / inquiry.FILENAME).exists():
        return [f"{target}: already an inquiry ({inquiry.FILENAME} exists)"], False
    root = folder()
    child = inquiry.parent_of(target) is not None
    kept = []
    for relative in files():
        if child and relative.as_posix().startswith(ROOT_ONLY):
            continue
        destination = target / relative
        if destination.exists():
            kept.append(relative.as_posix())
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / relative, destination)
    if not child and links.directory(target / SKILLS_LINK, target / SKILLS) == links.BLOCKED:
        kept.append(SKILLS_LINK.as_posix())
    manifest = target / inquiry.FILENAME
    if child and inquiry.FILENAME not in kept:
        manifest.write_text(CHILD_MANIFEST, encoding="utf-8")
    text = manifest.read_text(encoding="utf-8")
    text = re.sub(r'^question: ""', f"question: {question!r}" if question else 'question: ""', text, flags=re.MULTILINE)
    text = re.sub(r"^(  version: )\S+", rf"\g<1>{version()}", text, flags=re.MULTILINE)
    manifest.write_text(text, encoding="utf-8")
    kind = "a sub-inquiry" if child else "an inquiry"
    lines = [f"{target}: {kind}, from kit {version()}"]
    lines += [f"{target}: kept {name}, already there" for name in kept]
    lines += [
        "",
        "Next: open it with your agent and ask it to start the inquiry (start-inquiry):",
        "it interviews you on the question and the rules, then fills inquiry.yaml and PLAN.md.",
    ]
    return lines, True
