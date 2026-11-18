"""`rkt map`: the tree as one self-contained web page, generated from its files.

Each inquiry shows its question, its phases (from `PLAN.md`'s Phases table), its findings
(from their front matter and title) and its open sub-questions (from `inquiry.yaml`). Nothing
is typed into the page: it is rebuilt from the tree, and holds no prose of its own.
"""

import json
import re
import urllib.parse
from pathlib import Path

from rkt import check, protocol
from rkt import inquiry as inquiries
from rkt.git import GitError, git

DEFAULT = Path("build/map.html")
_TITLE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)


def _finding(path: Path, root: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    data = check._front_matter(text) or {}
    body = text.split("\n---", 1)[1] if text.startswith("---\n") and "\n---" in text[4:] else text
    title = _TITLE.search(body)
    tried = data.get("tried")
    return {
        "slug": path.stem,
        "title": title[1] if title else path.stem.replace("-", " "),
        "status": str(data.get("status") or "unknown"),
        "tried": tried if isinstance(tried, int) else None,
        "negative": data.get("negative") is True,
        "path": path.relative_to(root).as_posix(),
    }


def _phases(folder: Path) -> list[dict]:
    plan = folder / protocol.PLAN
    if not plan.is_file():
        return []
    return [
        {
            "phase": row.get("phase", ""),
            "type": row.get("type", ""),
            "level": row.get("level", ""),
            "status": check.phase_status(row),
            "question": row.get("question", ""),
        }
        for row in check.phase_table(plan.read_text(encoding="utf-8"))
    ]


def collect(member: inquiries.Inquiry, root: Path) -> dict:
    """One inquiry and everything below it, as the page reads it."""
    findings_folder = member.path / check.FINDINGS
    notes = sorted(findings_folder.glob("*.md")) if findings_folder.is_dir() else []
    relative = member.path.relative_to(root).as_posix()
    prefix = "" if relative == "." else f"{relative}/"
    return {
        "name": member.name,
        "path": prefix.rstrip("/") or ".",
        "question": member.question,
        "index": f"{prefix}{check.ENTRY}",
        "plan": f"{prefix}{protocol.PLAN}",
        "phases": _phases(member.path),
        "findings": [_finding(note, root) for note in notes if note.name not in check.NOT_FINDINGS],
        "open": [{"question": item.question, "note": item.note} for item in member.open],
        "children": [
            collect(inquiries.load(child, f"{member.label}/{child.name}"), root)
            for child in member.children
        ],
    }


def forge(root: Path) -> str | None:
    """The web address of a file of the tree, with `{path}` for the file: the forge page of
    `origin` on the current branch, or None without one.
    """
    try:
        url = git("remote", "get-url", "origin", cwd=root).strip()
        branch = git("rev-parse", "--abbrev-ref", "HEAD", cwd=root).strip()
    except GitError:
        return None
    if match := re.fullmatch(r"(?:ssh://)?git@([^:/]+)[:/](.+?)(?:\.git)?/?", url):
        url = f"https://{match[1]}/{match[2]}"
    url = url.removesuffix(".git").rstrip("/")
    if not url.startswith(("https://", "http://")):
        return None
    blob = "/-/blob/" if "gitlab" in urllib.parse.urlparse(url).netloc else "/blob/"
    return f"{url}{blob}{urllib.parse.quote(branch)}/{{path}}"


def page(tree: dict, root: Path, web: str | None) -> str:
    data = {
        "tree": tree,
        "forge": web,
        "local": root.resolve().as_posix(),
    }
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return _HTML.replace("__DATA__", payload).replace("__TITLE__", _escape(tree["name"]))


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build(start: Path, output: Path | None = None) -> tuple[list[str], bool]:
    """Write the map of the tree holding `start`; returns the report lines and success."""
    root = inquiries.root(start)
    top = inquiries.load(root)
    target = output if output is not None else root / DEFAULT
    if not target.is_absolute():
        target = Path.cwd() / target
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page(collect(top, root), root, forge(root)), encoding="utf-8")
    members = inquiries.tree(top)
    findings = sum(
        len([n for n in (m.path / check.FINDINGS).glob("*.md") if n.name not in check.NOT_FINDINGS])
        for m in members
    )
    return [f"{top.label}: map of {len(members)} inquiries and {findings} findings in {target}"], True


_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ · knowledge tree</title>
<style>
:root {
  --bg: #f7f8fa; --panel: #ffffff; --ink: #1d2733; --muted: #5b6b78; --line: #c9d2da;
  --card: #ffffff; --card-edge: #b8c4ce; --accent: #1d6fa5;
  --hint: #d99a1e; --confirmed: #2e8b57; --retracted: #9aa5ae; --superseded: #b3a6c9;
  --open: #8a97a3; --done: #2e8b57; --running: #1d6fa5; --planned: #b8c4ce; --skipped: #d6dbe0;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #12171c; --panel: #1a2128; --ink: #e3e9ee; --muted: #9aa8b4; --line: #3a4652;
    --card: #1e262e; --card-edge: #46535f; --accent: #5fb0e6;
    --hint: #e6ad3c; --confirmed: #4fbf80; --retracted: #6d7882; --superseded: #8f84a8;
    --open: #6d7a86; --done: #4fbf80; --running: #5fb0e6; --planned: #46535f; --skipped: #2f3943;
  }
}
* { box-sizing: border-box; }
html, body { margin: 0; height: 100%; background: var(--bg); color: var(--ink);
  font: 14px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif; }
header { display: flex; gap: 12px; align-items: center; padding: 10px 16px;
  border-bottom: 1px solid var(--line); flex-wrap: wrap; }
header h1 { font-size: 16px; margin: 0 12px 0 0; }
header .grow { flex: 1; }
button, select { font: inherit; color: var(--ink); background: var(--panel);
  border: 1px solid var(--line); border-radius: 6px; padding: 4px 10px; cursor: pointer; }
button[aria-pressed="true"] { border-color: var(--accent); color: var(--accent); }
main { display: flex; height: calc(100% - 50px); }
#view { flex: 1; position: relative; overflow: hidden; }
svg { width: 100%; height: 100%; cursor: grab; display: block; }
svg.dragging { cursor: grabbing; }
#outline { flex: 1; overflow: auto; padding: 16px; display: none; }
aside { width: 380px; max-width: 45%; overflow: auto; border-left: 1px solid var(--line);
  background: var(--panel); padding: 16px; }
aside h2 { font-size: 15px; margin: 0 0 6px; }
aside h3 { font-size: 13px; margin: 16px 0 6px; color: var(--muted); text-transform: uppercase;
  letter-spacing: .04em; }
aside ul { list-style: none; padding: 0; margin: 0; }
aside li { padding: 5px 0; border-bottom: 1px solid var(--line); }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 6px;
  vertical-align: 1px; }
.tag { font-size: 11px; color: var(--muted); }
.neg { font-size: 11px; border: 1px solid var(--muted); border-radius: 4px; padding: 0 4px;
  margin-left: 4px; color: var(--muted); }
.legend { display: flex; gap: 10px; font-size: 12px; color: var(--muted); flex-wrap: wrap; }
.node rect.card { fill: var(--card); stroke: var(--card-edge); stroke-width: 1.2; }
.node.selected rect.card { stroke: var(--accent); stroke-width: 2.4; }
.node.open rect.card { fill: none; stroke: var(--open); stroke-dasharray: 5 4; }
.node text { fill: var(--ink); font-size: 13px; }
.node text.name { font-weight: 600; font-size: 13.5px; }
.node text.meta { fill: var(--muted); font-size: 11.5px; }
.node .toggle { fill: var(--panel); stroke: var(--card-edge); }
.node .toggle-sign { fill: var(--muted); font-size: 14px; font-weight: 700; }
.link { fill: none; stroke: var(--line); stroke-width: 1.5; }
details { margin: 4px 0 4px 14px; }
details > summary { cursor: pointer; padding: 4px 0; }
.q { color: var(--muted); }
@media (max-width: 760px) { aside { display: none; } }
</style>
</head>
<body>
<header>
  <h1 id="title"></h1>
  <button id="mode-map" aria-pressed="true">Map</button>
  <button id="mode-outline" aria-pressed="false">Outline</button>
  <button id="expand">Expand all</button>
  <button id="fit">Fit</button>
  <span class="grow"></span>
  <span class="legend" id="legend"></span>
  <label class="tag">Links <select id="links"></select></label>
</header>
<main>
  <div id="view"><svg id="svg"><g id="stage"></g></svg></div>
  <div id="outline"></div>
  <aside id="panel"></aside>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById("data").textContent);
const STATUS = ["confirmed", "hint", "superseded", "retracted"];
const css = name => getComputedStyle(document.documentElement).getPropertyValue("--" + name).trim();
const store = (key, value) => { try { value === undefined ? null : localStorage.setItem(key, value); return localStorage.getItem(key); } catch (e) { return value ?? null; } };

// Links: the forge page, or the file on this machine through Obsidian.
const linkModes = [];
if (DATA.forge) linkModes.push(["forge", "Forge"]);
linkModes.push(["obsidian", "Obsidian"]);
const select = document.getElementById("links");
for (const [value, label] of linkModes) select.add(new Option(label, value));
select.value = store("rkt-map-links") || linkModes[0][0];
if (!linkModes.some(m => m[0] === select.value)) select.value = linkModes[0][0];
select.onchange = () => { store("rkt-map-links", select.value); show(selected); renderOutline(); };
function href(path) {
  if (select.value === "forge") return DATA.forge.replace("{path}", path.split("/").map(encodeURIComponent).join("/"));
  return "obsidian://open?path=" + encodeURIComponent(DATA.local + "/" + path);
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const link = (path, text) => `<a href="${esc(href(path))}" target="_blank" rel="noopener">${esc(text)}</a>`;

// The tree: inquiries, and the open sub-questions as dashed leaves.
let uid = 0;
function prepare(node, depth) {
  node.id = ++uid; node.depth = depth; node.kind = "inquiry";
  node.collapsed = depth >= 1;
  node.kids = node.children.map(child => prepare(child, depth + 1));
  for (const item of node.open) node.kids.push({id: ++uid, kind: "open", depth: depth + 1, question: item.question, note: item.note, kids: [], parentNode: node});
  node.kids.forEach(k => k.parentNode = node);
  return node;
}
const ROOT = prepare(DATA.tree, 0);
ROOT.collapsed = false;
document.getElementById("title").textContent = DATA.tree.name;
document.title = DATA.tree.name + " · knowledge tree";

function counts(node) {
  const c = {}; for (const f of node.findings) c[f.status] = (c[f.status] || 0) + 1;
  return c;
}
function total(node) {  // findings in this inquiry and below
  let n = node.findings ? node.findings.length : 0;
  for (const k of node.kids) if (k.kind === "inquiry") n += total(k);
  return n;
}
function wrap(text, width, lines) {
  const words = text.split(/\s+/); const out = []; let line = "";
  for (const w of words) {
    if ((line + " " + w).trim().length > width) { out.push(line.trim()); line = w; } else line += " " + w;
  }
  if (line.trim()) out.push(line.trim());
  if (out.length > lines) { out.length = lines; out[lines - 1] = out[lines - 1].replace(/\s*\S*$/, "") + " …"; }
  return out;
}

// Legend.
document.getElementById("legend").innerHTML = STATUS.map(s => `<span><span class="dot" style="background:var(--${s})"></span>${s}</span>`).join("")
  + `<span><span class="dot" style="background:none;border:1px dashed var(--open)"></span>open</span>`;

// Layout: depth to the right, leaves stacked.
const W = 320, GAP_X = 70, GAP_Y = 18;
function measure(node) {
  if (node.kind === "open") { node.lines = wrap(node.question, 44, 3); node.h = 22 + node.lines.length * 17; return; }
  node.lines = wrap(node.question || "(no question yet)", 44, 4);
  node.h = 36 + node.lines.length * 17 + 40;
}
function visible(node) { return node.collapsed ? [] : node.kids; }
function layout(node, y) {
  measure(node); node.x = node.depth * (W + GAP_X);
  const kids = visible(node);
  if (!kids.length) { node.y = y; return y + node.h + GAP_Y; }
  let next = y; for (const k of kids) next = layout(k, next);
  const first = kids[0], last = kids[kids.length - 1];
  node.y = Math.max(y, (first.y + last.y + last.h) / 2 - node.h / 2);
  return Math.max(next, node.y + node.h + GAP_Y);
}

// Drawing.
const svg = document.getElementById("svg"), stage = document.getElementById("stage");
const NS = "http://www.w3.org/2000/svg";
const el = (name, attrs, parent) => { const e = document.createElementNS(NS, name); for (const k in attrs) e.setAttribute(k, attrs[k]); parent && parent.appendChild(e); return e; };
let selected = ROOT;
function draw() {
  layout(ROOT, 0); stage.innerHTML = "";
  const edges = el("g", {}, stage), nodes = el("g", {}, stage);
  (function walk(node) {
    for (const k of visible(node)) {
      const x1 = node.x + W, y1 = node.y + node.h / 2, x2 = k.x, y2 = k.y + k.h / 2, mx = (x1 + x2) / 2;
      el("path", {class: "link", d: `M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`}, edges);
      walk(k);
    }
    drawNode(node, nodes);
  })(ROOT);
}
function drawNode(node, parent) {
  const g = el("g", {class: "node" + (node.kind === "open" ? " open" : "") + (node === selected ? " selected" : ""), transform: `translate(${node.x},${node.y})`}, parent);
  el("rect", {class: "card", width: W, height: node.h, rx: 8}, g);
  if (node.kind === "open") {
    node.lines.forEach((line, i) => { const t = el("text", {x: 12, y: 20 + i * 17, class: "meta"}, g); t.textContent = (i ? "" : "Open: ") + line; });
  } else {
    const name = el("text", {x: 12, y: 22, class: "name"}, g); name.textContent = node.name;
    node.lines.forEach((line, i) => { const t = el("text", {x: 12, y: 42 + i * 17}, g); t.textContent = line; });
    const base = 42 + node.lines.length * 17 + 6;
    const done = node.phases.filter(p => p.status === "done").length;
    const c = counts(node);
    const meta = el("text", {x: 12, y: base + 12, class: "meta"}, g);
    const negatives = node.findings.filter(f => f.negative).length;
    meta.textContent = `${done}/${node.phases.length} phases done · ${node.findings.length} findings` + (negatives ? ` (${negatives} negative)` : "") + (total(node) > node.findings.length ? ` · ${total(node)} in subtree` : "");
    // The findings by status, as a bar.
    let x = 12; const width = W - 24, n = node.findings.length || 1;
    for (const s of STATUS) if (c[s]) { el("rect", {x, y: base + 20, width: Math.max(2, width * c[s] / n - 2), height: 6, rx: 3, fill: css(s)}, g); x += width * c[s] / n; }
    if (!node.findings.length) el("rect", {x: 12, y: base + 20, width, height: 6, rx: 3, fill: css("skipped")}, g);
    if (node.kids.length) {
      const t = el("g", {transform: `translate(${W - 4},${node.h / 2})`, style: "cursor:pointer"}, g);
      el("circle", {r: 10, class: "toggle"}, t);
      const s = el("text", {class: "toggle-sign", "text-anchor": "middle", y: 5}, t); s.textContent = node.collapsed ? "+" : "−";
      t.addEventListener("click", e => { e.stopPropagation(); node.collapsed = !node.collapsed; draw(); });
    }
  }
  g.addEventListener("click", () => { selected = node.kind === "open" ? node : node; show(node); draw(); });
}

// The details panel.
const panel = document.getElementById("panel");
function show(node) {
  if (!node) return;
  if (node.kind === "open") {
    panel.innerHTML = `<h2>Open sub-question</h2><p>${esc(node.question)}</p>` + (node.note ? `<p class="q">${esc(node.note)}</p>` : "")
      + `<p class="tag">Of ${esc(node.parentNode.name)}: no sub-inquiry owns it yet.</p>`;
    return;
  }
  const findings = [...node.findings].sort((a, b) => STATUS.indexOf(a.status) - STATUS.indexOf(b.status));
  panel.innerHTML = `<h2>${esc(node.name)}</h2><p>${esc(node.question || "(no question yet)")}</p>
    <p>${link(node.index, "Wiki index")} · ${link(node.plan, "Plan")}</p>
    <h3>Phases (${node.phases.length})</h3><ul>${node.phases.map(p => `<li><span class="dot" style="background:var(--${["done","running","planned","skipped"].includes(p.status) ? p.status : "planned"})"></span><b>${esc(p.phase)}</b> <span class="tag">${esc([p.type, p.level, p.status].filter(Boolean).join(" · "))}</span><br><span class="q">${esc(p.question)}</span></li>`).join("") || '<li class="tag">none yet</li>'}</ul>
    <h3>Findings (${findings.length})</h3><ul>${findings.map(f => `<li><span class="dot" style="background:var(--${STATUS.includes(f.status) ? f.status : "retracted"})"></span>${link(f.path, f.title)}${f.negative ? '<span class="neg">negative</span>' : ""}<br><span class="tag">${esc(f.status)}${f.tried ? " · tried " + f.tried : ""}</span></li>`).join("") || '<li class="tag">none yet</li>'}</ul>
    ${node.open.length ? `<h3>Open sub-questions</h3><ul>${node.open.map(o => `<li>${esc(o.question)}${o.note ? `<br><span class="tag">${esc(o.note)}</span>` : ""}</li>`).join("")}</ul>` : ""}
    ${node.children.length ? `<h3>Sub-inquiries</h3><ul>${node.kids.filter(k => k.kind === "inquiry").map(k => `<li><b>${esc(k.name)}</b> <span class="tag">${k.findings.length} findings</span><br><span class="q">${esc(k.question)}</span></li>`).join("")}</ul>` : ""}`;
}

// Pan and zoom.
let view = {x: 0, y: 0, k: 1};
const apply = () => stage.setAttribute("transform", `translate(${view.x},${view.y}) scale(${view.k})`);
function fit() {
  const box = stage.getBBox(), r = svg.getBoundingClientRect(); if (!box.width) return;
  const k = Math.min(1.2, Math.min(r.width / (box.width + 60), r.height / (box.height + 60)));
  view = {k, x: (r.width - box.width * k) / 2 - box.x * k, y: (r.height - box.height * k) / 2 - box.y * k}; apply();
}
svg.addEventListener("wheel", e => {
  e.preventDefault(); const r = svg.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
  const k = Math.min(3, Math.max(0.15, view.k * Math.exp(-e.deltaY * 0.0015)));
  view.x = mx - (mx - view.x) * k / view.k; view.y = my - (my - view.y) * k / view.k; view.k = k; apply();
}, {passive: false});
let drag = null;
svg.addEventListener("pointerdown", e => { if (e.target.closest(".node")) return; drag = {x: e.clientX - view.x, y: e.clientY - view.y}; svg.classList.add("dragging"); svg.setPointerCapture(e.pointerId); });
svg.addEventListener("pointermove", e => { if (drag) { view.x = e.clientX - drag.x; view.y = e.clientY - drag.y; apply(); } });
svg.addEventListener("pointerup", () => { drag = null; svg.classList.remove("dragging"); });

// The outline: the same tree as nested lists, for reading long questions.
const outline = document.getElementById("outline");
function renderOutline() {
  const item = node => {
    if (node.kind === "open") return `<details><summary class="q">Open: ${esc(node.question)}</summary>${node.note ? `<p class="tag">${esc(node.note)}</p>` : ""}</details>`;
    const c = counts(node);
    const badge = STATUS.filter(s => c[s]).map(s => `<span class="dot" style="background:var(--${s})"></span>${c[s]}`).join(" ");
    return `<details ${node.depth < 1 ? "open" : ""}><summary><b>${esc(node.name)}</b> ${badge} <span class="q">${esc(node.question)}</span></summary>
      <p>${link(node.index, "Wiki index")} · ${link(node.plan, "Plan")}</p>
      <ul>${node.findings.map(f => `<li><span class="dot" style="background:var(--${STATUS.includes(f.status) ? f.status : "retracted"})"></span>${link(f.path, f.title)}${f.negative ? '<span class="neg">negative</span>' : ""}</li>`).join("")}</ul>
      ${node.kids.map(item).join("")}</details>`;
  };
  outline.innerHTML = item(ROOT);
}

// Modes and controls.
function mode(name) {
  const map = name === "map";
  document.getElementById("view").style.display = map ? "" : "none";
  outline.style.display = map ? "none" : "block";
  document.getElementById("mode-map").setAttribute("aria-pressed", map);
  document.getElementById("mode-outline").setAttribute("aria-pressed", !map);
  store("rkt-map-mode", name); if (map) fit();
}
document.getElementById("mode-map").onclick = () => mode("map");
document.getElementById("mode-outline").onclick = () => mode("outline");
document.getElementById("fit").onclick = fit;
document.getElementById("expand").onclick = () => { (function all(n) { n.collapsed = false; n.kids.forEach(all); })(ROOT); draw(); fit(); };
draw(); show(ROOT); renderOutline(); fit();
if (store("rkt-map-mode") === "outline") mode("outline");
window.addEventListener("resize", fit);
</script>
</body>
</html>
"""
