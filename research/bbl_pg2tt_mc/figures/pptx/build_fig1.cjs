// Figure 1 (draft v1): mechanism A — interface reactions, spin selectivity, B=0 vs B>0 comparison.
const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.defineLayout({ name: "FIG", width: 7.2, height: 5.6 });
pres.layout = "FIG";
pres.title = "Figure 1 mechanism A (draft v1)";

const F = "Arial";
const C = { hole: "C8453B", bip: "7A1F5C", elec: "2F5FA7", sink: "2A9D8F", grey: "6B6B6B", ink: "222222",
            pBg: "F8E3E1", nBg: "E1E9F5" };
const s = pres.addSlide();
const T = (text, x, y, w, h, o = {}) =>
  s.addText(text, Object.assign({ x, y, w, h, fontFace: F, fontSize: 8, color: C.ink, margin: 0, isTextBox: true, valign: "middle" }, o));
const label = (L, x, y) => T(L, x, y, 0.25, 0.22, { bold: true, fontSize: 11 });
const circ = (x, y, d, fill, txt, fs = 8) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: "FFFFFF", width: 0.75 } });
  T(txt, x, y, d, d, { align: "center", color: "FFFFFF", bold: true, fontSize: fs });
};
const line = (x, y, w, h, color, o = {}) =>
  s.addShape(pres.shapes.LINE, { x, y, w, h, line: Object.assign({ color, width: 1.5 }, o) });
const rect = (x, y, w, h, fill, o = {}) =>
  s.addShape(pres.shapes.RECTANGLE, Object.assign({ x, y, w, h, fill: { color: fill }, line: { width: 0 } }, o));

T("Figure 1 | Magnetic-field suppression of spin-selective bipolaron formation at the P(g2T-T)|BBL junction (draft)", 0.3, 0.1, 6.7, 0.25, { bold: true, fontSize: 9 });

// ---------- (a) interface reactions ----------
label("a", 0.3, 0.45);
const ax = 0.45, ay = 0.75;
rect(ax, ay, 1.6, 1.6, C.pBg); rect(ax + 1.6, ay, 1.3, 1.6, C.nBg);
T("P(g2T-T)", ax, ay + 0.03, 1.6, 0.16, { fontSize: 7, align: "center", color: C.hole, bold: true });
T("BBL", ax + 1.6, ay + 0.03, 1.3, 0.16, { fontSize: 7, align: "center", color: C.elec, bold: true });
circ(ax + 0.08, ay + 0.3, 0.24, C.hole, "+"); circ(ax + 0.36, ay + 0.3, 0.24, C.hole, "+");
line(ax + 0.66, ay + 0.38, 0.35, 0, C.hole, { endArrowType: "triangle" });
line(ax + 0.66, ay + 0.5, 0.35, 0, C.grey, { beginArrowType: "triangle" });
T("① k_f(B)", ax + 0.6, ay + 0.2, 0.45, 0.13, { fontSize: 6, align: "center", color: C.hole });
T("② k_b(B)", ax + 0.6, ay + 0.57, 0.45, 0.13, { fontSize: 6, align: "center", color: C.grey });
circ(ax + 1.08, ay + 0.28, 0.3, C.bip, "2+");
circ(ax + 2.25, ay + 0.31, 0.24, C.elec, "−");
line(ax + 1.43, ay + 0.43, 0.78, 0, C.sink, { width: 2.25, beginArrowType: "triangle" });
T("③ sink: b + n → p", ax + 1.55, ay + 0.6, 1.3, 0.14, { fontSize: 6.5, bold: true, color: C.sink, align: "center" });
T("(field-independent)", ax + 1.55, ay + 0.74, 1.3, 0.12, { fontSize: 6, italic: true, color: C.sink, align: "center" });
circ(ax + 0.36, ay + 1.0, 0.24, C.hole, "+"); circ(ax + 2.25, ay + 1.0, 0.24, C.elec, "−");
line(ax + 0.66, ay + 1.12, 1.55, 0, C.ink, { endArrowType: "triangle" });
T("④ recombination p + n → 0  (carries the current)", ax + 0.1, ay + 1.3, 2.7, 0.15, { fontSize: 6.5, align: "center" });

// ---------- (b) spin selectivity ----------
label("b", 3.65, 0.45);
const bx = 3.85, by = 0.75;
T("B = 0", bx, by, 1.4, 0.18, { fontSize: 7.5, bold: true, align: "center" });
T("B ≫ B_hf (~1 mT)", bx + 1.65, by, 1.5, 0.18, { fontSize: 7.5, bold: true, align: "center" });
const lv = (x, y, c, txt, tx) => { line(x, y, 0.35, 0, c, { width: 2 }); T(txt, x + 0.38, y - 0.08, 0.7, 0.16, { fontSize: 6.5 }); };
// B = 0: degenerate, mixed
lv(bx + 0.1, by + 0.85, C.hole, "S  ↑↓", 0);
lv(bx + 0.75, by + 0.85, C.grey, "T₀ T₊ T₋", 0);
s.addShape(pres.shapes.ARC, { x: bx + 0.3, y: by + 0.55, w: 0.65, h: 0.5, angleRange: [200, 340], line: { color: C.hole, width: 1, beginArrowType: "triangle", endArrowType: "triangle" } });
T("all triplets mix into S", bx, by + 1.05, 1.45, 0.14, { fontSize: 6, italic: true, color: C.grey, align: "center" });
// B >> Bhf
const x2 = bx + 1.75;
lv(x2, by + 0.85, C.hole, "S", 0); lv(x2 + 0.6, by + 0.85, C.grey, "T₀", 0);
lv(x2 + 0.6, by + 0.45, C.grey, "T₊ ↑↑", 0); lv(x2 + 0.6, by + 1.25, C.grey, "T₋ ↓↓", 0);
T("Zeeman", x2 + 1.05, by + 0.6, 0.45, 0.14, { fontSize: 6, italic: true, color: C.grey });
T("T₊, T₋ cannot reach S", bx + 1.55, by + 1.45, 1.6, 0.14, { fontSize: 6, italic: true, color: C.grey, align: "center" });
T("Only singlet hole pairs (S) can form a spin-0 bipolaron", bx, by + 1.68, 3.2, 0.15, { fontSize: 6.5, align: "center" });

// ---------- (c) B = 0 vs B > 0 ----------
label("c", 0.3, 2.75);
T("Same gate voltage → same total hole charge (p + 2b = 12, schematic)", 0.6, 2.78, 6.2, 0.18, { fontSize: 7, italic: true, color: C.grey });
function scene(x0, y0, title, nB, nP, nRec) {
  T(title, x0, y0, 3.1, 0.18, { fontSize: 7.5, bold: true, align: "center" });
  const y = y0 + 0.22;
  rect(x0, y, 1.9, 1.15, C.pBg); rect(x0 + 1.9, y, 1.2, 1.15, C.nBg);
  // grid of 4 cols x 3 rows in P(g2T-T)
  const slots = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) slots.push([x0 + 0.12 + c * 0.42, y + 0.1 + r * 0.35]);
  // bipolarons fill from the left, polarons from the junction side
  let k = 0;
  for (let i = 0; i < nB; i++) { const [px, py] = slots[[0, 4, 8, 1, 5, 9][i]]; circ(px, py - 0.02, 0.3, C.bip, "2+", 7); }
  const pslots = [3, 7, 11, 2, 6, 10, 1, 5, 9].filter(i => ![0, 4, 8, 1, 5, 9].slice(0, nB).includes(i));
  for (let i = 0; i < nP; i++) { const [px, py] = slots[pslots[i]]; circ(px + 0.03, py, 0.24, C.hole, "+", 7); }
  for (let r = 0; r < 3; r++) circ(x0 + 2.35, y + 0.1 + r * 0.35, 0.24, C.elec, "−", 7);
  // recombination arrows across the junction
  for (let i = 0; i < nRec; i++) {
    const yy = y + 0.15 + i * (0.85 / Math.max(nRec - 1, 1));
    line(x0 + 1.72, yy, 0.55, 0, C.ink, { width: 1.25, endArrowType: "triangle" });
  }
}
scene(0.45, 3.0, "B = 0", 4, 4, 2);
scene(3.8, 3.0, "B = 100 mT", 2, 8, 4);
T("bipolarons b = 4, free holes p = 4\nfew recombination events → lower I", 0.45, 4.42, 3.1, 0.3, { fontSize: 7, align: "center" });
T("bipolarons b = 2, free holes p = 8\nmore recombination events → higher I", 3.8, 4.42, 3.1, 0.3, { fontSize: 7, align: "center", bold: true, color: C.hole });
// big arrow between scenes
s.addShape(pres.shapes.RIGHT_ARROW, { x: 3.57, y: 3.65, w: 0.2, h: 0.25, fill: { color: C.grey }, line: { width: 0 } });

// causal chain
const steps = ["B ≫ B_hf", "T₊, T₋ hole pairs\ndecoupled from S", "bipolaron formation ↓\n(sink still removes b)", "free holes p ↑\n(p + 2b fixed by gate)", "p + n recombination ↑", "I ↑\nMC > 0"];
const bw = 0.95, gap = 0.15, cy = 4.9;
steps.forEach((t, i) => {
  const x = 0.4 + i * (bw + gap);
  const last = i === steps.length - 1;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: cy, w: bw, h: 0.48, rectRadius: 0.06,
    fill: { color: last ? C.hole : "F2F2F2" }, line: { color: last ? C.hole : "BFBFBF", width: 0.75 } });
  T(t, x + 0.03, cy, bw - 0.06, 0.48, { fontSize: 6.5, align: "center", color: last ? "FFFFFF" : C.ink, bold: last });
  if (!last) line(x + bw + 0.01, cy + 0.24, gap - 0.02, 0, C.grey, { width: 1.25, endArrowType: "triangle" });
});

pres.writeFile({ fileName: "mechA_figure1_draft.pptx" }).then(f => console.log("wrote", f));
