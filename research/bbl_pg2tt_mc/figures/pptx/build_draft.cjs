// Draft (v0) paper figures for mechanism A — native shapes + native charts, fully editable.
const pptxgen = require("pptxgenjs");
const D = require("./mechA_data.json");

const pres = new pptxgen();
pres.defineLayout({ name: "FIG", width: 7.2, height: 5.0 });   // double-column width
pres.layout = "FIG";
pres.title = "Mechanism A figures (draft)";

const F = "Arial";
const COL = { hole: "C8453B", bip: "7A1F5C", elec: "2F5FA7", sink: "2A9D8F", grey: "6B6B6B", ink: "222222", light: "EFEFEF" };
const T = (s, text, x, y, w, h, o = {}) =>
  s.addText(text, Object.assign({ x, y, w, h, fontFace: F, fontSize: 8, color: COL.ink, margin: 0, isTextBox: true, valign: "middle" }, o));
const label = (s, L, x, y) => T(s, L, x, y, 0.25, 0.22, { bold: true, fontSize: 11 });
const circ = (s, x, y, d, fill, txt, fs = 8) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: "FFFFFF", width: 0.75 } });
  T(s, txt, x, y, d, d, { align: "center", color: "FFFFFF", bold: true, fontSize: fs });
};
const arrow = (s, x, y, w, h, color, o = {}) =>
  s.addShape(pres.shapes.LINE, Object.assign({ x, y, w, h, line: { color, width: 1.5, endArrowType: "triangle" } }, o));

// ---------------- Figure 1: mechanism schematic ----------------
let s = pres.addSlide();
T(s, "Figure 1 | Spin-selective bipolaron formation at the P(g2T-T)|BBL junction (draft)", 0.3, 0.1, 6.6, 0.25, { bold: true, fontSize: 9 });

// (a) device
label(s, "a", 0.3, 0.45);
s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y: 0.8, w: 3.0, h: 0.9, fill: { color: "DDEEF6" }, line: { color: "9CC3D9", width: 0.5 } });
T(s, "electrolyte", 0.5, 0.82, 1.0, 0.18, { fontSize: 7, color: COL.grey });
s.addShape(pres.shapes.RECTANGLE, { x: 1.7, y: 0.86, w: 0.5, h: 0.14, fill: { color: "B8B8B8" }, line: { width: 0 } });
T(s, "gate", 1.7, 0.86, 0.5, 0.14, { fontSize: 6.5, align: "center" });
s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y: 1.7, w: 3.0, h: 0.12, fill: { color: "D9D9D9" }, line: { width: 0 } });
s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y: 1.5, w: 0.35, h: 0.2, fill: { color: "D4A72C" }, line: { width: 0 } });
s.addShape(pres.shapes.RECTANGLE, { x: 3.1, y: 1.5, w: 0.35, h: 0.2, fill: { color: "D4A72C" }, line: { width: 0 } });
s.addShape(pres.shapes.RECTANGLE, { x: 0.8, y: 1.5, w: 1.15, h: 0.2, fill: { color: COL.hole }, line: { width: 0 } });
s.addShape(pres.shapes.RECTANGLE, { x: 1.95, y: 1.5, w: 1.15, h: 0.2, fill: { color: COL.elec }, line: { width: 0 } });
T(s, "P(g2T-T)", 0.8, 1.5, 1.15, 0.2, { fontSize: 7, align: "center", color: "FFFFFF", bold: true });
T(s, "BBL", 1.95, 1.5, 1.15, 0.2, { fontSize: 7, align: "center", color: "FFFFFF", bold: true });
T(s, "S", 0.45, 1.84, 0.35, 0.15, { fontSize: 7, align: "center" });
T(s, "D", 3.1, 1.84, 0.35, 0.15, { fontSize: 7, align: "center" });
s.addShape(pres.shapes.RECTANGLE, { x: 1.8, y: 1.44, w: 0.3, h: 0.32, fill: { type: "none" }, line: { color: COL.ink, width: 0.75, dashType: "dash" } });
T(s, "p|n junction", 1.55, 1.98, 0.8, 0.15, { fontSize: 7, align: "center", italic: true });

// (b) interface kinetics
label(s, "b", 3.75, 0.45);
s.addShape(pres.shapes.RECTANGLE, { x: 3.9, y: 0.75, w: 1.5, h: 1.45, fill: { color: "F8E3E1" }, line: { width: 0 } });
s.addShape(pres.shapes.RECTANGLE, { x: 5.4, y: 0.75, w: 1.5, h: 1.45, fill: { color: "E1E9F5" }, line: { width: 0 } });
T(s, "P(g2T-T)", 3.9, 0.77, 1.5, 0.16, { fontSize: 7, align: "center", color: COL.hole, bold: true });
T(s, "BBL", 5.4, 0.77, 1.5, 0.16, { fontSize: 7, align: "center", color: COL.elec, bold: true });
circ(s, 4.0, 1.0, 0.24, COL.hole, "+");
circ(s, 4.3, 1.0, 0.24, COL.hole, "+");
arrow(s, 4.6, 1.12, 0.35, 0, COL.hole);
T(s, "k_f(B)", 4.55, 0.93, 0.45, 0.15, { fontSize: 6.5, align: "center", italic: true });
circ(s, 5.0, 0.97, 0.3, COL.bip, "2+");
s.addShape(pres.shapes.LINE, { x: 4.6, y: 1.27, w: 0.35, h: 0, line: { color: COL.grey, width: 1.5, beginArrowType: "triangle" } });
T(s, "k_b (back)", 4.5, 1.29, 0.55, 0.15, { fontSize: 6.5, align: "center", italic: true, color: COL.grey });
circ(s, 5.95, 1.0, 0.24, COL.elec, "−");
s.addShape(pres.shapes.LINE, { x: 5.35, y: 1.12, w: 0.55, h: 0, line: { color: COL.sink, width: 2.25, beginArrowType: "triangle" } });
T(s, "sink: b + n → p", 5.45, 1.42, 1.4, 0.15, { fontSize: 7, bold: true, color: COL.sink, align: "center" });
circ(s, 4.3, 1.7, 0.24, COL.hole, "+");
circ(s, 5.95, 1.7, 0.24, COL.elec, "−");
arrow(s, 4.6, 1.82, 1.3, 0, COL.ink);
T(s, "recombination p + n → 0  (carries the current)", 4.0, 2.0, 2.8, 0.15, { fontSize: 7, align: "center" });

// (c) spin selectivity
label(s, "c", 0.3, 2.35);
const lv = (x, y, w, c) => s.addShape(pres.shapes.LINE, { x, y, w, h: 0, line: { color: c, width: 2 } });
T(s, "B = 0", 0.6, 2.6, 1.2, 0.18, { fontSize: 7.5, bold: true, align: "center" });
T(s, "B ≫ B_hf", 2.2, 2.6, 1.2, 0.18, { fontSize: 7.5, bold: true, align: "center" });
lv(0.8, 3.5, 0.35, COL.hole); T(s, "S", 0.65, 3.42, 0.15, 0.16, { fontSize: 7 });
lv(1.3, 3.5, 0.35, COL.grey); T(s, "T₀ T₊ T₋", 1.68, 3.42, 0.5, 0.16, { fontSize: 7 });
T(s, "hyperfine mixing S ↔ T₀,T±", 0.6, 3.65, 1.6, 0.16, { fontSize: 6.5, italic: true, color: COL.grey });
lv(2.4, 3.5, 0.35, COL.hole); T(s, "S", 2.25, 3.42, 0.15, 0.16, { fontSize: 7 });
lv(2.9, 3.5, 0.35, COL.grey); T(s, "T₀", 3.28, 3.42, 0.25, 0.16, { fontSize: 7 });
lv(2.9, 3.05, 0.35, COL.grey); T(s, "T₊", 3.28, 2.97, 0.25, 0.16, { fontSize: 7 });
lv(2.9, 3.95, 0.35, COL.grey); T(s, "T₋", 3.28, 3.87, 0.25, 0.16, { fontSize: 7 });
T(s, "T± blocked → fewer bipolarons form", 2.2, 4.1, 1.6, 0.25, { fontSize: 6.5, italic: true, color: COL.grey });
T(s, "Only the singlet (S) can form a spin-0 bipolaron", 0.5, 4.45, 3.2, 0.18, { fontSize: 7 });

// (d) tank/sink balance
label(s, "d", 3.75, 2.35);
const bar = (x, y, w, c, txt) => { s.addShape(pres.shapes.RECTANGLE, { x, y, w, h: 0.22, fill: { color: c }, line: { width: 0 } }); T(s, txt, x + 0.04, y, 1.6, 0.22, { fontSize: 6.5, color: "FFFFFF", bold: true }); };
T(s, "No sink (single P(g2T-T)): B slows formation and back-dissociation equally → MC = 0", 3.9, 2.6, 3.0, 0.3, { fontSize: 7 });
bar(3.9, 2.95, 1.6, COL.hole, "formation ×0.84"); bar(5.55, 2.95, 1.35, COL.grey, "back ×0.84");
T(s, "With sink (junction): BBL electrons remove bipolarons, field-independent → fewer b, more p → MC > 0", 3.9, 3.35, 3.0, 0.3, { fontSize: 7 });
bar(3.9, 3.7, 1.6, COL.hole, "formation ×0.84"); bar(5.55, 3.7, 0.65, COL.grey, "back"); bar(6.2, 3.7, 0.7, COL.sink, "sink ×1");

// ---------------- Figure 2: simulations (native charts) ----------------
s = pres.addSlide();
T(s, "Figure 2 | Simulation of mechanism A (draft)", 0.3, 0.1, 6.6, 0.25, { bold: true, fontSize: 9 });
const base = {
  lineDataSymbol: "none", lineSize: 1.5, showLegend: true, legendPos: "t", legendFontSize: 6.5, legendFontFace: F,
  catAxisLabelFontSize: 7, valAxisLabelFontSize: 7, catAxisLabelFontFace: F, valAxisLabelFontFace: F,
  showCatAxisTitle: true, showValAxisTitle: true, catAxisTitleFontSize: 7.5, valAxisTitleFontSize: 7.5,
  catAxisTitleFontFace: F, valAxisTitleFontFace: F, catAxisTitleColor: COL.ink, valAxisTitleColor: COL.ink,
  valGridLine: { style: "none" }, catGridLine: { style: "none" },
  catAxisLineColor: COL.ink, valAxisLineColor: COL.ink, catAxisLabelColor: COL.ink, valAxisLabelColor: COL.ink,
};
const P = [[0.3, 0.45], [3.75, 0.45], [0.3, 2.75], [3.75, 2.75]];
const W = 3.2, H = 2.15;
const li = (xs, ys, x) => { // interpolate in log x
  const lx = Math.log10(x); for (let i = 1; i < xs.length; i++) { const a = Math.log10(xs[i - 1]), b = Math.log10(xs[i]);
    if (lx <= b) return ys[i - 1] + (ys[i] - ys[i - 1]) * (lx - a) / (b - a); } return ys[ys.length - 1]; };

// (a)
label(s, "a", P[0][0], P[0][1]);
s.addChart(pres.charts.SCATTER, [{ name: "X", values: D.B }, { name: "formation Φf", values: D.r }, { name: "escape ES", values: D.e }, { name: "ratio (Keq)", values: D.ratio }],
  Object.assign({}, base, { x: P[0][0] + 0.15, y: P[0][1], w: W, h: H, chartColors: [COL.hole, COL.grey, COL.ink],
    catAxisTitle: "B (mT)", valAxisTitle: "normalized to B = 0", valAxisMinVal: 0.8, valAxisMaxVal: 1.05, valAxisMajorUnit: 0.05 }));
// (b)
label(s, "b", P[1][0], P[1][1]);
const mcAb = D.Bb.map(x => li(D.B, D.mcA, Math.min(x, 1000)));
s.addChart(pres.charts.SCATTER, [{ name: "X", values: D.Bb }, { name: "A: hole bipolarons", values: mcAb }, { name: "e–h pair, Δg = 0", values: D.eh0 }, { name: "e–h pair, Δg = 3×10⁻³", values: D.eh3 }],
  Object.assign({}, base, { x: P[1][0] + 0.15, y: P[1][1], w: W, h: H, chartColors: [COL.hole, COL.elec, "8FB0DA"],
    catAxisTitle: "B (mT)", valAxisTitle: "MC_junction (%)", valAxisMinVal: -2, valAxisMaxVal: 4, valAxisMajorUnit: 1 }));
// (c)
label(s, "c", P[2][0], P[2][1]);
s.addChart(pres.charts.SCATTER, [{ name: "X", values: D.fb }, { name: "θ = 100", values: D.mag["100"] }, { name: "θ = 10", values: D.mag["10"] }, { name: "θ = 1", values: D.mag["1"] }],
  Object.assign({}, base, { x: P[2][0] + 0.15, y: P[2][1], w: W, h: H, chartColors: [COL.bip, COL.hole, "E8A39C"],
    catAxisTitle: "bipolaron fraction f_b", valAxisTitle: "MC_junction at 100 mT (%)", catAxisMinVal: 0, catAxisMaxVal: 0.9, valAxisMinVal: 0 }));
// (d)
label(s, "d", P[3][0], P[3][1]);
s.addChart(pres.charts.SCATTER, [{ name: "X", values: D.VG }, { name: "θmax = 1", values: D.vg["1"].MC }, { name: "θmax = 10", values: D.vg["10"].MC }, { name: "θmax = 100", values: D.vg["100"].MC }],
  Object.assign({}, base, { x: P[3][0] + 0.15, y: P[3][1], w: W, h: H, chartColors: ["E8A39C", COL.hole, COL.bip],
    catAxisTitle: "V_G (V)", valAxisTitle: "MC at 100 mT (%)", catAxisMinVal: 0, catAxisMaxVal: 1, catAxisOrientation: "maxMin", valAxisMinVal: 0 }));

pres.writeFile({ fileName: "mechA_figures_draft.pptx" }).then(f => console.log("wrote", f));
