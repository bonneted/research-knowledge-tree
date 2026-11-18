# A tree is one repository, and the root holds what the tree shares

ADR-0002 made each sub-inquiry its own repository, cloned into its parent's `inquiries/<name>/` and ignored by the parent's git, so that any inquiry could stand alone, be adopted or be detached. In use, on the first real tree (one researcher, five repositories), that independence was paid for on every operation and bought little:

- every push, merge, branch clean-up, kit upgrade and guard install happened once per repository;
- a finding citing a child needed the child pushed first and a permalink at its commit, and `rkt check` needed the clone present to verify it;
- no commit pinned the tree as a whole;
- each child carried copies of what the tree shares (the agent instructions, the skills, the rule packs, a bibliography, a resource manifest), kept in step by hand.

So a tree is one repository. A sub-inquiry is a folder `inquiries/<name>/` holding an `inquiry.yaml`, tracked by the tree's git; the folder tree is still the knowledge tree, and a parent is still `../..`.

- **The folders are the relations.** `inquiry.yaml` lists no sub-inquiries and names no parent: `rkt` finds the children by their folders. It gains `open`, the sub-questions no child owns yet.
- **The root holds what the tree shares:** `AGENTS.md`, the skills, `.claude/`, `rules/`, `references.bib` and `resources.yaml` (one Zotero collection), the finding format, the ADRs. A sub-inquiry holds only its own work (`inquiry.yaml`, `PLAN.md`, `GLOSSARY.md`, `docs/`, `phases/`). Sessions start at the root.
- **Evidence by path.** A finding names its evidence by its path in the inquiry, and a child's finding as `inquiries/<child>/docs/findings/<slug>.md`; the commit that publishes it pins them. `rkt check` reads the child's status where it is (rule 11) instead of a copy, and the clone and commit checks are gone. A URL in a path field, written before this decision, is kept and not checked.
- **Adopt and detach become git.** `git subtree add --prefix inquiries/<name>` brings a repository in with its history; `git subtree split --prefix inquiries/<name>` takes one out.
- **The phases table is read.** A phase's Status starts with `planned`, `running`, `done`, `skipped` or `abandoned`; with the findings' front matter (and an optional `negative: true`) and `open`, it lets `rkt map` draw the tree as one page, generated, never edited.

## Considered options

- **Keep both layouts** (in-repository children by default, clones allowed): adopt and detach would keep working without git subtree, but `rkt` would keep every branch of the clone machinery for a case no tree had.
- **Git submodules**: rejected in ADR-0002 for the same reasons as then.

## Consequences

- Access can no longer differ between inquiries of one tree: material with other access rights lives in its own repository, outside the tree, as a library does.
- Kit 3.0.0 drops the old layout: a tree on 2.x migrates once (subtree add each child, remove the children's copies of the shared files, convert their findings and phases tables).
- One `rkt check` covers the whole tree; `--tree` is gone.
