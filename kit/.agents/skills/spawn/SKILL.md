---
name: spawn
description: Spawn a sub-inquiry for part of an inquiry's question. Use when the user asks to zoom in, split off, or open a sub-inquiry, or takes on an open sub-question.
---

# Spawn a sub-inquiry

The parent is the inquiry whose question this one splits; the child becomes the folder `inquiries/<name>/` in it, in the same repository.

1. **The part.** Agree with the user on the sub-question: one part of the parent's question, ideally one of its `open` sub-questions (`inquiry.yaml`), and on a short name (`burst-fdm`: lowercase words joined by dashes). It must not overlap a child's question; if it does, it belongs in that child.
2. **The folder.** From the parent's folder: `rkt init inquiries/<name> --question "<the sub-question>"`. It writes only the child's own files; the kit, rules and resources stay at the root.
3. **Rules.** In the child's `inquiry.yaml`, `rule_packs` lists at least the parent's.
4. **Route.** In the parent: remove the sub-question from `open` in `inquiry.yaml`, and under `## Sub-inquiries` in `docs/wiki/index.md` replace its open line with the child's route: `- [<name>](../../inquiries/<name>/docs/wiki/index.md): <question>. Active. Dive here for: <topics, quantities, methods>.`
5. **Start it.** In the child, follow `start-inquiry`: its interview starts from the parent's question, and its alignment shows what it inherits.
6. **Check and commit.** `rkt check` passes, `rkt map` rebuilds the map, then one commit: `Spawn <name>`.

Done when `inquiries/<name>/` holds the child's question and rules, the parent routes to it and no longer lists it as open, and `rkt check` passes.
