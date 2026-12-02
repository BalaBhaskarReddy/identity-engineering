// Mermaid -> data for the HTML edition (Identity Engineering).
//
// Parses every ```mermaid block in chapters/**/*.md with Mermaid's own parser, lays out flowcharts with
// dagre (the layout engine Mermaid itself uses), and writes figures/src/mermaid_figs.json. The Python
// renderer mmdfigs.py turns that JSON into interactive figures in the book's style and inserts the
// <!-- html-figure: chNN-mmd-K --> directives. The JSON is committed, so mmdfigs.py runs without Node.
//
// Requirements (outside the repository):  mkdir -p /tmp/mmd && cd /tmp/mmd && npm i mermaid jsdom
// Run:   MMD_NODE_MODULES=/tmp/mmd/node_modules node publication/html/figures/src/mmd_extract.mjs
// Per-figure layout options: figures/src/mmd_layout.json  { "ch03-mmd-1": {"rankdir": "TB", "wrap": 150, ...} }
import fs from "fs";
import path from "path";
import crypto from "crypto";
import { fileURLToPath, pathToFileURL } from "url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "../../../..");
const NM = process.env.MMD_NODE_MODULES || "/tmp/mmd/node_modules";
const imp = (p) => import(pathToFileURL(path.join(NM, p)).href);

const { JSDOM } = await imp("jsdom/lib/api.js");
const dom = new JSDOM("<!DOCTYPE html><body></body>", { pretendToBeVisual: true });
globalThis.window = dom.window; globalThis.document = dom.window.document;
try { globalThis.navigator = dom.window.navigator; } catch (e) { /* read-only in newer Node */ }
globalThis.DOMParser = dom.window.DOMParser; globalThis.Element = dom.window.Element; globalThis.HTMLElement = dom.window.HTMLElement;
const mermaid = (await imp("mermaid/dist/mermaid.core.mjs")).default;
mermaid.initialize({ startOnLoad: false });
const dagre = await imp("dagre-d3-es/src/dagre/index.js");
const { Graph } = await imp("dagre-d3-es/src/graphlib/index.js");

const OVR = fs.existsSync(path.join(HERE, "mmd_layout.json")) ? JSON.parse(fs.readFileSync(path.join(HERE, "mmd_layout.json"), "utf8")) : {};

// ---- text measurement (conservative estimate for IBM Plex Sans / Inter) ----
function cw(c) {
  if (" ilj.,:;'|!()[]".includes(c)) return 0.3;
  if ("frt-/".includes(c)) return 0.38;
  if ("mwMW".includes(c)) return 0.86;
  if (/[A-Z]/.test(c)) return 0.66;
  if (/[0-9]/.test(c)) return 0.58;
  return 0.55;
}
export function textWidth(s, size, bold) { let w = 0; for (const c of s) w += cw(c); return w * size * (bold ? 1.06 : 1); }
function wrap(s, maxW, size, bold) {
  const out = [];
  for (const para of s.split("\n")) {
    let line = "";
    for (const word of para.split(/\s+/).filter(Boolean)) {
      const t = line ? line + " " + word : word;
      if (line && textWidth(t, size, bold) > maxW) { out.push(line); line = word; } else line = t;
    }
    out.push(line);
  }
  return out;
}
function clean(t) {
  return String(t || "").replace(/ﬂ°°(\d+)¶ß/g, (m, n) => String.fromCharCode(+n))
    .replace(/ﬂ°(\w+)¶ß/g, (m, n) => ({ quot: '"', amp: "&", lt: "<", gt: ">", nbsp: " " }[n] || m)).replace(/<br\s*\/?>/gi, "\n").replace(/#quot;/g, '"').replace(/#amp;/g, "&").replace(/#lt;/g, "<")
    .replace(/#gt;/g, ">").replace(/#(\d+);/g, (m, n) => String.fromCharCode(+n)).replace(/&quot;/g, '"').replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").trim();
}

// ---- flowchart layout ----
const FS = 12.5, LS = 11;
function layoutFlow(name, db, o) {
  const dir = (o.rankdir || db.getDirection() || "TB").replace("TD", "TB");
  const verts = [...db.getVertices().values()];
  const subs = db.getSubGraphs();
  const subIds = new Set(subs.map((s) => s.id));
  const wrapW = o.wrap || (dir === "LR" || dir === "RL" ? 150 : 170);
  const g = new Graph({ compound: true, multigraph: true });
  g.setGraph({ rankdir: dir, nodesep: o.nodesep ?? 28, ranksep: o.ranksep ?? (dir === "LR" ? 56 : 44), edgesep: 14, marginx: 12, marginy: 12 });
  g.setDefaultEdgeLabel(() => ({}));
  const nodes = {};
  for (const v of verts) {
    if (subIds.has(v.id)) continue;
    const text = clean(v.text || v.id);
    const lines = wrap(text, (o.wraps && o.wraps[v.id]) || wrapW, FS, false);
    let w = Math.max(...lines.map((l) => textWidth(l, FS))) + 24, h = lines.length * 16 + 16;
    const shape = v.type || "square";
    if (shape === "diamond") { w = w + 34; h = h + 26; }
    if (shape === "circle" || shape === "doublecircle") { w = h = Math.max(w, h); }
    if (shape === "lean_right" || shape === "lean_left" || shape === "trapezoid" || shape === "inv_trapezoid") w += 18;
    w = Math.max(w, 64);
    nodes[v.id] = { id: v.id, lines, shape, classes: v.classes || [], w: Math.round(w), h: Math.round(h) };
    g.setNode(v.id, { width: w, height: h });
  }
  for (const s of subs) {
    g.setNode(s.id, { label: clean(s.title), clusterLabelPos: "top", paddingTop: 26 });
  }
  // subgraph membership: innermost wins (Mermaid lists nested subgraph ids in a parent's nodes)
  const parent = {};
  for (const s of subs) for (const n of s.nodes) if (!parent[n] || subs.find((x) => x.id === parent[n]).nodes.includes(s.id)) parent[n] = s.id;
  for (const [n, p] of Object.entries(parent)) if (g.hasNode(n)) g.setParent(n, p);
  const firstLeaf = (sid) => { const s = subs.find((x) => x.id === sid); for (const n of s.nodes) { if (!subIds.has(n)) return n; const r = firstLeaf(n); if (r) return r; } return null; };
  const edges = [];
  db.getEdges().forEach((e, i) => {
    let v = e.start, w = e.end; const txt = clean(e.text);
    const vs = subIds.has(v) ? firstLeaf(v) : v, ws = subIds.has(w) ? firstLeaf(w) : w;
    const lines = txt ? wrap(txt, o.edgeWrap || 130, LS, false) : [];
    const lw = lines.length ? Math.max(...lines.map((l) => textWidth(l, LS))) + 8 : 0;
    g.setEdge(vs, ws, { width: lw, height: lines.length * 13 + (lines.length ? 4 : 0), labelpos: "c", minlen: e.length || 1 }, "e" + i);
    edges.push({ id: "e" + i, from: e.start, to: e.end, v: vs, w: ws, lines, stroke: e.stroke || "normal", type: e.type || "arrow_point" });
  });
  dagre.layout(g);
  for (const id of Object.keys(nodes)) { const n = g.node(id); nodes[id].x = Math.round(n.x); nodes[id].y = Math.round(n.y); nodes[id].parent = parent[id] || null; }
  const groups = subs.map((s) => { const n = g.node(s.id); return { id: s.id, title: clean(s.title), x: Math.round(n.x - n.width / 2), y: Math.round(n.y - n.height / 2), w: Math.round(n.width), h: Math.round(n.height), parent: parent[s.id] || null }; });
  for (const e of edges) {
    const d = g.edge(e.v, e.w, e.id);
    e.points = d.points.map((p) => [Math.round(p.x), Math.round(p.y)]);
    if (e.lines.length) e.label = [Math.round(d.x), Math.round(d.y)];
  }
  const gr = g.graph();
  return { dir, nodes: Object.values(nodes), groups, edges, width: Math.round(gr.width), height: Math.round(gr.height) };
}

// ---- sequence extraction (layout is done in Python) ----
const LT = { 0: "solid", 1: "dotted", 3: "solid-x", 4: "dotted-x", 5: "solid-open", 6: "dotted-open", 24: "solid-point", 25: "dotted-point", 33: "bidir", 34: "bidir-dotted" };
function seqData(db) {
  const actors = [...db.getActors().values()].map((a) => ({ id: a.name, label: clean(a.description || a.name), type: a.type }));
  const items = []; let autonumber = false;
  for (const m of db.getMessages()) {
    const t = m.type;
    if (t === 26) { autonumber = true; continue; }
    if (LT[t] !== undefined) items.push({ kind: "msg", arrow: LT[t], from: m.from, to: m.to, text: clean(m.message) });
    else if (t === 2) items.push({ kind: "note", from: m.from, to: m.to, text: clean(m.message), placement: ["left", "right", "over"][m.placement] || "over" });
    else if ([10, 12, 15, 19, 22, 27, 30, 32].includes(t)) items.push({ kind: "start", block: { 10: "loop", 12: "alt", 15: "opt", 19: "par", 22: "rect", 27: "critical", 30: "break", 32: "par" }[t], text: clean(typeof m.message === "string" ? m.message : "") });
    else if ([13, 20, 28].includes(t)) items.push({ kind: "else", text: clean(typeof m.message === "string" ? m.message : "") });
    else if ([11, 14, 16, 21, 23, 29, 31].includes(t)) items.push({ kind: "end" });
    else if (t === 17 || t === 18) items.push({ kind: t === 17 ? "activate" : "deactivate", actor: m.from });
  }
  return { actors, items, autonumber };
}

// ---- scan chapters ----
function* chapterFiles(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) yield* chapterFiles(p);
    else if (/^(ch\d+[a-z]?|app[a-z])-.*\.md$/.test(e.name) && !e.name.endsWith("-review.md")) yield p;
  }
}
const out = [];
// Chapters, plus generated appendices named app<letter>-*.md (e.g. Appendix A, from ENTERPRISE_ONE.md).
const sources = [...chapterFiles(path.join(ROOT, "chapters")), ...chapterFiles(path.join(ROOT, "appendices"))].sort();
for (const file of sources) {
  const txt = fs.readFileSync(file, "utf8");
  const ch = path.basename(file).match(/^(ch\d+[a-z]?|app[a-z])-/)[1];
  const re = /```mermaid\n([\s\S]*?)```(\s*\n<!-- html-figure: ([\w-]+) -->)?/g; let m, k = 0;
  while ((m = re.exec(txt))) {
    k++;
    const src = m[1], name = `${ch}-mmd-${k}`;
    const existing = m[3] && m[3] !== name ? m[3] : null;
    const after = txt.slice(m.index + m[0].length).replace(/^\s+/, "");
    const cap = (after.match(/^\*(Figure [\dA-Z]+\.\d+) — ([^\n]*)\*/) || []);
    const rec = { name, file: path.relative(ROOT, file), chapter: ch, k, existing, figure: cap[1] || null, caption: cap[2] || null,
      hash: crypto.createHash("sha1").update(src).digest("hex").slice(0, 12) };
    if (existing) { out.push(rec); continue; }
    const d = await mermaid.mermaidAPI.getDiagramFromText(src);
    rec.type = d.type;
    const o = OVR[name] || {};
    if (d.type.startsWith("flowchart")) rec.flow = layoutFlow(name, d.db, o);
    else if (d.type === "sequence") rec.seq = seqData(d.db);
    out.push(rec);
  }
}
fs.writeFileSync(path.join(HERE, "mermaid_figs.json"), JSON.stringify(out, null, 1));
console.log(`mermaid blocks: ${out.length}; with existing figures: ${out.filter((r) => r.existing).length}; ` +
  Object.entries(out.reduce((a, r) => { const t = r.existing ? "existing" : r.type; a[t] = (a[t] || 0) + 1; return a; }, {})).map(([t, n]) => `${t}=${n}`).join(" "));
