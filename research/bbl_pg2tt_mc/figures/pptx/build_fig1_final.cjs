// Figure 1 (polished): mechanism A. Native, editable shapes. Gradients / glow added by fx_postprocess.py
// via objectName tags:  sph:<hex>  (radial sphere shading), bg:<hex1>:<hex2> (vertical gradient), glow:<hex>.
const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.defineLayout({ name: "FIG", width: 7.2, height: 6.35 });
pres.layout = "FIG";
pres.title = "Figure 1 - spin-selective bipolaron formation at the P(g2T-T)|BBL junction";

const F = "Arial";
const C = { hole: "D1495B", bip: "6A2C70", elec: "2B59C3", sink: "17A398", gold: "F2B134",
            ink: "1F2328", grey: "6E7681", lgrey: "C9CED6",
            pTop: "FDF1F2", pBot: "F7DADD", nTop: "EFF4FC", nBot: "D9E4F7" };
const s = pres.addSlide();
s.background = { color: "FFFFFF" };
let uid = 0;
const T = (text, x, y, w, h, o = {}) =>
  s.addText(text, Object.assign({ x, y, w, h, fontFace: F, fontSize: 7.5, color: C.ink, margin: 0, isTextBox: true, valign: "middle" }, o));
const label = (L, x, y) => T(L, x, y, 0.25, 0.24, { bold: true, fontSize: 12 });
const shadow = () => ({ type: "outer", blur: 2.5, offset: 1.2, angle: 50, color: "000000", opacity: 0.28 });
// sphere: one editable oval with its charge label inside
function sph(x, y, d, color, txt, fs) {
  s.addText(txt, { shape: pres.shapes.OVAL, x, y, w: d, h: d, fill: { color }, line: { color: "FFFFFF", width: 0.5 },
    fontFace: F, fontSize: fs || (d > 0.26 ? 7.5 : 8), bold: true, color: "FFFFFF", align: "center", valign: "middle",
    margin: 0, shadow: shadow(), objectName: `sph:${color}:${uid++}` });
}
const hole = (x, y, d = 0.22, t = "+") => sph(x, y, d, C.hole, t);
const bip = (x, y, d = 0.29) => sph(x, y, d, C.bip, "2+", 7);
const elec = (x, y, d = 0.22, t = "−") => sph(x, y, d, C.elec, t);
function burst(x, y, d, color) {
  s.addShape(pres.shapes.STAR_8_POINT, { x, y, w: d, h: d, fill: { color }, line: { color: "FFFFFF", width: 0.5 },
    objectName: `glow:${color}:${uid++}` });
}
const line = (x, y, w, h, color, o = {}) =>
  s.addShape(pres.shapes.LINE, { x, y, w, h, line: Object.assign({ color, width: 1.25 }, o) });
function region(x, y, w, h, top, bot) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: bot }, line: { color: "B8BEC8", width: 0.5 }, objectName: `bg:${top}:${bot}:${uid++}` });
}
function junction(x, y, h) { line(x, y, 0, h, "8C96A3", { width: 0.75, dashType: "dash" }); }

// =========================== (a) interface reactions ===========================
label("a", 0.25, 0.12);
const ax = 0.4, ay = 0.42, aw1 = 1.75, aw2 = 1.3, ah = 2.05, aj = ax + aw1;
region(ax, ay, aw1, ah, C.pTop, C.pBot); region(aj, ay, aw2, ah, C.nTop, C.nBot); junction(aj, ay, ah);
T("P(g2T-T)", ax, ay + 0.05, aw1, 0.16, { fontSize: 7.5, align: "center", color: C.hole, bold: true });
T("BBL", aj, ay + 0.05, aw2, 0.16, { fontSize: 7.5, align: "center", color: C.elec, bold: true });
// ①② formation / dissociation
let yy = ay + 0.4;
hole(ax + 0.1, yy); hole(ax + 0.36, yy);
line(ax + 0.66, yy + 0.06, 0.4, 0, C.hole, { width: 1.5, endArrowType: "triangle" });
line(ax + 0.66, yy + 0.17, 0.4, 0, C.grey, { width: 1.5, beginArrowType: "triangle" });
bip(ax + 1.13, yy - 0.03);
T([{ text: "① formation  ", options: { color: C.hole, bold: true } }, { text: "② dissociation", options: { color: C.grey, bold: true } }],
  ax + 0.05, yy + 0.3, 1.65, 0.14, { fontSize: 6.5 });
T("both B-dependent (spin-selective)", ax + 0.05, yy + 0.44, 1.65, 0.13, { fontSize: 6, italic: true, color: C.grey });
// ③ sink
yy = ay + 1.15;
bip(aj - 0.36, yy - 0.035); burst(aj - 0.1, yy - 0.04, 0.2, C.sink); elec(aj + 0.1, yy - 0.025);
line(aj - 0.43, yy + 0.075, -0.18, 0, C.sink, { width: 1.25, endArrowType: "triangle", flipH: true });
hole(aj - 0.88, yy - 0.025, 0.2);
T([{ text: "③ b + n → p", options: { bold: true } }, { text: "\nsink, B-independent", options: { italic: true, fontSize: 6 } }],
  aj + 0.38, yy - 0.08, 0.92, 0.3, { fontSize: 6.5, color: C.sink });
// ④ recombination
yy = ay + 1.65;
hole(aj - 0.31, yy - 0.025); burst(aj - 0.1, yy - 0.04, 0.2, C.gold); elec(aj + 0.1, yy - 0.025);
T([{ text: "④ p + n → 0", options: { bold: true } }, { text: "\ncarries the current", options: { italic: true, fontSize: 6 } }],
  aj + 0.38, yy - 0.08, 0.92, 0.3, { fontSize: 6.5, color: "A8741A" });

// =========================== (b) spin selectivity ===========================
label("b", 3.75, 0.12);
const bx = 3.9, by = 0.42;
T("B = 0", bx, by, 1.35, 0.18, { fontSize: 8, bold: true, align: "center" });
T("B ≫ B_hf  (~1 mT)", bx + 1.6, by, 1.55, 0.18, { fontSize: 8, bold: true, align: "center" });
line(bx + 1.45, by + 0.05, 0, 1.75, C.lgrey, { width: 0.75 });
const lvl = (x, y, c, w = 0.42) => line(x, y, w, 0, c, { width: 2.25 });
const pair = (x, y, a, b) => { sph(x, y, 0.17, C.hole, a, 7); sph(x + 0.18, y, 0.17, C.hole, b, 7); };
// left: degenerate + mixing
const yL = by + 1.0;
lvl(bx + 0.1, yL, C.hole); lvl(bx + 0.8, yL, C.grey);
T("S", bx + 0.1, yL + 0.04, 0.42, 0.14, { fontSize: 7, align: "center", bold: true, color: C.hole });
T("T₀  T₊  T₋", bx + 0.72, yL + 0.04, 0.6, 0.14, { fontSize: 7, align: "center", bold: true, color: C.grey });
pair(bx + 0.14, yL + 0.24, "↑", "↓"); pair(bx + 0.86, yL + 0.24, "↑", "↑");
s.addShape(pres.shapes.ARC, { x: bx + 0.33, y: yL - 0.3, w: 0.67, h: 0.55, angleRange: [200, 340],
  line: { color: C.hole, width: 1.25, beginArrowType: "triangle", endArrowType: "triangle" } });
T("hyperfine mixing", bx + 0.1, yL - 0.45, 1.15, 0.13, { fontSize: 6.5, italic: true, color: C.hole, align: "center" });
T("every pair can reach S", bx, yL + 0.5, 1.4, 0.13, { fontSize: 6.5, italic: true, color: C.grey, align: "center" });
// right: Zeeman split
const x2 = bx + 1.65;
lvl(x2, yL, C.hole); lvl(x2 + 0.7, yL, C.grey); lvl(x2 + 0.7, yL - 0.5, C.grey); lvl(x2 + 0.7, yL + 0.5, C.grey);
T("S", x2, yL + 0.04, 0.42, 0.14, { fontSize: 7, align: "center", bold: true, color: C.hole });
T("T₀", x2 + 1.14, yL - 0.07, 0.25, 0.14, { fontSize: 7, bold: true, color: C.grey });
T("T₊", x2 + 1.14, yL - 0.57, 0.25, 0.14, { fontSize: 7, bold: true, color: C.grey });
T("T₋", x2 + 1.14, yL + 0.43, 0.25, 0.14, { fontSize: 7, bold: true, color: C.grey });
pair(x2 + 0.75, yL - 0.75, "↑", "↑"); pair(x2 + 0.75, yL + 0.57, "↓", "↓");
line(x2 + 0.55, yL - 0.36, -0.12, 0.28, C.grey, { width: 1, dashType: "dash", flipH: true });
T("✕", x2 + 0.39, yL - 0.33, 0.16, 0.16, { fontSize: 9, bold: true, color: C.hole, align: "center" });
line(x2 + 0.55, yL + 0.36, -0.12, -0.28, C.grey, { width: 1, dashType: "dash", flipV: true, flipH: true });
T("✕", x2 + 0.39, yL + 0.18, 0.16, 0.16, { fontSize: 9, bold: true, color: C.hole, align: "center" });
T("T₊, T₋ decoupled", bx + 1.55, yL + 0.82, 1.6, 0.13, { fontSize: 6.5, italic: true, color: C.grey, align: "center" });
T([{ text: "Only singlet hole pairs form a spin-0 bipolaron", options: { bold: true } }],
  bx, by + 1.95, 3.15, 0.15, { fontSize: 7, align: "center" });

// =========================== (c) B = 0 vs B = 100 mT ===========================
label("c", 0.25, 2.72);
T("Same gate voltage  →  same total hole charge, p + 2b = 12  (schematic, not to scale)", 0.55, 2.74, 6.3, 0.2, { fontSize: 7, italic: true, color: C.grey });
function scene(x0, y0, title, bulkB, bulkP, nPev, nBev, hl) {
  T(title, x0, y0, 3.1, 0.18, { fontSize: 8, bold: true, align: "center", color: hl ? C.hole : C.ink });
  const y = y0 + 0.24, H = 1.45, xi = x0 + 1.9;
  region(x0, y, 1.9, H, C.pTop, C.pBot); region(xi, y, 1.2, H, C.nTop, C.nBot); junction(xi, y, H);
  const g = []; for (let r = 0; r < 3; r++) for (let c = 0; c < 2; c++) g.push([x0 + 0.15 + c * 0.42, y + 0.17 + r * 0.42]);
  let k = 0;
  for (let i = 0; i < bulkB; i++, k++) bip(g[k][0], g[k][1]);
  for (let i = 0; i < bulkP; i++, k++) hole(g[k][0] + 0.035, g[k][1] + 0.035);
  const ev = [...Array(nBev).fill("b"), ...Array(nPev).fill("p")];
  const step = H / (ev.length + 0.6);
  ev.forEach((t, i) => {
    const cy = y + step * (i + 0.8);
    if (t === "b") bip(xi - 0.37, cy - 0.145); else hole(xi - 0.31, cy - 0.11);
    burst(xi - 0.1, cy - 0.1, 0.2, t === "b" ? C.sink : C.gold);
    elec(xi + 0.1, cy - 0.11);
    line(xi + 0.58, cy, -0.22, 0, C.elec, { width: 1, endArrowType: "triangle", flipH: true });
  });
  T("e⁻ from\ndrain", xi + 0.66, y + H / 2 - 0.17, 0.5, 0.34, { fontSize: 6.5, color: C.elec, italic: true });
}
scene(0.4, 3.0, "B = 0", 2, 2, 2, 2, false);
scene(3.9, 3.0, "B = 100 mT", 1, 4, 4, 1, true);
s.addShape(pres.shapes.CHEVRON, { x: 3.56, y: 3.83, w: 0.22, h: 0.3, fill: { color: C.lgrey }, line: { width: 0 } });
const stat = (x, a, b, c, hl) => T([
  { text: a, options: { breakLine: true } },
  { text: b, options: { breakLine: true } },
  { text: c, options: { bold: true, color: hl ? C.hole : C.ink } }], x, 4.75, 3.1, 0.42, { fontSize: 6.8, align: "center", color: C.ink });
stat(0.4, "b = 4,  p = 4", "2 polaron + 2 bipolaron recombinations", "4 e⁻ consumed  →  lower I", false);
stat(3.9, "b = 2,  p = 8", "4 polaron + 1 bipolaron recombinations", "5 e⁻ consumed  →  higher I  (MC > 0)", true);
// legend
const lyy = 5.37;
hole(0.95, lyy, 0.18); burst(1.15, lyy - 0.01, 0.2, C.gold); elec(1.37, lyy, 0.18);
T("polaron recombination  p + n → 0", 1.62, lyy - 0.02, 2.0, 0.22, { fontSize: 6.8 });
bip(3.95, lyy - 0.03, 0.24); burst(4.21, lyy - 0.01, 0.2, C.sink); elec(4.43, lyy, 0.18);
T("bipolaron recombination (sink)  b + n → p", 4.68, lyy - 0.02, 2.4, 0.22, { fontSize: 6.8, color: C.sink, bold: true });


// causal chain
const steps = ["B ≫ B_hf", "T₊, T₋ hole pairs\ndecoupled from S", "fewer bipolarons\n(sink removes b)",
               "more free holes p\n(p + 2b fixed)", "p + n\nrecombination ↑", "I ↑\nMC > 0"];
const bw = 0.98, gap = 0.135, cy = 5.72;
steps.forEach((t, i) => {
  const x = 0.4 + i * (bw + gap), last = i === steps.length - 1;
  const top = last ? "E36A79" : "FFFFFF", bot = last ? "B8394A" : "EEF0F3";
  s.addText(t, { shape: pres.shapes.ROUNDED_RECTANGLE, x, y: cy, w: bw, h: 0.46, rectRadius: 0.07,
    fill: { color: bot }, line: { color: last ? "B8394A" : "C9CED6", width: 0.75 },
    fontFace: F, fontSize: 6.8, bold: last, color: last ? "FFFFFF" : C.ink, align: "center", valign: "middle", margin: 2,
    shadow: shadow(), objectName: `bg:${top}:${bot}:${uid++}` });
  if (!last) line(x + bw + 0.015, cy + 0.23, gap - 0.03, 0, C.grey, { width: 1.25, endArrowType: "triangle" });
});

pres.writeFile({ fileName: "mechA_figure1.pptx" }).then(f => console.log("wrote", f));
