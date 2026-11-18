# Knowledge tree

<!-- One or two lines: the root question and its scope, as in inquiry.yaml. Written when the tree starts. -->

This repository is a **knowledge tree**: a tree of **inquiries**, each owning one question at any breadth. The root inquiry is this folder; each sub-inquiry is a folder `inquiries/<name>/` below its parent, all in this one repository. Start from `docs/wiki/index.md`. Terms are in `GLOSSARY.md`, the question, rules and phases in `PLAN.md`, decisions in `docs/adr/`.

Sessions start here, at the root. To work in a sub-inquiry, the user names it ("work in `inquiries/<name>`"): its folder is then *the inquiry* for every rule and skill below, and its parent is `../..`.

## The knowledge tree

- **Decompose.** A broad question is answered by sub-inquiries plus the inquiry's own synthesis. An inquiry runs its own phases only for work no child owns (integration, cross-cutting comparison); a phase whose question fits under one child's belongs in that child.
- **Down**, a child receives its question and the constraints its parent holds: the core rules as tightened in `PLAN.md`, the rule packs, pinned libraries. It may tighten them, never loosen them. It reads its ancestors' notes by link.
- **Up**, a child gives findings, and nothing else, through `publish-finding`. A parent's findings speak its question's terms and cite a child's finding as `sub-inquiry` evidence. Detail stays at the level it belongs to.
- **Routing.** Each inquiry's `docs/wiki/index.md` has a `## Sub-inquiries` section: each child with its question, status and what to dive there for; then the sub-questions still open (listed too in `inquiry.yaml`'s `open`); then what is out of scope and why. Asked a question broader than one note, read the index, pick a route, descend, repeat. Search across the tree only when no route matches.
- **The map.** `rkt map` writes the whole tree as one web page, `build/map.html`: questions, phases, findings by status, open sub-questions. Rebuild it after `publish-finding` or `spawn`.
- **Grow the tree** with `spawn`. An existing repository joins as a sub-inquiry with `git subtree add --prefix inquiries/<name> <url> main`; a sub-inquiry leaves with `git subtree split --prefix inquiries/<name>`.

## Layout

The root holds what the whole tree shares; every inquiry, the root included, holds its own work.

- **Shared, at the root:** this file, `.agents/skills/`, `.claude/`, `rules/` (the rule packs), `references.bib` and `resources.yaml` (the resource manifest, below), `resources/` (the link to the resource pool, outside git and read-only; extract PDF text with `pdftotext`, or `pypdf` through uv), `docs/findings/finding-format.md`, `docs/adr/`.
- **`inquiry.yaml`**: the question and the open sub-questions; at the root also the Zotero collection and the kit version. Tools read it; prose lives in the index.
- **`PLAN.md`**: the question, the claim type, the rules as adjusted (with why), the rule packs, the protocol, the phases with their level, budget and status, the deviations.
- **`docs/`**: `wiki/` (the memory, below), `findings/` (one note per finding). `GLOSSARY.md`: the inquiry's own terms; an ancestor's glossary holds the terms they share.
- **`phases/NN-slug/`**: one folder per phase, `NN` two digits (`03-mesh-convergence`), with its code and `config.yaml` (`type: explore | confirm`, `consolidation:`). Shared code beside it. Runs go to `runs/NN-slug/<run>/`, outside git, with the commit and the configuration written beside each output.
- Only sources are committed: runs, figures that a script makes, caches and `build/` stay out. A library changes only in its own repository: a merge request to it, then a pin bump here, logged as a deviation.

## Core rules

Every inquiry follows these. **Fixed** rules are never set aside. **Adjustable** ones may be, for this inquiry and its children, with the reason in `PLAN.md`'s Rules section. The rule packs `PLAN.md` selects add to them.

*Planning*

1. **Explore or confirm** (adjustable). Each phase is one or the other. A confirm phase fixes its protocol in `PLAN.md` before its first run: the question, the method, the analysis (metric, comparison, how the uncertainty is computed), the sample size or stopping rule, and the result that would refute the claim. Deviations are logged. Only a confirm phase gives `confirmed`.
2. **Grounded knowledge per token** (adjustable). Each phase declares a consolidation level and a rough budget (tokens, counted runs) in `PLAN.md` and its `config.yaml`, and its note reports what it spent. The next level is reached by a later phase, never by default.
   - `scout` (default for explore): the fastest grounded answer; one known-case check; targets spot-checked; findings as `hint`, without review.
   - `build` (default for confirm): the protocol, verification tests, counted runs; findings as `hint`, without review.
   - `publish`: only to promote the hints the user names to `confirmed`; one `review-finding` reviewer for the phase's findings together, two rounds at most; what is not upheld stays `hint`.

*Evidence*

3. **Verification before results** (adjustable). A method is checked on a case with a known answer (analytical solution, published value, manufactured solution, control) before it produces a new result.
4. **Every number traces** (fixed): to a run (commit and configuration beside its output), a derivation, or a page of a source. Every number in a note has its unit.
5. **No selection on the reported metric** (adjustable). Settings are chosen on a case separate from the one evaluated.
6. **Uncertainty with every headline number** (adjustable): an estimate with its interval, from whichever applies (seeds, noise, discretisation, sampling). A p-value or "significant" is never the claim alone.
7. **A competent baseline** (adjustable). A comparison is against the strongest competing method, tuned with the same budget as the proposed one; both budgets are stated.

*Claims*

8. **Source claims are grounded, inferences are marked** (fixed). A claim from a source cites it with its page (`[@key, p. 7]`) and was checked against the passage. Your own inference is labelled as such. A reference enters only by its identifier, through `refs add`.
9. **A claim states its scope** (adjustable): the conditions it was shown under; nothing extrapolates beyond them without a label. A claim about the physical world rests on validation evidence (a measurement), or says it holds for the model only.
10. **Negative results and the denominator are published** (fixed). A finding states how many variants, analyses or runs were tried to reach it, and the phase note lists them. Negative findings go up the tree like the others.

*The tree*

11. **The tree never strengthens a claim** (fixed). A finding is at most as strong as the weakest `sub-inquiry` evidence it rests on; a synthesis of hints is a hint.
12. **The human confirms** (fixed). The user approves a confirm protocol before its first run, and each promotion to `confirmed`, after a blind `review-finding`. Never certify your own work.

## When a request would break a rule

Say so before acting: name the rule, the bias it guards against, whether that bias matters here, and the way to do the task within the rule. Then the user decides. Overriding an adjustable rule is logged in `PLAN.md` as a deviation; a fixed rule is not overridden. Asked why a rule exists, answer the same way.

## A phase

1. **Prior work.** Before planning a phase, read what the tree already knows: this inquiry's findings, the parent's (`../../docs/findings/index.md`), and the children's routes. A retracted finding is a dead end, a hint a lead to confirm, a confirmed finding a starting point.
2. **Plan.** Add the phase to `PLAN.md`: its question, type, level and budget. A confirm phase writes its protocol, the user approves it, then it is frozen (with the rigour pack: its hash in `config.yaml`).
3. **Verify, then run.** Check the method on a known case (rule 3), then run. Write the phase note `docs/wiki/phases/NN-slug.md` as the phase goes: what was asked, what was tried (all of it), what happened, negative results included.
4. **Publish.** At the end of the phase, follow `publish-finding`: the findings go into `docs/findings/`, and the ones that answer the parent's question up to the parent. The phase's Status in `PLAN.md` becomes `done`.

## Findings

A finding is one note in `docs/findings/`, written by `publish-finding`. Its status is `hint`, `confirmed`, `retracted` or `superseded`; each evidence item has a kind (`run`, `derivation`, `reproduction`, `source`, `measurement`, `legacy`, `sub-inquiry`) with the fields the root's `docs/findings/finding-format.md` gives it. A status changes only through `publish-finding`.

## The wiki

The wiki is the inquiry's memory, read by the user in Obsidian and by you. Before answering a question about the inquiry, read `docs/wiki/index.md` and the notes it links, and cite the notes you used.

- **Links** are relative Markdown links, `[sphere](../concepts/sphere.md)`, never `[[wikilinks]]`. They go to this inquiry, its parent or a child; a sibling's or a cousin's note is reached through their common ancestor.
- **Indexes.** `docs/wiki/index.md` is the entry. Every notes folder has an `index.md`, one line per note. Every note is reachable from the entry.
- **Parsimony.** One note per source or concept. A note states what this inquiry uses or rejects from its subject, with a pointer to where it is used. A digest is a selection, never a full summary.
- **Shared knowledge lives at the lowest common ancestor.** When a source or concept digested in one branch is needed by another, it moves up (`update-wiki`), and each branch keeps only what it takes from it.

Keep the wiki current as part of the work, in the same turn:

- **New resource** in `references.bib` or `resources.yaml`, or newly in `resources/` → follow `.agents/skills/digest-source/SKILL.md`. A document an ancestor has digested gets no second digest: link it, and state what this inquiry takes.
- **Change** that adds a method, changes a result, or contradicts a note → follow `.agents/skills/update-wiki/SKILL.md`.

`rkt check` verifies the links, indexes, routes, findings, phases and citations of the whole tree; run it before committing a change to `docs/` or `PLAN.md`, and fix what it reports.

## Resources

One manifest for the whole tree, at the root.

- **`references.bib`** lists every document (cite as `[@citekey]` from any inquiry); **`resources.yaml`** every code resource at a pinned commit and dataset with its sha256. `rkt fetch` brings what they list into `resources/` and prints what is still missing.
- **BibTeX comes only from `rkt refs`.** Add a reference with `rkt refs add <DOI | arXiv id | URL>`; it prints the citekey. With a Zotero collection in the root's `inquiry.yaml`, the reference is filed there and the `.bib` regenerated (`rkt refs pull` after editing in Zotero); a thesis, report or slides is added by the user in Zotero. Without one, `refs add` writes the entry itself.

## Working efficiently

- Before building an optional instrument (a digitiser, a diagnostics run, a sweep), name the claim it serves and build the cheapest one that answers it.
- Delegate well-scoped work to subagents on a smaller model: reviews against a checklist, searches, figure reading, `rkt check` fixes, wiki edits from a given diff. Keep derivations, method and protocol design, and the reading of results in the main session.
- Keep the context small: tool output near 50 lines at most (longer output goes to a file, then is searched), images cropped and read once, scripts that print summaries.

## Skills

In `.agents/skills/` (`.claude/skills` links to it). You reach for these yourself: `start-inquiry`, `digest-source`, `update-wiki`, `publish-finding`, `review-finding`, `spawn`. The user types `ask-tree` (what to do next, why a rule, upgrading the kit). They lean on [Matt Pocock's skills](https://github.com/mattpocock/skills), declared in `.claude/settings.json`, where they name them (`grilling`, `domain-modeling`, `tdd`).
