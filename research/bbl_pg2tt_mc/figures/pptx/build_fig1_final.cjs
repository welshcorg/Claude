// Figure 1 (polished v3): mechanism A. Native, editable shapes. Effects added by fx_postprocess.py via objectName tags:
//   sph:<hex>  glossy sphere | bg:<top>:<bot> vertical gradient | halo:<hex> radial glow | tail:<hex> comet tail | glow:<hex>
const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.defineLayout({ name: "FIG", width: 7.2, height: 6.55 });
pres.layout = "FIG";
pres.title = "Figure 1 - spin-selective bipolaron formation at the P(g2T-T)|BBL junction";

const F = "Arial";
const C = { hole: "D7263D", bip: "5B2A86", elec: "1F5FD1", sink: "0FA3A3", gold: "F5A623",
            ink: "1B1F24", grey: "687280", lgrey: "CDD2DA", card: "F5F6F8",
            pTop: "FFF4F5", pBot: "F9D9DE", nTop: "F2F7FF", nBot: "D6E4FA" };
const s = pres.addSlide();
s.background = { color: "FFFFFF" };
let uid = 0;
const tag = (t) => `${t}:${uid++}`;
const T = (text, x, y, w, h, o = {}) =>
  s.addText(text, Object.assign({ x, y, w, h, fontFace: F, fontSize: 7.5, color: C.ink, margin: 0, isTextBox: true, valign: "middle" }, o));
const shadow = (op = 0.3) => ({ type: "outer", blur: 3, offset: 1.4, angle: 55, color: "000000", opacity: op });
const line = (x, y, w, h, color, o = {}) =>
  s.addShape(pres.shapes.LINE, { x, y, w, h, line: Object.assign({ color, width: 1.25 }, o) });

function sph(x, y, d, color, txt, fs) {
  s.addText(txt, { shape: pres.shapes.OVAL, x, y, w: d, h: d, fill: { color }, line: { color: "FFFFFF", width: 0.4, transparency: 30 },
    fontFace: F, fontSize: fs || (d > 0.26 ? 7.5 : 8), bold: true, color: "FFFFFF", align: "center", valign: "middle",
    margin: 0, shadow: shadow(0.32), objectName: tag(`sph:${color}`) });
}
const hole = (x, y, d = 0.22, t = "+") => sph(x, y, d, C.hole, t);
const bip = (x, y, d = 0.29) => sph(x, y, d, C.bip, "2+", 7);
const elec = (x, y, d = 0.22, t = "−") => sph(x, y, d, C.elec, t);

function card(x, y, w, h, letter, title) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: C.card }, line: { color: "E6E9EE", width: 0.5 },
    shadow: shadow(0.12), objectName: tag("card") });
  T(letter, x + 0.1, y + 0.07, 0.2, 0.22, { bold: true, fontSize: 12 });
  T(title, x + 0.32, y + 0.08, w - 0.4, 0.2, { bold: true, fontSize: 8.5, color: C.grey });
}
// polymer backbone motifs
function zigzag(x, y, w, amp, color, ladder) {
  const n = Math.round(w / 0.09), pts = [];
  for (let i = 0; i <= n; i++) pts.push({ x: (i * w) / n, y: i % 2 ? amp : 0 });
  const o = { x, y, w, h: amp, points: pts, line: { color, width: 0.9, transparency: 55 } };
  s.addShape(pres.shapes.CUSTOM_GEOMETRY, o);
  if (ladder) {
    const pts2 = pts.map(p => ({ x: p.x, y: p.y }));
    s.addShape(pres.shapes.CUSTOM_GEOMETRY, { x, y: y + 0.07, w, h: amp, points: pts2, line: { color, width: 0.9, transparency: 55 } });
    for (let i = 0; i <= n; i += 2) line(x + (i * w) / n, y + (i % 2 ? amp : 0), 0, 0.07, color, { width: 0.9, transparency: 55 });
  }
}
function region(x, y, w, h, top, bot, kind) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: bot }, line: { color: "C3CAD4", width: 0.5 }, objectName: tag(`bg:${top}:${bot}`) });
  const col = kind === "p" ? "E79AA5" : "9DB8E8";
  for (let yy = y + 0.2; yy < y + h - 0.1; yy += 0.36) zigzag(x + 0.06, yy, w - 0.12, 0.05, col, kind === "n");
}
const junction = (x, y, h) => line(x, y, 0, h, "7D8794", { width: 0.75, dashType: "dash" });

// recombination event: glowing halo behind a touching pair + electron comet tail
function rec(xj, cy, kind, tail = true, hh = 0.4) {
  const col = kind === "b" ? C.sink : C.gold;
  s.addShape(pres.shapes.OVAL, { x: xj - 0.42, y: cy - hh / 2, w: 0.84, h: hh, fill: { color: col }, line: { type: "none" }, objectName: tag(`halo:${col}`) });
  if (tail) s.addShape(pres.shapes.CUSTOM_GEOMETRY, { x: xj + 0.16, y: cy - 0.085, w: 0.42, h: 0.17,
    points: [{ x: 0, y: 0 }, { x: 0.42, y: 0.085 }, { x: 0, y: 0.17 }, { close: true }], fill: { color: C.elec }, line: { type: "none" }, objectName: tag(`tail:${C.elec}`) });
  if (kind === "b") bip(xj - 0.285, cy - 0.145); else hole(xj - 0.215, cy - 0.11);
  elec(xj - 0.005, cy - 0.11);
}

// =========================== (a) interface reactions ===========================
card(0.2, 0.18, 3.42, 2.55, "a", "Interfacial reactions");
const ax = 0.35, ay = 0.52, aw1 = 1.8, aw2 = 1.32, ah = 2.08, aj = ax + aw1;
region(ax, ay, aw1, ah, C.pTop, C.pBot, "p"); region(aj, ay, aw2, ah, C.nTop, C.nBot, "n"); junction(aj, ay, ah);
T("P(g2T-T)", ax, ay + 0.05, aw1, 0.16, { fontSize: 7.5, align: "center", color: C.hole, bold: true });
T("BBL", aj, ay + 0.05, aw2, 0.16, { fontSize: 7.5, align: "center", color: C.elec, bold: true });
let yy = ay + 0.38;
hole(ax + 0.1, yy); hole(ax + 0.36, yy);
line(ax + 0.67, yy + 0.06, 0.4, 0, C.hole, { width: 1.5, endArrowType: "triangle" });
line(ax + 0.67, yy + 0.17, 0.4, 0, C.grey, { width: 1.5, beginArrowType: "triangle" });
bip(ax + 1.14, yy - 0.03);
T([{ text: "① formation   ", options: { color: C.hole, bold: true } }, { text: "② dissociation", options: { color: C.grey, bold: true } }],
  ax + 0.07, yy + 0.3, 1.7, 0.14, { fontSize: 6.5 });
T("both B-dependent (spin-selective)", ax + 0.07, yy + 0.44, 1.7, 0.13, { fontSize: 6, italic: true, color: C.grey });
yy = ay + 1.22;
rec(aj, yy, "b");
line(aj - 0.34, yy, -0.2, 0, C.sink, { width: 1.25, endArrowType: "triangle", flipH: true });
hole(aj - 0.8, yy - 0.1, 0.2);
T([{ text: "③ b + n → p", options: { bold: true, breakLine: true } }, { text: "B-independent sink", options: { italic: true, fontSize: 5.8 } }],
  aj + 0.6, yy - 0.15, 0.74, 0.3, { fontSize: 6.5, color: "0B7F7F" });
yy = ay + 1.72;
rec(aj, yy, "p");
T([{ text: "④ p + n → 0", options: { bold: true, breakLine: true } }, { text: "carries the current", options: { italic: true, fontSize: 6 } }],
  aj + 0.6, yy - 0.15, 0.72, 0.3, { fontSize: 6.5, color: "B26F00" });

// =========================== (b) spin selectivity ===========================
card(3.78, 0.18, 3.22, 2.55, "b", "Spin selectivity of bipolaron formation");
const bx = 3.9, by = 0.55;
T("B = 0", bx, by, 1.4, 0.18, { fontSize: 8, bold: true, align: "center" });
T("B ≫ B_hf (~1 mT)", bx + 1.55, by, 1.5, 0.18, { fontSize: 8, bold: true, align: "center" });
line(bx + 1.47, by + 0.05, 0, 1.75, C.lgrey, { width: 0.75 });
const lvl = (x, y, c, w = 0.42) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: y - 0.025, w, h: 0.05, rectRadius: 0.02,
  fill: { color: c }, line: { type: "none" }, objectName: tag(`glow:${c}`) });
const pair = (x, y, a, b) => { sph(x, y, 0.17, C.hole, a, 7); sph(x + 0.18, y, 0.17, C.hole, b, 7); };
const yL = by + 1.0;
lvl(bx + 0.12, yL, C.hole); lvl(bx + 0.82, yL, "8A93A0");
T("S", bx + 0.12, yL + 0.05, 0.42, 0.14, { fontSize: 7, align: "center", bold: true, color: C.hole });
T("T₀  T₊  T₋", bx + 0.74, yL + 0.05, 0.6, 0.14, { fontSize: 7, align: "center", bold: true, color: C.grey });
pair(bx + 0.16, yL + 0.25, "↑", "↓"); pair(bx + 0.88, yL + 0.25, "↑", "↑");
s.addShape(pres.shapes.ARC, { x: bx + 0.35, y: yL - 0.3, w: 0.67, h: 0.55, angleRange: [200, 340],
  line: { color: C.hole, width: 1.25, beginArrowType: "triangle", endArrowType: "triangle" } });
T("hyperfine mixing", bx + 0.12, yL - 0.45, 1.15, 0.13, { fontSize: 6.5, italic: true, color: C.hole, align: "center" });
T("every pair can reach S", bx, yL + 0.52, 1.45, 0.13, { fontSize: 6.5, italic: true, color: C.grey, align: "center" });
const x2 = bx + 1.65;
lvl(x2, yL, C.hole); lvl(x2 + 0.7, yL, "8A93A0"); lvl(x2 + 0.7, yL - 0.5, "8A93A0"); lvl(x2 + 0.7, yL + 0.5, "8A93A0");
T("S", x2, yL + 0.05, 0.42, 0.14, { fontSize: 7, align: "center", bold: true, color: C.hole });
T("T₀", x2 + 1.14, yL - 0.07, 0.25, 0.14, { fontSize: 7, bold: true, color: C.grey });
T("T₊", x2 + 1.14, yL - 0.57, 0.25, 0.14, { fontSize: 7, bold: true, color: C.grey });
T("T₋", x2 + 1.14, yL + 0.43, 0.25, 0.14, { fontSize: 7, bold: true, color: C.grey });
pair(x2 + 0.75, yL - 0.75, "↑", "↑"); pair(x2 + 0.75, yL + 0.57, "↓", "↓");
line(x2 + 0.55, yL - 0.36, -0.12, 0.28, C.grey, { width: 1, dashType: "dash", flipH: true });
T("✕", x2 + 0.39, yL - 0.33, 0.16, 0.16, { fontSize: 9, bold: true, color: C.hole, align: "center" });
line(x2 + 0.55, yL + 0.36, -0.12, -0.28, C.grey, { width: 1, dashType: "dash", flipV: true, flipH: true });
T("✕", x2 + 0.39, yL + 0.18, 0.16, 0.16, { fontSize: 9, bold: true, color: C.hole, align: "center" });
T("T₊, T₋ decoupled", bx + 1.55, yL + 0.82, 1.6, 0.13, { fontSize: 6.5, italic: true, color: C.grey, align: "center" });
T("Only singlet hole pairs form a spin-0 bipolaron", bx, by + 1.95, 3.0, 0.15, { fontSize: 7, align: "center", bold: true });

// =========================== (c) B = 0 vs B = 100 mT ===========================
card(0.2, 2.88, 6.8, 3.55, "c", "Why the magnetic field raises the current");
T("Same gate voltage → same total hole charge, p + 2b = 12  (schematic, not to scale)", 0.35, 3.16, 6.5, 0.16, { fontSize: 6.8, italic: true, color: C.grey, align: "center" });
function scene(x0, y0, title, bulkB, bulkP, nPev, nBev, hl) {
  T(title, x0, y0, 3.1, 0.18, { fontSize: 8.5, bold: true, align: "center", color: hl ? C.hole : C.ink });
  const y = y0 + 0.22, H = 1.45, xi = x0 + 1.85;
  region(x0, y, 1.85, H, C.pTop, C.pBot, "p"); region(xi, y, 1.2, H, C.nTop, C.nBot, "n"); junction(xi, y, H);
  const g = []; for (let r = 0; r < 3; r++) for (let c = 0; c < 2; c++) g.push([x0 + 0.17 + c * 0.44, y + 0.15 + r * 0.43]);
  let k = 0;
  for (let i = 0; i < bulkB; i++, k++) bip(g[k][0], g[k][1]);
  for (let i = 0; i < bulkP; i++, k++) hole(g[k][0] + 0.035, g[k][1] + 0.035);
  const ev = [...Array(nBev).fill("b"), ...Array(nPev).fill("p")];
  const step = H / (ev.length + 0.6);
  ev.forEach((t, i) => rec(xi, y + step * (i + 0.8), t, true, Math.min(0.4, step * 1.05)));
  T("e⁻ from\ndrain", xi + 0.66, y + H / 2 - 0.17, 0.5, 0.34, { fontSize: 6.5, color: C.elec, italic: true });
}
scene(0.42, 3.36, "B = 0", 2, 2, 2, 2, false);
scene(3.78, 3.36, "B = 100 mT", 1, 4, 4, 1, true);
s.addShape(pres.shapes.CHEVRON, { x: 3.52, y: 4.2, w: 0.2, h: 0.3, fill: { color: "AEB5BF" }, line: { type: "none" } });
const stat = (x, a, b, c, hl) => T([
  { text: a, options: { breakLine: true } }, { text: b, options: { breakLine: true } },
  { text: c, options: { bold: true, color: hl ? C.hole : C.ink } }], x, 5.08, 3.1, 0.4, { fontSize: 6.8, align: "center" });
stat(0.42, "b = 4,  p = 4", "2 polaron + 2 bipolaron recombinations", "4 e⁻ consumed  →  lower I", false);
stat(3.78, "b = 2,  p = 8", "4 polaron + 1 bipolaron recombinations", "5 e⁻ consumed  →  higher I  (MC > 0)", true);
// legend
const ly = 5.68;
rec(1.25, ly, "p", false, 0.3); T("polaron recombination  p + n → 0", 1.72, ly - 0.1, 2.0, 0.2, { fontSize: 6.8 });
rec(4.3, ly, "b", false, 0.3); T("bipolaron recombination (sink)  b + n → p", 4.77, ly - 0.1, 2.3, 0.2, { fontSize: 6.8, color: "0B7F7F", bold: true });

// causal chain
const steps = ["B ≫ B_hf", "T₊, T₋ pairs\ndecoupled", "fewer bipolarons\n(sink removes b)", "more free holes\n(p + 2b fixed)", "more p + n\nrecombination", "I ↑   MC > 0"];
const bw = 0.98, gap = 0.12, cy = 5.93;
steps.forEach((t, i) => {
  const x = 0.38 + i * (bw + gap), last = i === steps.length - 1;
  const top = last ? "F0576B" : "FFFFFF", bot = last ? "B0172C" : "EEF1F5";
  s.addText(t, { shape: pres.shapes.ROUNDED_RECTANGLE, x, y: cy, w: bw, h: 0.4, rectRadius: 0.2,
    fill: { color: bot }, line: { color: last ? "9E1426" : "D3D8DF", width: 0.5 },
    fontFace: F, fontSize: last ? 7.5 : 6.5, bold: last, color: last ? "FFFFFF" : C.ink, align: "center", valign: "middle", margin: 1,
    shadow: shadow(0.18), objectName: tag(`bg:${top}:${bot}`) });
  if (!last) s.addShape(pres.shapes.CHEVRON, { x: x + bw + 0.025, y: cy + 0.14, w: gap - 0.05, h: 0.12, fill: { color: "AEB5BF" }, line: { type: "none" } });
});

pres.writeFile({ fileName: "mechA_figure1.pptx" }).then(f => console.log("wrote", f));
