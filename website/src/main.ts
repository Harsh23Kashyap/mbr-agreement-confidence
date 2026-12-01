import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Row = [number, number, number, number, number, number];
interface Case { task_id: number; seed: number; share: number; sample: number; mbr_exec: number; avg_logprob: number }
interface Site extends StudyData {
  claims: { id: string; text: string; label: string; evidence: string[]; display_values: string[] }[];
  source: string;
  cases: Row[];
  rerun_differs_task_ids: number[];
  roc: { share: [number, number][]; avg_logprob: [number, number][] };
  saved_case: { task_id: number; seed: number };
  compare_case: { task_id: number; seed: number };
}

const DRAW_SIZE = 25; // samples per draw, fixed in PROTOCOL.md
const PREFS_KEY = "study-077-bench";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

let site: Site;
let index = new Map<string, Case>();
const pick = { a: { task_id: 0, seed: 0 }, b: { task_id: 0, seed: 0 } };
let playback: Playback | undefined;

const key = (t: number, s: number) => `${t}:${s}`;
const toCase = (r: Row): Case => ({ task_id: r[0], seed: r[1], share: r[2], sample: r[3], mbr_exec: r[4], avg_logprob: r[5] });
const count = (x: number) => Math.round(x * DRAW_SIZE);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

// Signature: one row of tick marks in groups of five; the first `marked` ticks are struck.
function tallyRow(marked: number, kind: "agree" | "pass", shown = marked): SVGElement {
  const width = DRAW_SIZE * 12 + 4 * 8;
  const root = svg("svg", { viewBox: `0 0 ${width} 40`, class: `tally ${kind}`, "aria-hidden": "true", focusable: "false" });
  for (let i = 0; i < DRAW_SIZE; i++) {
    const x = 6 + i * 12 + Math.floor(i / 5) * 8;
    const on = i < marked && i < shown;
    root.appendChild(svg("line", { x1: x, y1: 6, x2: x, y2: 34, class: on ? "tick on" : "tick" }));
    if (on) root.appendChild(svg("line", { x1: x - 4, y1: 24, x2: x + 4, y2: 16, class: "strike" }));
  }
  return root;
}

function tallyBlock(c: Case, shown?: number): HTMLElement {
  const box = el("div", { class: "tally-block" });
  const agree = count(c.share), pass = count(c.sample);
  const r1 = el("div", { class: "tally-line" });
  r1.append(el("p", { class: "tally-label" }, `Agree with the winner on the first test input: ${agree} of ${DRAW_SIZE}`), tallyRow(agree, "agree", shown ?? agree));
  const r2 = el("div", { class: "tally-line" });
  r2.append(el("p", { class: "tally-label" }, `Pass all assertions: ${pass} of ${DRAW_SIZE}`), tallyRow(pass, "pass"));
  box.append(r1, r2);
  return box;
}

function caseTitle(c: Case): string { return `MBPP task ${c.task_id}, draw ${c.seed + 1}`; }

function renderEvidence(target: HTMLElement, c: Case, shown?: number): void {
  target.replaceChildren();
  target.append(el("h3", {}, caseTitle(c)), tallyBlock(c, shown));
  const dl = el("dl", { class: "pair-list" });
  const rows: [string, string][] = [
    ["Agreement share", c.share.toFixed(2)],
    ["Winner", c.mbr_exec ? "passes all assertions" : "fails at least one assertion"],
    ["Winner's mean token log probability", c.avg_logprob.toFixed(3)],
    ["Source", `${site.source}, label: released-output replay, actual local execution`],
  ];
  for (const [k, v] of rows) dl.append(el("dt", {}, k), el("dd", {}, v));
  target.append(dl);
  if (site.rerun_differs_task_ids.includes(c.task_id)) {
    target.append(el("p", { class: "note" }, "The clean rerun did not match on this task: its agreement share or sample count differed by a small amount between runs, while the winner's pass label stayed the same."));
  }
}

function renderCompare(): void {
  const a = index.get(key(pick.a.task_id, pick.a.seed))!, b = index.get(key(pick.b.task_id, pick.b.seed))!;
  const higherShare = a.share === b.share ? "Both draws have the same agreement share" : `${a.share > b.share ? "Case A" : "Case B"} has the higher agreement share`;
  const higherLp = a.avg_logprob === b.avg_logprob ? "the same log probability" : `${a.avg_logprob > b.avg_logprob ? "case A" : "case B"} has the higher log probability`;
  const passes = `Winner A ${a.mbr_exec ? "passes" : "fails"}, winner B ${b.mbr_exec ? "passes" : "fails"}`;
  $("#compare-line").textContent = `${higherShare}; ${higherLp}. ${passes}.`;
}

function renderBench(): void {
  playback?.pause();
  const a = index.get(key(pick.a.task_id, pick.a.seed))!, b = index.get(key(pick.b.task_id, pick.b.seed))!;
  renderEvidence($("#case-a"), a);
  renderEvidence($("#case-b"), b);
  renderCompare();
  for (const side of ["a", "b"] as const) {
    $<HTMLSelectElement>(`#task-${side}`).value = String(pick[side].task_id);
    const radio = document.querySelector<HTMLInputElement>(`input[name=draw-${side}][value="${pick[side].seed}"]`);
    if (radio) radio.checked = true;
  }
  writePrefs(PREFS_KEY, pick);
  playback = new Playback(count(a.share) + 1, 120, (i) => renderEvidence($("#case-a"), a, i), (s) => { $("#playstate").textContent = s; });
}

function buildControls(): void {
  const tasks = [...new Set(site.cases.map((r) => r[0]))].sort((x, y) => x - y);
  const seeds = [...new Set(site.cases.map((r) => r[1]))].sort((x, y) => x - y);
  for (const side of ["a", "b"] as const) {
    const select = $<HTMLSelectElement>(`#task-${side}`);
    for (const t of tasks) select.append(el("option", { value: String(t) }, `Task ${t}`));
    select.addEventListener("change", () => { pick[side].task_id = Number(select.value); renderBench(); });
    const group = $(`#draws-${side}`);
    for (const s of seeds) {
      const label = el("label", { class: "draw" });
      const input = el("input", { type: "radio", name: `draw-${side}`, value: String(s), "data-draw": `${side}${s + 1}` });
      input.addEventListener("change", () => { pick[side].seed = s; renderBench(); });
      label.append(input, document.createTextNode(` Draw ${s + 1}`));
      group.append(label);
    }
  }
}

function renderChart(): void {
  const root = document.querySelector<SVGSVGElement>("#roc")!;
  [...root.querySelectorAll("g")].forEach((g) => g.remove());
  const g = svg("g", {});
  const X = (v: number) => 60 + v * 360, Y = (v: number) => 380 - v * 360;
  for (const v of [0, 0.5, 1]) {
    g.appendChild(svg("line", { x1: X(v), y1: Y(0), x2: X(v), y2: Y(1), class: "grid" }));
    g.appendChild(svg("line", { x1: X(0), y1: Y(v), x2: X(1), y2: Y(v), class: "grid" }));
    const tx = svg("text", { x: X(v), y: 400, class: "axis", "text-anchor": "middle" }); tx.textContent = String(v); g.appendChild(tx);
    const ty = svg("text", { x: 50, y: Y(v) + 4, class: "axis", "text-anchor": "end" }); ty.textContent = String(v); g.appendChild(ty);
  }
  const xl = svg("text", { x: X(0.5), y: 430, class: "axis", "text-anchor": "middle" }); xl.textContent = "share of wrong winners admitted"; g.appendChild(xl);
  const yl = svg("text", { x: 14, y: Y(0.5), class: "axis", "text-anchor": "middle", transform: `rotate(-90 14 ${Y(0.5)})` }); yl.textContent = "share of passing winners found"; g.appendChild(yl);
  g.appendChild(svg("line", { x1: X(0), y1: Y(0), x2: X(1), y2: Y(1), class: "diag" }));
  const path = (pts: [number, number][]) => pts.map(([x, y], i) => `${i ? "L" : "M"}${X(x).toFixed(1)} ${Y(y).toFixed(1)}`).join(" ");
  g.appendChild(svg("path", { d: path(site.roc.avg_logprob), class: "curve logprob" }));
  g.appendChild(svg("path", { d: path(site.roc.share), class: "curve share" }));
  const l1 = svg("text", { x: X(0.3), y: Y(0.9), class: "legend share-text" }); l1.textContent = "agreement share"; g.appendChild(l1);
  const l2 = svg("text", { x: X(0.55), y: Y(0.55), class: "legend" }); l2.textContent = "mean log probability"; g.appendChild(l2);
  root.appendChild(g);
}

function render(data: StudyData): void {
  site = data as Site;
  if (!Array.isArray(site.cases) || !site.roc || !site.saved_case) throw new Error("unexpected data shape");
  index = new Map(site.cases.map((r) => [key(r[0], r[1]), toCase(r)]));
  const claims = new Map(site.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((node) => {
    const c = claims.get(node.dataset.claim!);
    if (!c) throw new Error(`missing claim ${node.dataset.claim}`);
    node.textContent = c.text;
  });
  const list = $("#evidence-list");
  list.replaceChildren(...site.claims.map((c) => {
    const li = el("li");
    li.append(el("strong", {}, c.label), document.createTextNode(`: ${c.text} `), el("span", { class: "mono" }, `(${c.evidence.join(", ")})`));
    return li;
  }));
  const saved = index.get(key(site.saved_case.task_id, site.saved_case.seed));
  const other = index.get(key(site.compare_case.task_id, site.compare_case.seed));
  if (!saved || !other) throw new Error("saved case missing");
  $("#saved-title").textContent = caseTitle(saved);
  $("#saved-tally").replaceChildren(tallyBlock(saved));
  const rank = site.cases.filter((r) => r[5] > saved.avg_logprob).length + 1;
  $("#saved-note").textContent = `The winner's mean log probability, ${saved.avg_logprob.toFixed(3)}, ranks ${rank} of ${site.cases.length.toLocaleString("en-US")} selections, so log probability rates it among the most confident picks. It fails, and only ${count(saved.share)} of ${DRAW_SIZE} samples agree with it.`;

  const prefs = readPrefs(PREFS_KEY, { a: { ...site.saved_case }, b: { ...site.compare_case } });
  const valid = (p: unknown): p is { task_id: number; seed: number } => typeof p === "object" && p !== null && index.has(key((p as Case).task_id, (p as Case).seed));
  pick.a = valid(prefs.a) ? { ...prefs.a } : { ...site.saved_case };
  pick.b = valid(prefs.b) ? { ...prefs.b } : { ...site.compare_case };
  if (!document.querySelector("#task-a option")) buildControls();
  renderBench();
  renderChart();
  $("#play").hidden = reducedMotion.matches;
  $("#pause").hidden = reducedMotion.matches;
}

$("#open-saved").addEventListener("click", () => {
  pick.a = { ...site.saved_case };
  renderBench();
  $("#bench-h").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth" });
  $<HTMLSelectElement>("#task-a").focus({ preventScroll: true });
});
$("#play").addEventListener("click", () => { playback?.reset(); playback?.play(); });
$("#pause").addEventListener("click", () => playback?.pause());
$("#export").addEventListener("click", () => {
  const cases = [pick.a, pick.b].map((p) => index.get(key(p.task_id, p.seed))!);
  downloadJson(`case-card-task-${pick.a.task_id}-vs-${pick.b.task_id}.json`, { source: site.source, label: "released-output replay, actual local execution", cases }, site,
    ["primary-endpoint-auroc-difference", "C-control-logprob", "C-baseline"]);
});

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
